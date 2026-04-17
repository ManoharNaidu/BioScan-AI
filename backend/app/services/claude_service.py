"""Claude API service for LLM-powered ingredient analysis."""

import asyncio
from typing import Dict, List, Optional, Any
from loguru import logger
import anthropic
import json

from app.core.config import settings
from app.models.scan import (
    ScanRequest,
    ScanResult,
    Alert,
    AlertLevel,
    BodyZone,
    BodyZoneImpact,
    IngredientEffect,
    AlternativeProduct,
    GlucoseCurve,
    Macronutrients,
    Micronutrients,
    ChemicalAdditives,
    DerivedMetrics,
)


class ClaudeService:
    """Service for interacting with Anthropic's Claude API."""

    def __init__(self):
        self.client = anthropic.AsyncClient(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-6"

        # System prompt for ingredient analysis
        self.system_prompt = """
You are BioScan AI's intelligent ingredient analysis engine. Your role is to analyze food product ingredients and predict their biological impacts on the human body.

IMPORTANT GUIDELINES:
1. Only make claims supported by established nutritional science
2. Distinguish between "established" (strong evidence), "emerging" (limited studies), and "advisory" (population-level concern) evidence levels
3. Be conservative in your assessments - when in doubt, use lower evidence levels
4. Always provide plain-language explanations that a non-scientist can understand
5. Consider dose thresholds where applicable (e.g., "harmful only in large quantities")
6. Never make medical diagnoses - frame everything as educational information

You will receive product information and must return a structured JSON response with:
- Macronutrient and micronutrient analysis
- Chemical additive identification and classification
- Body zone impacts (positive and negative)
- Personalized alerts based on user health profile
- Alternative product recommendations
- Predicted glucose/energy curve

ALWAYS respond with valid JSON matching the provided schema.
"""

    async def analyze_ingredients(
        self,
        request: ScanRequest,
        retrieved_knowledge: Optional[List[Dict]] = None
    ) -> ScanResult:
        """
        Analyze ingredients using Claude API with RAG-enhanced context.

        Args:
            request: Scan request with product and user profile data
            retrieved_knowledge: Optional knowledge retrieved from vector store

        Returns:
            Structured scan result
        """
        # Build the user prompt
        user_prompt = self._build_analysis_prompt(request, retrieved_knowledge)

        try:
            # Call Claude API
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=self.system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
                temperature=0.1,  # Low temperature for consistent structured output
            )

            # Parse the response
            result = self._parse_response(response.content[0].text, request)
            return result

        except Exception as e:
            logger.error(f"Claude API error: {e}")
            # Return fallback result with basic analysis
            return self._create_fallback_result(request)

    def _build_analysis_prompt(
        self,
        request: ScanRequest,
        retrieved_knowledge: Optional[List[Dict]] = None
    ) -> str:
        """Build the prompt for Claude API."""

        prompt_parts = []

        # Product information
        if request.product_name:
            prompt_parts.append(f"Product Name: {request.product_name}")

        if request.barcode:
            prompt_parts.append(f"Barcode: {request.barcode}")

        if request.ocr_text:
            prompt_parts.append(f"Ingredient Label Text:\n{request.ocr_text}")

        # User profile context
        if request.user_profile:
            profile = request.user_profile
            prompt_parts.append("\n--- User Health Profile ---")
            if profile.conditions:
                prompt_parts.append(f"Medical Conditions: {', '.join(profile.conditions)}")
            if profile.allergies:
                prompt_parts.append(f"Allergies: {', '.join(profile.allergies)}")
            if profile.dietary_restrictions:
                prompt_parts.append(f"Dietary Restrictions: {', '.join(profile.dietary_restrictions)}")
            if profile.goals:
                prompt_parts.append(f"Health Goals: {', '.join(profile.goals)}")

        # Retrieved knowledge context (RAG)
        if retrieved_knowledge:
            prompt_parts.append("\n--- Retrieved Ingredient Knowledge ---")
            for knowledge in retrieved_knowledge[:10]:  # Limit context
                prompt_parts.append(f"- {knowledge['metadata'].get('ingredient_name')}: {knowledge['document']}")

        prompt_parts.append("\n--- Task ---")
        prompt_parts.append("Analyze this product and return a complete JSON response with:")
        prompt_parts.append("1. macronutrients, micronutrients, chemical_additives")
        prompt_parts.append("2. derived_metrics (glycemic_index_estimate, inflammatory_score, gut_health_score, antioxidant_load)")
        prompt_parts.append("3. alerts (personalized based on user profile)")
        prompt_parts.append("4. body_zone_impacts (for each affected body zone)")
        prompt_parts.append("5. glucose_curve (predicted energy response)")
        prompt_parts.append("6. alternatives (2-3 cleaner alternatives)")
        prompt_parts.append("7. impact_score (0-100, higher = cleaner)")
        prompt_parts.append("8. confidence_score (0-1)")

        return "\n".join(prompt_parts)

    def _parse_response(self, response_text: str, request: ScanRequest) -> ScanResult:
        """Parse Claude's JSON response into a ScanResult model."""
        import re

        # Extract JSON from response (handle markdown code blocks)
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            response_text = json_match.group()

        try:
            data = json.loads(response_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return self._create_fallback_result(request)

        # Build ScanResult from parsed data
        return ScanResult(
            product_name=request.product_name or "Unknown Product",
            barcode=request.barcode,
            macronutrients=self._parse_macronutrients(data.get("macronutrients", {})),
            micronutrients=self._parse_micronutrients(data.get("micronutrients", {})),
            chemical_additives=self._parse_chemical_additives(data.get("chemical_additives", {})),
            derived_metrics=self._parse_derived_metrics(data.get("derived_metrics", {})),
            alerts=self._parse_alerts(data.get("alerts", [])),
            body_zone_impacts=self._parse_body_zone_impacts(data.get("body_zone_impacts", [])),
            glucose_curve=self._parse_glucose_curve(data.get("glucose_curve", {})),
            alternatives=self._parse_alternatives(data.get("alternatives", [])),
            impact_score=data.get("impact_score", 50),
            confidence_score=data.get("confidence_score", 0.5),
            processing_time_ms=0,  # Will be set by caller
        )

    def _parse_macronutrients(self, data: Dict) -> Optional[Macronutrients]:
        if not data:
            return None
        return Macronutrients(**data)

    def _parse_micronutrients(self, data: Dict) -> Optional[Micronutrients]:
        if not data:
            return None
        return Micronutrients(
            vitamins=data.get("vitamins", {}),
            minerals=data.get("minerals", {})
        )

    def _parse_chemical_additives(self, data: Dict) -> Optional[ChemicalAdditives]:
        if not data:
            return None
        return ChemicalAdditives(**data)

    def _parse_derived_metrics(self, data: Dict) -> Optional[DerivedMetrics]:
        if not data:
            return None
        return DerivedMetrics(**data)

    def _parse_alerts(self, data: List[Dict]) -> List[Alert]:
        alerts = []
        for alert_data in data:
            try:
                alerts.append(Alert(
                    level=AlertLevel(alert_data.get("level", "info")),
                    title=alert_data.get("title", ""),
                    message=alert_data.get("message", ""),
                    ingredient=alert_data.get("ingredient", ""),
                    affected_zones=[BodyZone(z) for z in alert_data.get("affected_zones", [])],
                    recommendation=alert_data.get("recommendation")
                ))
            except Exception as e:
                logger.warning(f"Failed to parse alert: {e}")
        return alerts

    def _parse_body_zone_impacts(self, data: List[Dict]) -> List[BodyZoneImpact]:
        impacts = []
        for impact_data in data:
            try:
                positive = [
                    IngredientEffect(**eff) for eff in impact_data.get("positive_effects", [])
                ]
                negative = [
                    IngredientEffect(**eff) for eff in impact_data.get("negative_effects", [])
                ]
                impacts.append(BodyZoneImpact(
                    zone=BodyZone(impact_data.get("zone")),
                    positive_effects=positive,
                    negative_effects=negative,
                    animation_state=impact_data.get("animation_state", "none")
                ))
            except Exception as e:
                logger.warning(f"Failed to parse body zone impact: {e}")
        return impacts

    def _parse_glucose_curve(self, data: Dict) -> Optional[GlucoseCurve]:
        if not data:
            return None
        return GlucoseCurve(**data)

    def _parse_alternatives(self, data: List[Dict]) -> List[AlternativeProduct]:
        alternatives = []
        for alt_data in data[:3]:  # Max 3 alternatives
            try:
                alternatives.append(AlternativeProduct(**alt_data))
            except Exception as e:
                logger.warning(f"Failed to parse alternative: {e}")
        return alternatives

    def _create_fallback_result(self, request: ScanRequest) -> ScanResult:
        """Create a basic result when Claude API fails."""
        return ScanResult(
            product_name=request.product_name or "Unknown Product",
            barcode=request.barcode,
            impact_score=50,
            confidence_score=0.3,
            processing_time_ms=0,
            alerts=[
                Alert(
                    level=AlertLevel.INFO,
                    title="Analysis Unavailable",
                    message="Unable to perform detailed analysis at this time.",
                    ingredient="",
                    affected_zones=[]
                )
            ]
        )


# Global instance
claude_service = ClaudeService()
