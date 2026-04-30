"""
MongoDB Models for Product System - Multi-Taxonomy with Configurator Support
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from enum import Enum
import uuid


# ============= ENUMS =============

class ProductType(str, Enum):
    """Product type for configurator logic"""
    COMPLETE_LUMINAIRE = "complete_luminaire"
    LED_STRIP = "led_strip"
    NEON_FLEX = "neon_flex"
    PROFILE = "profile"
    DRIVER = "driver"
    ACCESSORY = "accessory"


class DriverType(str, Enum):
    """Driver types for power supply products"""
    CONSTANT_VOLTAGE = "constant_voltage"
    CONSTANT_CURRENT = "constant_current"
    INTEGRATED = "integrated"


class ProductStatus(str, Enum):
    """Product lifecycle status"""
    ACTIVE = "active"
    DISCONTINUED = "discontinued"
    COMING_SOON = "coming_soon"


# ============= CONFIGURATOR MODELS =============

class RequiredComponents(BaseModel):
    """Components required for incomplete products"""
    driver: bool = False
    profile: bool = False
    controller: bool = False
    accessories: List[str] = []


class CompatibleWith(BaseModel):
    """Compatibility matrix for configurator"""
    drivers: List[str] = []  # List of compatible driver product_ids
    profiles: List[str] = []
    controllers: List[str] = []
    led_strips: List[str] = []
    accessories: List[str] = []


class ConfiguratorRules(BaseModel):
    """Rules for configurator validation"""
    min_driver_wattage_formula: Optional[str] = None  # e.g., "total_length * 10 * 1.2"
    max_run_length: Optional[str] = None  # e.g., "5m"
    voltage_drop_threshold: Optional[str] = None  # e.g., "10%"
    profile_groove_size: Optional[str] = None  # e.g., "12mm"
    controller_channels: Optional[int] = None  # e.g., 3 for RGB


class Downloads(BaseModel):
    """Downloadable technical files"""
    datasheet_pdf: Optional[str] = None
    ies_file: Optional[str] = None
    ldt_file: Optional[str] = None
    dwg_file: Optional[str] = None
    revit_file: Optional[str] = None
    installation_manual: Optional[str] = None
    gldf_file: Optional[str] = None


# ============= SPECIFICATION MODELS =============

class ElectricalSpecs(BaseModel):
    """Electrical specifications"""
    voltage: Optional[str] = None
    power: Optional[str] = None
    power_factor: Optional[str] = None
    driver_included: bool = False
    driver_type: Optional[str] = None
    dimming: List[str] = []


class OpticalSpecs(BaseModel):
    """Optical specifications"""
    lumens: Optional[int] = None
    cri: Optional[str] = None
    cct_options: List[str] = []
    beam_angles: List[int] = []
    color_rendering: Optional[str] = None
    optics: Optional[str] = None




class ProductVariation(BaseModel):
    """
    Represents a FIXED physical variant with its own item code
    Example: LAZIO has L01006 (3W/35mm), L01007 (8W/45mm), L01008 (10W/55mm)
    Each has different dimensions and power
    """
    item_code: str  # E.g., "L01006", "L01130"
    power: str      # E.g., "3W", "8W", "12W"
    dimensions: Dict[str, str]  # E.g., {"cutout": "35mm", "height": "65mm", "diameter": "95mm"}
    input_voltage: str  # E.g., "220-240VAC" or "350mA"
    lumens: str     # E.g., "547LM"
    ip_rating: str  # E.g., "IP20", "IP44", "IP65"
    
    # Customer-selectable options for THIS variant
    cct_options: List[str] = ["2700K", "3000K", "4000K", "6000K"]
    finish_options: List[str] = ["White", "Black"]
    beam_angle_options: List[str] = ["24°", "36°"]
    dimming_options: List[str] = ["Non-Dimmable", "DALI", "Triac", "0-10V"]
    optics_options: List[str] = ["Reflector UGR<19"]
    
    is_available: bool = True


class OrderCodeBuilder(BaseModel):
    """
    Generates final order code from customer selections
    Format: [ITEM_CODE]-[CCT]-[FINISH]-[BEAM]-[DIMMING]
    Example: L01006-3000K-WH-24-DALI
    """
    item_code: str
    cct: str
    finish: str
    beam_angle: str
    dimming: str
    optics: Optional[str] = None
    
    def generate_order_code(self) -> str:
        """Generate final order code from selections"""
        # Abbreviate finish
        finish_abbr = {
            "White": "WH",
            "Black": "BK",
            "Chrome": "CH",
            "Gold": "GD",
            "Silver": "SL",
            "Matt White": "MW",
            "Matt Black": "MB",
            "Stainless": "SS",
            "Anthracite": "AN",
            "Gray": "GR"
        }.get(self.finish, self.finish[:2].upper())
        
        # Abbreviate dimming
        dimming_abbr = {
            "Non-Dimmable": "ND",
            "DALI": "DALI",
            "Triac": "TRIAC",
            "0-10V": "0-10V",
            "Dali Dimmable": "DALI",
            "Triac Dimmable": "TRIAC",
            "0/1-10 Dimmable": "0-10V"
        }.get(self.dimming, "ND")
        
        # Extract numeric beam angle
        beam = self.beam_angle.replace("°", "").strip()
        
        return f"{self.item_code}-{self.cct}-{finish_abbr}-{beam}-{dimming_abbr}"

class PhysicalSpecs(BaseModel):
    """Physical specifications"""
    dimensions: Optional[str] = None
    cutout: Optional[str] = None
    weight: Optional[str] = None
    material: Optional[str] = None
    finish: Optional[str] = None


class ProtectionSpecs(BaseModel):
    """Protection specifications"""
    ip_rating: Optional[str] = None
    ik_rating: Optional[str] = None
    protection_class: Optional[str] = None


class ThermalSpecs(BaseModel):
    """Thermal specifications"""
    operating_temp: Optional[str] = None
    thermal_management: Optional[str] = None


class Specifications(BaseModel):
    """Complete technical specifications"""
    electrical: Optional[ElectricalSpecs] = None
    optical: Optional[OpticalSpecs] = None
    physical: Optional[PhysicalSpecs] = None
    protection: Optional[ProtectionSpecs] = None
    thermal: Optional[ThermalSpecs] = None


# ============= COMPONENT-SPECIFIC MODELS =============

class StripSpecifications(BaseModel):
    """LED Strip specific specs"""
    voltage: Optional[str] = None
    power_per_meter: Optional[str] = None
    led_type: Optional[str] = None
    led_density: Optional[str] = None
    width: Optional[str] = None
    ip_rating: Optional[str] = None
    cuttable: bool = True
    cut_interval: Optional[str] = None
    rgb_channels: Optional[int] = None
    addressable: bool = False


class DriverSpecifications(BaseModel):
    """Driver specific specs"""
    output_voltage: Optional[str] = None
    max_power: Optional[str] = None
    input_voltage: Optional[str] = None
    efficiency: Optional[str] = None
    driver_type: Optional[str] = None
    dimmable: bool = False
    dimming_protocols: List[str] = []
    protection: List[str] = []
    certifications: List[str] = []


class ProfileSpecifications(BaseModel):
    """Profile specific specs"""
    type: Optional[str] = None  # surface, recessed, suspended, corner
    groove_width: Optional[str] = None
    length: Optional[str] = None
    material: Optional[str] = None
    finish: Optional[str] = None
    color: Optional[str] = None
    includes_diffuser: bool = False
    diffuser_type: Optional[str] = None
    includes_end_caps: bool = False
    cuttable: bool = True

# Collection Model
class Collection(BaseModel):
    collection_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    slug: str
    name: str
    description: str
    image_url: str
    product_count: int = 0
    display_order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Category Model
class Category(BaseModel):
    category_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    slug: str
    name: str
    collection_slug: str
    description: Optional[str] = None
    product_count: int = 0
    display_order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ============= MAIN MODELS =============

class Product(BaseModel):
    """Enhanced Product model with multi-taxonomy and configurator support"""
    # Identity
    product_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sku: str
    name: str
    slug: str
    
    # Multi-Taxonomy Navigation (CRITICAL FOR UI)
    mounting_types: List[str] = []  # e.g., ["Ceiling Recessed", "Track Mounted"]
    collection_slug: str  # e.g., "lumi-indoor"
    applications: List[str] = []  # e.g., ["Retail", "Hospitality", "Office"]
    family: Optional[str] = None  # e.g., "GRAIN"
    
    # Product Type & Configurator Logic
    product_type: ProductType = ProductType.COMPLETE_LUMINAIRE
    is_configurable: bool = False
    requires_components: Optional[RequiredComponents] = None
    compatible_with: Optional[CompatibleWith] = None
    configurator_rules: Optional[ConfiguratorRules] = None
    
    # Technical Specifications (Structured)
    specifications: Optional[Specifications] = None
    
    # Component-Specific Specs (only for component products)
    strip_specifications: Optional[StripSpecifications] = None
    driver_specifications: Optional[DriverSpecifications] = None
    profile_specifications: Optional[ProfileSpecifications] = None
    
    # Legacy flat specs (keep for backward compatibility)
    power: Optional[str] = None
    lumens: Optional[int] = None
    cri: Optional[str] = None
    voltage: Optional[str] = None
    cct_options: List[str] = []
    beam_angles: List[int] = []
    ip_rating: Optional[str] = None
    dimensions: Optional[str] = None
    mounting: Optional[str] = None  # Deprecated: use mounting_types[]
    
    # Variants
    colors: List[str] = []
    
    # Media
    images: List[str] = []
    videos: List[str] = []
    
    # Downloads (Technical Files)
    downloads: Optional[Downloads] = None
    
    # Features & Description
    features: List[str] = []
    description: Optional[str] = None
    keywords: List[str] = []
    
    # Pricing (optional - not displayed in UI per user requirement)
    price: Optional[float] = None
    msrp: Optional[float] = None
    
    # Status
    status: ProductStatus = ProductStatus.ACTIVE
    is_new: bool = False
    is_featured: bool = False
    stock_status: Optional[str] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MountingType(BaseModel):
    """Mounting type taxonomy"""
    mounting_type_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # e.g., "Ceiling Recessed"
    slug: str  # e.g., "ceiling-recessed"
    description: str
    icon_url: Optional[str] = None
    category: str  # indoor | outdoor | specialized
    product_count: int = 0
    display_order: int = 0


class Application(BaseModel):
    """Application/Sector taxonomy"""
    application_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # e.g., "Retail"
    slug: str  # e.g., "retail"
    description: str
    icon_url: Optional[str] = None
    parent_category: Optional[str] = None  # Commercial | Residential | Specialized
    product_count: int = 0
    display_order: int = 0


# Response Models
class ProductListResponse(BaseModel):
    products: List[Product]
    total: int
    page: int
    per_page: int
    filters_available: dict

class CollectionResponse(BaseModel):
    collections: List[Collection]

class CategoryResponse(BaseModel):
    categories: List[Category]
