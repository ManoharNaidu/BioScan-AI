"""Seed the vector database with initial ingredient knowledge."""

import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.vector_store import vector_store
from loguru import logger


def load_seed_data() -> list[dict]:
    """Load ingredient data from seed file."""
    seed_path = Path(__file__).parent.parent / "data" / "seed_ingredients.json"

    with open(seed_path, "r") as f:
        data = json.load(f)

    return data.get("ingredients", [])


def seed_database():
    """Initialize vector database with seed ingredients."""
    logger.info("Starting vector database seeding...")

    ingredients = load_seed_data()
    logger.info(f"Loaded {len(ingredients)} ingredients from seed file")

    vector_store.initialize_knowledge_base(ingredients)

    logger.info("Vector database seeding completed successfully!")


if __name__ == "__main__":
    seed_database()
