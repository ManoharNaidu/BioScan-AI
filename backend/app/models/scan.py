from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime


class AlertLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    RED = "red"


class BodyZone(str, Enum):
    BRAIN = "brain"
    HEART = "heart"
    LUNGS = "lungs"
    LIVER = "liver"
    KIDNEYS = "kidneys"
    STOMACH = "stomach"
    INTESTINES = "intestines"
    SKIN = "skin"
    MUSCLES = "muscles"
    BONES = "bones"
    BLOOD = "blood"


class IngredientEffect(BaseModel):
    """Represents the effect of an ingredient on a body zone."""
    ingredient: str
    effect_type: str  # positive, negative, neutral
    description: str
    intensity: int = Field(ge=1, le=10)
    evidence_level: str  # established, emerging, advisory


class BodyZoneImpact(BaseModel):
    """Impact summary for a specific body zone."""
    zone: BodyZone
    positive_effects: List[IngredientEffect] = []
    negative_effects: List[IngredientEffect] = []
    animation_state: str = "none"  # none, glow, pulse, flash


class Macronutrients(BaseModel):
    protein_g: Optional[float] = None
    total_carbs_g: Optional[float] = None
    dietary_fiber_g: Optional[float] = None
    sugars_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    trans_fat_g: Optional[float] = None


class Micronutrients(BaseModel):
    """Vitamins and minerals as % Daily Value."""
    vitamins: Dict[str, float] = Field(default_factory=dict)
    minerals: Dict[str, float] = Field(default_factory=dict)


class ChemicalAdditives(BaseModel):
    """Extracted chemical additives."""
    e_numbers: List[str] = []
    preservatives: List[str] = []
    emulsifiers: List[str] = []
    artificial_sweeteners: List[str] = []
    artificial_dyes: List[str] = []
    flavor_enhancers: List[str] = []


class DerivedMetrics(BaseModel):
    glycemic_index_estimate: Optional[int] = None
    inflammatory_score: int = Field(ge=0, le=10)
    gut_health_score: int = Field(ge=0, le=10)
    antioxidant_load: int = Field(ge=0, le=10)


class HealthProfile(BaseModel):
    """User's health profile for personalization."""
    conditions: List[str] = []
    allergies: List[str] = []
    dietary_restrictions: List[str] = []
    goals: List[str] = []
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class ScanRequest(BaseModel):
    """Request payload for scanning a product."""
    barcode: Optional[str] = None
    ocr_text: Optional[str] = None
    product_name: Optional[str] = None
    image_url: Optional[str] = None
    user_profile: Optional[HealthProfile] = None


class Alert(BaseModel):
    """Personalized alert for the user."""
    level: AlertLevel
    title: str
    message: str
    ingredient: str
    affected_zones: List[BodyZone]
    recommendation: Optional[str] = None


class AlternativeProduct(BaseModel):
    """Recommended alternative product."""
    name: str
    barcode: Optional[str] = None
    clean_score: int
    reason: str
    availability: Optional[str] = None


class GlucoseCurve(BaseModel):
    """Predicted glucose response curve."""
    time_points: List[int]  # minutes post-consumption
    glucose_levels: List[float]  # normalized levels
    peak_time: int
    peak_level: float
    energy_duration_minutes: int


class ScanResult(BaseModel):
    """Complete scan result returned to the client."""
    product_name: str
    barcode: Optional[str] = None
    scan_timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Decomposition
    macronutrients: Optional[Macronutrients] = None
    micronutrients: Optional[Micronutrients] = None
    chemical_additives: Optional[ChemicalAdditives] = None
    derived_metrics: Optional[DerivedMetrics] = None

    # Personalization
    alerts: List[Alert] = []
    body_zone_impacts: List[BodyZoneImpact] = []

    # Visualizations
    glucose_curve: Optional[GlucoseCurve] = None
    impact_score: int = Field(ge=0, le=100)

    # Recommendations
    alternatives: List[AlternativeProduct] = []

    # Metadata
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time_ms: int
