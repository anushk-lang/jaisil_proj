"""
Systems API - Family-based modular system endpoints
Supports the /systems configurator experience
"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============= MODELS =============

class FamilyCount(BaseModel):
    """Component counts for a family system"""
    fixtures: int = 0
    tracks: int = 0
    connectors: int = 0
    drivers: int = 0  # Will be manual-tagged or matched
    accessories: int = 0
    variants: int = 0
    configurable_parents: int = 0


class FamilyMetadata(BaseModel):
    """High-level family metadata"""
    family_name: str
    category: str  # Primary category (e.g., MAGNETIC LIGHT)
    counts: FamilyCount
    mounting_types: List[str] = []
    control_protocols: List[str] = []
    cct_options: List[str] = []
    applications: List[str] = []
    hero_image: Optional[str] = None
    application_images: List[str] = []
    description: Optional[str] = None


class FamilyListResponse(BaseModel):
    """Response for /api/systems/families"""
    families: List[FamilyMetadata]
    total: int
    category_filter: Optional[str] = None


class ComponentOption(BaseModel):
    """Individual component option within a configurator step"""
    product_id: str
    base_code: str
    name: str
    product_type: str
    image: Optional[str] = None
    specs: Dict[str, Any] = {}
    configurator_options: Dict[str, List[str]] = {}  # e.g., {"color_temperature": ["2700K", "3000K"]}
    price_placeholder: Optional[float] = None
    is_available: bool = True
    compatibility_notes: Optional[str] = None


class SystemComponent(BaseModel):
    """A category of components within a family system"""
    component_type: str  # fixtures, tracks, connectors, drivers, accessories
    title: str  # Display title
    description: Optional[str] = None
    options: List[ComponentOption]
    selection_rules: Optional[Dict[str, Any]] = None  # Validation/compatibility rules


class FamilySystemDetail(BaseModel):
    """Complete system data for a family"""
    family_name: str
    category: str
    metadata: FamilyMetadata
    components: List[SystemComponent]  # [fixtures, tracks, drivers, connectors, accessories]
    presets: List[Dict[str, Any]] = []  # Popular pre-configured systems


class ConfigurationItem(BaseModel):
    """Single item in a BOM"""
    product_id: str
    base_code: str
    name: str
    quantity: int
    specs: Dict[str, Any]
    component_type: str


class SystemConfiguration(BaseModel):
    """User's configured system"""
    configuration_id: str
    family_name: str
    created_at: datetime
    items: List[ConfigurationItem]
    total_wattage: Optional[float] = None
    total_length: Optional[float] = None
    validation_status: str  # valid, warning, error
    validation_messages: List[str] = []


class BOMExportRequest(BaseModel):
    """Request to export BOM"""
    configuration_id: str
    format: str  # csv, pdf, json
    include_specs: bool = True
    include_images: bool = False
