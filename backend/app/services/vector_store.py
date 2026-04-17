"""Vector database service for ingredient knowledge retrieval."""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from loguru import logger
import json

from app.core.config import settings


class VectorStore:
    """Manages vector embeddings for ingredient-biological effect mappings."""

    def __init__(self, persist_directory: Optional[str] = None):
        self.persist_directory = persist_directory or settings.vector_db_path

        # Initialize ChromaDB client with persistence
        self.client = chromadb.Client(Settings(
            persist_directory=self.persist_directory,
            anonymized_telemetry=False
        ))

        # Get or create the ingredients collection
        self.collection = self.client.get_or_create_collection(
            name="ingredient_knowledge",
            metadata={"description": "Ingredient to biological effect mappings"}
        )

        logger.info(f"VectorStore initialized at {self.persist_directory}")

    def add_ingredient_knowledge(
        self,
        ingredient_id: str,
        ingredient_name: str,
        effects: List[Dict],
        metadata: Optional[Dict] = None
    ):
        """
        Add ingredient knowledge to the vector store.

        Args:
            ingredient_id: Unique identifier for the ingredient
            ingredient_name: Human-readable name
            effects: List of biological effects with descriptions
            metadata: Additional metadata (category, sources, etc.)
        """
        # Create a text representation for embedding
        effect_texts = [
            f"{effect.get('body_zone', '')}: {effect.get('description', '')}"
            for effect in effects
        ]
        document = f"{ingredient_name}: " + " | ".join(effect_texts)

        self.collection.add(
            documents=[document],
            metadatas=[{
                "ingredient_name": ingredient_name,
                "category": metadata.get("category", "unknown"),
                **(metadata or {})
            }],
            ids=[ingredient_id]
        )

        logger.debug(f"Added ingredient knowledge: {ingredient_name}")

    def query_similar_ingredients(
        self,
        query_text: str,
        n_results: int = 5
    ) -> List[Dict]:
        """
        Query for similar ingredients and their effects.

        Args:
            query_text: Text to search for
            n_results: Number of results to return

        Returns:
            List of matching ingredient records
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )

        return [
            {
                "id": id_,
                "metadata": metadata,
                "document": document
            }
            for id_, metadata, document in zip(
                results["ids"][0],
                results["metadatas"][0],
                results["documents"][0]
            )
        ]

    def get_ingredient_by_name(self, name: str) -> Optional[Dict]:
        """Retrieve ingredient knowledge by exact name match."""
        results = self.collection.get(
            where={"ingredient_name": name}
        )

        if results and results["ids"]:
            return {
                "id": results["ids"][0],
                "metadata": results["metadatas"][0],
                "document": results["documents"][0]
            }
        return None

    def initialize_knowledge_base(self, ingredients: List[Dict]):
        """
        Bulk initialize the knowledge base with ingredient data.

        Args:
            ingredients: List of ingredient records with effects
        """
        for ingredient in ingredients:
            try:
                self.add_ingredient_knowledge(
                    ingredient_id=ingredient["id"],
                    ingredient_name=ingredient["name"],
                    effects=ingredient["effects"],
                    metadata=ingredient.get("metadata", {})
                )
            except Exception as e:
                logger.error(f"Failed to add ingredient {ingredient.get('name')}: {e}")

        logger.info(f"Initialized knowledge base with {len(ingredients)} ingredients")


# Global instance
vector_store = VectorStore()
