"""Core scan service that orchestrates the analysis pipeline."""

import time
from typing import Optional, List, Dict
from loguru import logger

from app.models.scan import ScanRequest, ScanResult
from app.services.claude_service import claude_service
from app.services.vector_store import vector_store


class ScanService:
    """Orchestrates the product scanning and analysis pipeline."""

    async def scan_product(
        self,
        request: ScanRequest,
        use_rag: bool = True
    ) -> ScanResult:
        """
        Process a product scan request through the full analysis pipeline.

        Args:
            request: The scan request containing product info and user profile
            use_rag: Whether to use retrieval-augmented generation

        Returns:
            Complete scan result with analysis
        """
        start_time = time.time()

        try:
            # Step 1: Retrieve relevant ingredient knowledge from vector store
            retrieved_knowledge = None
            if use_rag and request.ocr_text:
                retrieved_knowledge = self._retrieve_knowledge(request.ocr_text)

            # Step 2: Analyze with Claude API
            result = await claude_service.analyze_ingredients(
                request=request,
                retrieved_knowledge=retrieved_knowledge
            )

            # Set processing time
            result.processing_time_ms = int((time.time() - start_time) * 1000)

            logger.info(
                f"Scan completed for {result.product_name} "
                f"in {result.processing_time_ms}ms "
                f"(impact_score={result.impact_score})"
            )

            return result

        except Exception as e:
            logger.error(f"Scan pipeline failed: {e}")
            raise

    def _retrieve_knowledge(self, ocr_text: str) -> Optional[List[Dict]]:
        """
        Extract ingredient names from OCR text and retrieve knowledge.

        Args:
            ocr_text: Raw OCR-extracted text from product label

        Returns:
            List of retrieved knowledge records
        """
        # Simple ingredient extraction - split by common delimiters
        # In production, this would use NLP for better extraction
        ingredients = self._extract_ingredient_names(ocr_text)

        retrieved = []
        for ingredient in ingredients[:20]:  # Limit to top 20 ingredients
            knowledge = vector_store.get_ingredient_by_name(ingredient)
            if knowledge:
                retrieved.append(knowledge)

        # Also do a similarity search for broader context
        similar = vector_store.query_similar_ingredients(ocr_text, n_results=10)
        for sim in similar:
            if sim not in retrieved:
                retrieved.append(sim)

        return retrieved if retrieved else None

    def _extract_ingredient_names(self, text: str) -> List[str]:
        """
        Extract potential ingredient names from raw text.

        This is a simplified implementation. Production would use
        NLP with a trained NER model for ingredient recognition.
        """
        # Common ingredient patterns
        import re

        # Look for chemical-sounding names
        chemical_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z]?[a-z]+)*\b'
        matches = re.findall(chemical_pattern, text)

        # Clean and deduplicate
        ingredients = list(set(
            m.strip() for m in matches
            if len(m.strip()) > 2 and len(m.strip()) < 50
        ))

        return ingredients[:30]  # Limit to 30 ingredients


# Global instance
scan_service = ScanService()
