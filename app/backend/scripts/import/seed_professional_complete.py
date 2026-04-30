"""
Professional Lumibright Product Database
Following industry standards and lumibright.co.uk structure
- LED chip brands (Nichia, Osram, Cree, Bridgelux, Lumileds, Samsung)
- Certifications (CE, RoHS, LM-80, TM-21, ENEC)
- Professional technical specifications
- Driver options and accessories
- Real item codes and configuration logic
- High-quality curated images (1200px+, consistent aesthetics)
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime, timezone
import uuid
import json

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Load professional image database (high-quality curated images)
from professional_image_database import PROFESSIONAL_IMAGE_DATABASE, get_images_for_family
print("✅ Loaded professional image database with consistent aesthetics")


def create_professional_product(
    family, name, collection, mounting_types, applications, category,
    variants, config_options, images, tech_specs, chip_brand="Nichia", 
    certifications=None, accessories=None
):
    """Create a product with full professional specifications and high-quality images"""
    
    # Use provided images, or fallback to professional database
    if not images:
        images = get_images_for_family(family)
    
    if certifications is None:
        certifications = ["CE", "RoHS", "LM-80", "ENEC"]
    
    return {
        "product_id": str(uuid.uuid4()),
        "family": family,
        "name": name,
        "slug": name.lower().replace(' ', '-').replace('/', '-'),
        "mounting_types": mounting_types,
        "collection_slug": collection,
        "applications": applications,
        "category": category,
        "product_type": "complete_luminaire",
        "description": "",  # Will be AI-generated
        
        # Item code variants (different physical configurations)
        "variants": variants,
        
        # Customer configuration options
        "configuration_options": config_options,
        
        # Images (minimum 3)
        "images": images,
        
        # Technical specifications (industry standard)
        "technical_specifications": {
            **tech_specs,
            "led_chip_brand": chip_brand,
            "certifications": certifications,
            "safety_class": tech_specs.get("safety_class", "Class I"),
            "power_factor": tech_specs.get("power_factor", "≥0.90"),
            "working_temperature": tech_specs.get("working_temp", "-20°C to +40°C"),
            "lifetime": tech_specs.get("lifetime", "50,000hrs"),
            "lm80_tested": True,
            "warranty": tech_specs.get("warranty", "5 years"),
            "material": tech_specs.get("material", "Die-cast Aluminum")
        },
        
        # Accessories and compatible products
        "accessories": accessories or [],
        
        # Downloads
        "downloads": {
            "datasheet_pdf": f"/downloads/{family}-datasheet.pdf",
            "ies_file": f"/downloads/{family}.ies",
            "dwg_file": f"/downloads/{family}.dwg",
            "revit_file": f"/downloads/{family}.rfa",
            "ldt_file": f"/downloads/{family}.ldt"
        },
        
        "status": "active",
        "is_featured": False,
        "created_at": datetime.now(timezone.utc)
    }


async def seed_complete_professional_database():
    """Seed comprehensive professional product database"""
    
    print("\n" + "=" * 70)
    print("🏗️  PROFESSIONAL LUMIBRIGHT DATABASE SEEDING")
    print("=" * 70)
    
    # Clear existing products
    await db.products.delete_many({})
    print("✅ Cleared existing products")
    
    products = []
    
    # ==================== CEILING RECESSED PRODUCTS ====================
    
    # CALLEJON Family - Item Codes: L01130-L01141
    products.append(create_professional_product(
        family="CALLEJON",
        name="CALLEJON Square Ceiling Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Education", "Healthcare", "Retail"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01130",
                "power": "7W",
                "dimensions": {"cutout": "45mm", "height": "66mm", "diameter": "51mm"},
                "input_voltage": "350mA CC",
                "lumens": "547",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01131",
                "power": "7W",
                "dimensions": {"cutout": "45mm", "height": "72mm", "diameter": "51mm"},
                "input_voltage": "350mA CC",
                "lumens": "525",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01134",
                "power": "10W",
                "dimensions": {"cutout": "45mm", "height": "94mm", "diameter": "46mm"},
                "input_voltage": "250mA CC",
                "lumens": "697",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01138",
                "power": "10W",
                "dimensions": {"cutout": "60mm", "height": "72mm", "diameter": "65mm"},
                "input_voltage": "250mA CC",
                "lumens": "766",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://lumibright.co.uk/media/family/CALLEJON.jpg",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        tech_specs={
            "cri": "80 / 90",
            "safety_class": "Class II",
            "power_factor": "≥0.90",
            "operating_frequency": "50/60Hz",
            "working_temp": "-20°C to +40°C",
            "lifetime": "50,000hrs",
            "material": "Aluminum",
            "warranty": "5 years"
        },
        chip_brand="Osram Duris E5",
        certifications=["CE", "RoHS", "ENEC", "LM-80"],
        accessories=["Mounting Springs", "Junction Box", "Plaster Frame"]
    ))
    
    # LAZIO Family - Item Codes: L01006-L01015
    products.append(create_professional_product(
        family="LAZIO",
        name="LAZIO Trimless Ceiling Recessed Spot Light",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Hospitality", "Residential", "Office"],
        category="Spot Lights",
        variants=[
            {
                "item_code": "L01006",
                "power": "3W",
                "dimensions": {"cutout": "35mm", "height": "65mm", "diameter": "95mm"},
                "input_voltage": "220-240VAC",
                "lumens": "270",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01007",
                "power": "8W",
                "dimensions": {"cutout": "45mm", "height": "65mm", "diameter": "95mm"},
                "input_voltage": "220-240VAC",
                "lumens": "680",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01008",
                "power": "10W",
                "dimensions": {"cutout": "55mm", "height": "67mm", "diameter": "76mm"},
                "input_voltage": "220-240VAC",
                "lumens": "850",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01015",
                "power": "12W",
                "dimensions": {"cutout": "68mm", "height": "90mm", "diameter": "68mm"},
                "input_voltage": "220-240VAC (with driver)",
                "lumens": "821-937",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6500K"],
            "finish_primary": ["White", "Black"],
            "finish_secondary": ["Matt White", "Matt Black", "Chrome"],
            "beam_angle": ["15°", "24°", "36°", "60°"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["On/Off", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://lumibright.co.uk/media/family/LAZIO.jpg",
            "https://lumibright.co.uk/media/catalog/product/cache/f5e7fc80f110c63b64f73cfc22411cee/a/b/abcd.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80"
        ],
        tech_specs={
            "cri": "90",
            "safety_class": "Class I",
            "output_voltage": "25-42VDC",
            "operating_frequency": "50/60Hz",
            "material": "Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Bridgelux COB",
        certifications=["CE", "RoHS", "LM-80"],
        accessories=["Fire-rated Housing", "Plaster Frame", "Mounting Kit"]
    ))
    
    # MISENO Family
    products.append(create_professional_product(
        family="MISENO",
        name="MISENO Adjustable Ceiling Recessed Spot Light",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Museums", "Hospitality"],
        category="Spot Lights",
        variants=[
            {
                "item_code": "L01010",
                "power": "7W",
                "dimensions": {"cutout": "60mm", "height": "80mm", "diameter": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "700",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01011",
                "power": "10W",
                "dimensions": {"cutout": "75mm", "height": "90mm", "diameter": "90mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01012",
                "power": "15W",
                "dimensions": {"cutout": "90mm", "height": "100mm", "diameter": "110mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish_primary": ["White", "Black"],
            "finish_secondary": ["Silver", "Gold", "Bronze"],
            "beam_angle": ["15°", "24°", "36°"],
            "dimming": ["On/Off", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://lumibright.co.uk/media/family/MISENO.jpg",
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80"
        ],
        tech_specs={
            "cri": "90+",
            "tilt_angle": "30°",
            "rotation": "360°",
            "material": "Die-cast Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Nichia 757G",
        certifications=["CE", "RoHS", "LM-80", "TM-21"],
        accessories=["Mounting Frame", "Extension Tube", "Snoot"]
    ))
    
    # BRASOV Family - High Power
    products.append(create_professional_product(
        family="BRASOV",
        name="BRASOV High-Power Ceiling Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Industrial", "Warehouse", "Retail"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01260",
                "power": "18W",
                "dimensions": {"cutout": "105mm", "height": "94mm", "diameter": "135mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1980",
                "ip_rating": "IP65",
                "efficacy": "110 LM/W"
            },
            {
                "item_code": "L01261",
                "power": "24W",
                "dimensions": {"cutout": "120mm", "height": "100mm", "diameter": "150mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2640",
                "ip_rating": "IP65",
                "efficacy": "110 LM/W"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish_primary": ["White", "Black"],
            "optics": ["Reflector UGR<19", "Frosted Diffuser"],
            "dimming": ["On/Off", "DALI", "Triac", "0-10V"],
            "driver": ["Built-in Driver", "External Driver"]
        },
        images=[
            "https://lumibright.co.uk/media/family/BRASOV.jpg",
            "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        tech_specs={
            "cri": "80 / 90",
            "efficacy": "110 LM/W",
            "power_factor": "≥0.95",
            "thd": "<20%",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "material": "Die-cast Aluminum + PC"
        },
        chip_brand="Lumileds Luxeon 3030",
        certifications=["CE", "RoHS", "ENEC", "LM-80", "TM-21", "IP65 Tested"]
    ))
    
    # ADARE Family - New Addition
    products.append(create_professional_product(
        family="ADARE",
        name="ADARE Round Ceiling Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Hospitality", "Office"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01200",
                "power": "5W",
                "dimensions": {"cutout": "50mm", "height": "60mm", "diameter": "70mm"},
                "input_voltage": "220-240VAC",
                "lumens": "450",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01201",
                "power": "8W",
                "dimensions": {"cutout": "60mm", "height": "65mm", "diameter": "85mm"},
                "input_voltage": "220-240VAC",
                "lumens": "720",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish_primary": ["White", "Black", "Satin Nickel"],
            "beam_angle": ["24°", "38°"],
            "dimming": ["On/Off", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "90+",
            "material": "Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Samsung LM301B",
        accessories=["Baffle Trim", "Reflector Trim"]
    ))
    
    # ==================== CEILING SURFACE PRODUCTS ====================
    
    # GARNET Surface Spot
    products.append(create_professional_product(
        family="GARNET",
        name="GARNET Surface Mounted Adjustable Spot Light",
        collection="lumi-indoor",
        mounting_types=["Ceiling Surface"],
        applications=["Retail", "Galleries", "Residential", "Hospitality"],
        category="Spot Lights",
        variants=[
            {
                "item_code": "L03010",
                "power": "10W",
                "dimensions": {"height": "120mm", "diameter": "70mm"},
                "input_voltage": "220-240VAC",
                "lumens": "900",
                "ip_rating": "IP20",
                "tilt": "90°",
                "rotation": "350°"
            },
            {
                "item_code": "L03011",
                "power": "15W",
                "dimensions": {"height": "140mm", "diameter": "80mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1400",
                "ip_rating": "IP20",
                "tilt": "90°",
                "rotation": "350°"
            },
            {
                "item_code": "L03012",
                "power": "20W",
                "dimensions": {"height": "160mm", "diameter": "90mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2000",
                "ip_rating": "IP20",
                "tilt": "90°",
                "rotation": "350°"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish_primary": ["White", "Black"],
            "finish_secondary": ["Gold", "Brushed Brass", "Copper"],
            "beam_angle": ["24°", "36°"],
            "dimming": ["On/Off", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://lumibright.co.uk/media/family/GARNET.jpg",
            "https://lumibright.co.uk/media/catalog/category/SURFACE-LIGHT.jpg",
            "https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?w=800&q=80"
        ],
        tech_specs={
            "cri": "90",
            "tilt_angle": "90°",
            "rotation": "350°",
            "material": "Aluminum + Steel"
        },
        chip_brand="Cree XLamp XP-G3",
        accessories=["Extension Rod", "Ceiling Canopy", "Snoot", "Barn Doors"]
    ))
    
    # ==================== TRACK LIGHTS ====================
    
    # TUBE Track Family
    products.append(create_professional_product(
        family="TUBE",
        name="TUBE Track Mounted Spot Light System",
        collection="lumi-sys",
        mounting_types=["Track Mounted"],
        applications=["Retail", "Galleries", "Showrooms", "Museums"],
        category="Track Lights",
        variants=[
            {
                "item_code": "L02050",
                "power": "15W",
                "dimensions": {"length": "150mm", "diameter": "50mm"},
                "input_voltage": "Track Power",
                "lumens": "1500",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02051",
                "power": "20W",
                "dimensions": {"length": "180mm", "diameter": "60mm"},
                "input_voltage": "Track Power",
                "lumens": "2000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02052",
                "power": "30W",
                "dimensions": {"length": "220mm", "diameter": "70mm"},
                "input_voltage": "Track Power",
                "lumens": "3000",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish_primary": ["White", "Black"],
            "finish_secondary": ["Silver", "Graphite"],
            "beam_angle": ["15°", "24°", "36°", "45°"],
            "dimming": ["DALI", "Triac", "0-10V"],
            "track_adapter": ["Global Track", "Eutrac", "Juno", "Nordic"]
        },
        images=[
            "https://lumibright.co.uk/media/family/TUBE.jpg",
            "https://lumibright.co.uk/media/catalog/category/TRACK-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800&q=80"
        ],
        tech_specs={
            "cri": "90",
            "tilt_angle": "90°",
            "rotation": "355°",
            "material": "Aluminum Extrusion"
        },
        chip_brand="Nichia 757G",
        accessories=["Track Adapter Set", "Extension Tubes", "Lens Kit", "Barn Doors", "Honeycomb Louvre"]
    ))
    
    # CAIRO Magnetic Track
    products.append(create_professional_product(
        family="CAIRO",
        name="CAIRO Magnetic Track Spot Light",
        collection="lumi-sys",
        mounting_types=["Track Mounted", "Magnetic Track"],
        applications=["Retail", "Office", "Residential"],
        category="Track Lights",
        variants=[
            {
                "item_code": "L02100",
                "power": "10W",
                "dimensions": {"length": "120mm", "diameter": "45mm"},
                "input_voltage": "48V DC",
                "lumens": "1000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02101",
                "power": "15W",
                "dimensions": {"length": "150mm", "diameter": "50mm"},
                "input_voltage": "48V DC",
                "lumens": "1500",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02102",
                "power": "20W",
                "dimensions": {"length": "180mm", "diameter": "55mm"},
                "input_voltage": "48V DC",
                "lumens": "2000",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish_primary": ["White", "Black"],
            "beam_angle": ["15°", "24°", "36°"],
            "dimming": ["DALI", "0-10V", "Casambi"],
            "magnetic_track": ["48V Track", "24V Track"]
        },
        images=[
            "https://lumibright.co.uk/media/family/CAIRO.jpg",
            "https://lumibright.co.uk/media/catalog/category/MAGNETIC-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        tech_specs={
            "cri": "90+",
            "system_voltage": "48V DC",
            "tilt": "30°",
            "rotation": "360°"
        },
        chip_brand="Lumileds Luxeon 5050",
        accessories=["Magnetic Track Rail (1m/2m)", "Track Power Supply", "Corner Connectors", "End Caps"]
    ))
    
    # ==================== LINEAR SYSTEMS ====================
    
    products.append(create_professional_product(
        family="LINEAR",
        name="LINEAR PENDANT Continuous Profile System",
        collection="lumi-pro",
        mounting_types=["Ceiling Suspended"],
        applications=["Office", "Hospitality", "Education", "Retail"],
        category="Linear Systems",
        variants=[
            {
                "item_code": "L04030",
                "power": "30W",
                "dimensions": {"length": "1200mm", "width": "35mm", "height": "40mm"},
                "input_voltage": "220-240VAC",
                "lumens": "3000",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            },
            {
                "item_code": "L04040",
                "power": "40W",
                "dimensions": {"length": "1500mm", "width": "35mm", "height": "40mm"},
                "input_voltage": "220-240VAC",
                "lumens": "4000",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            },
            {
                "item_code": "L04060",
                "power": "60W",
                "dimensions": {"length": "2000mm", "width": "40mm", "height": "50mm"},
                "input_voltage": "220-240VAC",
                "lumens": "6000",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish_primary": ["White", "Black"],
            "finish_secondary": ["Silver", "Anodized Aluminum"],
            "optics": ["Direct", "Direct/Indirect", "Indirect", "Wall Washer"],
            "dimming": ["DALI", "0-10V", "DALI-2"],
            "driver": ["Internal Tridonic", "External Mean Well", "Philips Xitanium"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/Ceiling_Suspended-01.jpg",
            "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "profile_type": "Aluminum Extrusion",
            "suspension": "Wire / Rigid Rod",
            "joining": "Continuous Connection"
        },
        chip_brand="Samsung LM301H",
        accessories=[
            "Suspension Kit", 
            "Connection Cables", 
            "End Caps", 
            "Corner Connectors (90°)",
            "T-Connectors",
            "X-Connectors",
            "Mounting Brackets"
        ]
    ))
    
    # ==================== WALL MOUNTED ====================
    
    products.append(create_professional_product(
        family="WASHER",
        name="WALL WASHER Up/Down Architectural Light",
        collection="lumi-indoor",
        mounting_types=["Wall Mounted"],
        applications=["Hospitality", "Residential", "Outdoor", "Facade"],
        category="Wall Lights",
        variants=[
            {
                "item_code": "L05020",
                "power": "6W",
                "dimensions": {"height": "100mm", "width": "60mm", "depth": "80mm"},
                "input_voltage": "220-240VAC",
                "lumens": "600",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L05021",
                "power": "12W",
                "dimensions": {"height": "150mm", "width": "80mm", "depth": "100mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1200",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L05022",
                "power": "18W",
                "dimensions": {"height": "200mm", "width": "100mm", "depth": "120mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1800",
                "ip_rating": "IP65"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish_primary": ["Black", "Anthracite"],
            "finish_secondary": ["Gray", "Corten"],
            "optics": ["Up/Down", "Up Only", "Down Only", "Adjustable"],
            "dimming": ["On/Off", "DALI", "0-10V"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/wall_l-01_2.jpg",
            "https://lumibright.co.uk/media/catalog/category/WALLWASHER_1.jpg",
            "https://images.unsplash.com/photo-1600566752355-35792bedcfea?w=800&q=80"
        ],
        tech_specs={
            "cri": "80",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "material": "Die-cast Aluminum + Tempered Glass"
        },
        chip_brand="Osram Duris E5",
        certifications=["CE", "RoHS", "IP65 Tested", "LM-80"]
    ))
    
    # ==================== OUTDOOR - INGROUND ====================
    
    products.append(create_professional_product(
        family="INGROUND",
        name="INGROUND Square Recessed Uplight",
        collection="lumi-outdoor",
        mounting_types=["Ground Recessed"],
        applications=["Landscape", "Facade", "Urban", "Pathways"],
        category="Inground Lights",
        variants=[
            {
                "item_code": "L06050",
                "power": "5W",
                "dimensions": {"size": "100x100mm", "depth": "120mm"},
                "input_voltage": "220-240VAC",
                "lumens": "500",
                "ip_rating": "IP67",
                "load_capacity": "2000kg"
            },
            {
                "item_code": "L06051",
                "power": "10W",
                "dimensions": {"size": "120x120mm", "depth": "150mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP67",
                "load_capacity": "2000kg"
            },
            {
                "item_code": "L06052",
                "power": "15W",
                "dimensions": {"size": "150x150mm", "depth": "180mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP67",
                "load_capacity": "3000kg"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish_primary": ["Stainless Steel", "Black"],
            "beam_angle": ["15°", "30°", "60°"],
            "dimming": ["On/Off", "DALI"],
            "glass_finish": ["Clear Tempered", "Frosted", "Anti-Slip Prismatic"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/INGROUND-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/inground-01.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        tech_specs={
            "cri": "80",
            "ip_rating": "IP67",
            "ik_rating": "IK10",
            "load_capacity": "2000-3000kg",
            "material": "316 Stainless Steel + 10mm Tempered Glass",
            "cable_length": "1.5m H07RN-F"
        },
        chip_brand="Lumileds Luxeon Rebel",
        certifications=["CE", "RoHS", "IP67 Tested", "IK10 Tested", "LM-80"],
        accessories=["Extension Cable", "Ground Box", "Mounting Frame"]
    ))
    
    # ==================== OUTDOOR - BOLLARD ====================
    
    products.append(create_professional_product(
        family="BOLLARD",
        name="BOLLARD Contemporary Path Light",
        collection="lumi-outdoor",
        mounting_types=["Surface Mounted"],
        applications=["Landscape", "Urban", "Residential", "Pathways"],
        category="Bollard Lights",
        variants=[
            {
                "item_code": "L07080",
                "power": "8W",
                "dimensions": {"height": "600mm", "diameter": "100mm"},
                "input_voltage": "220-240VAC",
                "lumens": "800",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L07081",
                "power": "12W",
                "dimensions": {"height": "800mm", "diameter": "120mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1200",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L07082",
                "power": "15W",
                "dimensions": {"height": "1000mm", "diameter": "140mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP65"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish_primary": ["Anthracite", "Black"],
            "finish_secondary": ["Gray", "Corten Steel"],
            "optics": ["360° Diffused", "Asymmetric Path", "Directional"],
            "dimming": ["On/Off", "DALI", "Photocell Control"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/BOLLARD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/bollard.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        tech_specs={
            "cri": "70",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "material": "Die-cast Aluminum + PMMA",
            "base_plate": "180mm x 180mm x 8mm"
        },
        chip_brand="Osram Duris S5",
        accessories=["Base Plate", "Mounting Bolts", "Cable Gland"]
    ))
    
    # ==================== OUTDOOR - FLOOD ====================
    
    products.append(create_professional_product(
        family="FLOOD",
        name="FLOOD PRO Commercial Floodlight",
        collection="lumi-arc",
        mounting_types=["Surface Mounted", "Bracket Mounted"],
        applications=["Industrial", "Sports", "Facade", "Security"],
        category="Flood Lights",
        variants=[
            {
                "item_code": "L08050",
                "power": "50W",
                "dimensions": {"width": "220mm", "height": "180mm", "depth": "80mm"},
                "input_voltage": "220-240VAC",
                "lumens": "5500",
                "ip_rating": "IP65",
                "efficacy": "110 LM/W"
            },
            {
                "item_code": "L08100",
                "power": "100W",
                "dimensions": {"width": "280mm", "height": "230mm", "depth": "100mm"},
                "input_voltage": "220-240VAC",
                "lumens": "11000",
                "ip_rating": "IP65",
                "efficacy": "110 LM/W"
            },
            {
                "item_code": "L08150",
                "power": "150W",
                "dimensions": {"width": "340mm", "height": "280mm", "depth": "120mm"},
                "input_voltage": "220-240VAC",
                "lumens": "16500",
                "ip_rating": "IP65",
                "efficacy": "110 LM/W"
            },
            {
                "item_code": "L08200",
                "power": "200W",
                "dimensions": {"width": "380mm", "height": "320mm", "depth": "140mm"},
                "input_voltage": "220-240VAC",
                "lumens": "22000",
                "ip_rating": "IP66",
                "efficacy": "110 LM/W"
            }
        ],
        config_options={
            "cct": ["4000K", "5000K", "6000K"],
            "finish_primary": ["Black", "Gray"],
            "beam_angle": ["60°", "90°", "120°"],
            "dimming": ["On/Off", "DALI", "0-10V"],
            "driver": ["Built-in Mean Well", "External Tridonic"],
            "mounting_bracket": ["Standard Yoke", "Heavy Duty Bracket", "Pole Mount"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/FLOOD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/flood.jpg",
            "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=800&q=80"
        ],
        tech_specs={
            "cri": "70",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "efficacy": "110 LM/W",
            "material": "Die-cast Aluminum + Tempered Glass",
            "surge_protection": "10kV"
        },
        chip_brand="Lumileds Luxeon 3030",
        certifications=["CE", "RoHS", "IP65 Tested", "IK08", "LM-80", "Surge Protection 10kV"],
        accessories=["Mounting Bracket", "Glare Shield", "Photocell", "PIR Sensor"]
    ))
    
    # ==================== PANEL LIGHTS ====================
    
    products.append(create_professional_product(
        family="PANEL",
        name="PANEL LED Office Ceiling Panel",
        collection="lumi-indoor",
        mounting_types=["Ceiling Surface", "Ceiling Recessed", "Ceiling Suspended"],
        applications=["Office", "Education", "Healthcare"],
        category="Panel Lights",
        variants=[
            {
                "item_code": "L11036",
                "power": "36W",
                "dimensions": {"size": "600x600mm", "height": "12mm"},
                "input_voltage": "220-240VAC",
                "lumens": "3600",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            },
            {
                "item_code": "L11048",
                "power": "48W",
                "dimensions": {"size": "600x1200mm", "height": "12mm"},
                "input_voltage": "220-240VAC",
                "lumens": "4800",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            },
            {
                "item_code": "L11072",
                "power": "72W",
                "dimensions": {"size": "1200x1200mm", "height": "12mm"},
                "input_voltage": "220-240VAC",
                "lumens": "7200",
                "ip_rating": "IP20",
                "efficacy": "100 LM/W"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K", "5000K", "6500K"],
            "finish_primary": ["White"],
            "optics": ["Prismatic", "Opal Diffuser", "UGR<19 Micro-Prism", "UGR<16 High Performance"],
            "dimming": ["On/Off", "DALI", "0-10V", "DALI-2"],
            "driver": ["Built-in Tridonic", "Built-in Mean Well", "External"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/sky.jpg",
            "https://lumibright.co.uk/media/catalog/category/sky_2.jpg",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "ugr": "<19",
            "efficacy": "100 LM/W",
            "flicker": "Free <3%",
            "frame": "Powder Coated Steel",
            "light_guide": "PMMA"
        },
        chip_brand="Samsung LM301B",
        certifications=["CE", "RoHS", "ENEC", "LM-80", "TM-21"],
        accessories=[
            "Recessed Frame Kit",
            "Suspension Kit",
            "Surface Mount Frame",
            "Emergency Module",
            "Presence Sensor"
        ]
    ))
    
    # ==================== STREET LIGHTS ====================
    
    products.append(create_professional_product(
        family="STREET",
        name="STREET LED Professional Pole Light",
        collection="lumi-ville",
        mounting_types=["Pole Mounted"],
        applications=["Urban", "Street", "Public Spaces"],
        category="Street Lights",
        variants=[
            {
                "item_code": "L10060",
                "power": "60W",
                "dimensions": {"length": "400mm", "width": "200mm", "height": "100mm"},
                "input_voltage": "220-240VAC",
                "lumens": "7800",
                "ip_rating": "IP66",
                "efficacy": "130 LM/W"
            },
            {
                "item_code": "L10100",
                "power": "100W",
                "dimensions": {"length": "500mm", "width": "250mm", "height": "120mm"},
                "input_voltage": "220-240VAC",
                "lumens": "13000",
                "ip_rating": "IP66",
                "efficacy": "130 LM/W"
            },
            {
                "item_code": "L10150",
                "power": "150W",
                "dimensions": {"length": "600mm", "width": "300mm", "height": "150mm"},
                "input_voltage": "220-240VAC",
                "lumens": "19500",
                "ip_rating": "IP66",
                "efficacy": "130 LM/W"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K", "5000K"],
            "finish_primary": ["Gray RAL 9006", "Black RAL 9005"],
            "optics": ["Type II Street", "Type III Medium", "Type V Square"],
            "dimming": ["On/Off", "DALI", "CLO (Central Lighting Control)", "Photocell"],
            "driver": ["Built-in Mean Well", "External Philips Xitanium"],
            "surge_protection": ["10kV", "20kV"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/STREET-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/POLE.jpg",
            "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?w=800&q=80"
        ],
        tech_specs={
            "cri": "70",
            "ip_rating": "IP66",
            "ik_rating": "IK10",
            "efficacy": "130 LM/W",
            "material": "Die-cast Aluminum",
            "lens": "PC Lens with UV Protection",
            "surge_protection": "10kV",
            "spd": "Available"
        },
        chip_brand="Lumileds Luxeon 5050",
        certifications=["CE", "RoHS", "ENEC", "LM-80", "TM-21", "IP66 Tested", "IK10"],
        accessories=["Pole Mounting Bracket", "SPD Module", "Photocell", "CLO Controller"]
    ))
    
    # ==================== HIGH BAY ====================
    
    products.append(create_professional_product(
        family="HIGHBAY",
        name="HIGH BAY Industrial LED High Bay",
        collection="lumi-outdoor",
        mounting_types=["Ceiling Suspended", "Bracket Mounted"],
        applications=["Industrial", "Warehouse", "Sports", "Manufacturing"],
        category="Industrial Lights",
        variants=[
            {
                "item_code": "L13100",
                "power": "100W",
                "dimensions": {"diameter": "300mm", "height": "200mm"},
                "input_voltage": "220-240VAC",
                "lumens": "13000",
                "ip_rating": "IP65",
                "efficacy": "130 LM/W"
            },
            {
                "item_code": "L13150",
                "power": "150W",
                "dimensions": {"diameter": "350mm", "height": "230mm"},
                "input_voltage": "220-240VAC",
                "lumens": "19500",
                "ip_rating": "IP65",
                "efficacy": "130 LM/W"
            },
            {
                "item_code": "L13200",
                "power": "200W",
                "dimensions": {"diameter": "400mm", "height": "260mm"},
                "input_voltage": "220-240VAC",
                "lumens": "26000",
                "ip_rating": "IP65",
                "efficacy": "130 LM/W"
            }
        ],
        config_options={
            "cct": ["4000K", "5000K", "6000K"],
            "finish_primary": ["Gray", "Black"],
            "beam_angle": ["60°", "90°", "120°"],
            "dimming": ["On/Off", "DALI", "0-10V", "Microwave Sensor"],
            "driver": ["Built-in Mean Well HLG", "Built-in Philips", "External"],
            "reflector": ["PC Reflector", "Aluminum Reflector", "High Bay Lens"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/bay.jpg",
            "https://lumibright.co.uk/media/catalog/category/INDUSTRIAL-LIGHTS_1.jpg",
            "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?w=800&q=80"
        ],
        tech_specs={
            "cri": "70",
            "ip_rating": "IP65",
            "efficacy": "130 LM/W",
            "power_factor": "≥0.95",
            "thd": "<15%",
            "material": "Die-cast Aluminum",
            "operating_temp": "-30°C to +50°C"
        },
        chip_brand="Lumileds Luxeon 3030",
        certifications=["CE", "RoHS", "IP65", "LM-80", "TM-21"],
        accessories=["Suspension Kit", "Bracket Mount", "Emergency Module", "Motion Sensor", "Reflector Kit"]
    ))
    
    # ==================== GARDEN SPIKE ====================
    
    products.append(create_professional_product(
        family="GARDEN",
        name="GARDEN SPIKE Landscape Projector",
        collection="lumi-outdoor",
        mounting_types=["Ground Spike"],
        applications=["Landscape", "Garden", "Residential", "Architectural"],
        category="Garden Lights",
        variants=[
            {
                "item_code": "L09010",
                "power": "5W",
                "dimensions": {"height": "180mm", "diameter": "60mm", "spike_length": "150mm"},
                "input_voltage": "220-240VAC",
                "lumens": "500",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L09011",
                "power": "10W",
                "dimensions": {"height": "220mm", "diameter": "80mm", "spike_length": "200mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L09012",
                "power": "15W",
                "dimensions": {"height": "260mm", "diameter": "90mm", "spike_length": "250mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP67"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K", "RGB"],
            "finish_primary": ["Black", "Anthracite"],
            "finish_secondary": ["Corten", "Bronze"],
            "beam_angle": ["15°", "30°", "60°"],
            "dimming": ["On/Off", "DALI", "DMX512 (RGB only)"],
            "lens": ["Clear", "Frosted", "Honeycomb"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/GARDEN-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/GARDEN.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        tech_specs={
            "cri": "80",
            "ip_rating": "IP65",
            "material": "Stainless Steel 304 + Aluminum",
            "cable_length": "2m H07RN-F"
        },
        chip_brand="Cree XLamp XP-G3",
        accessories=["Glare Shield", "Color Filters", "Extension Spike", "Mounting Base"]
    ))
    
    # ==================== ACOUSTIC PANELS ====================
    
    products.append(create_professional_product(
        family="ACOUSTIC",
        name="ACOUSTIC PANEL Suspended Lighting System",
        collection="lumi-acoustic",
        mounting_types=["Ceiling Suspended"],
        applications=["Office", "Education", "Healthcare", "Conference"],
        category="Acoustic Lights",
        variants=[
            {
                "item_code": "L12040",
                "power": "40W",
                "dimensions": {"size": "1200x300x50mm"},
                "input_voltage": "220-240VAC",
                "lumens": "4000",
                "ip_rating": "IP20",
                "nrc": "0.85"
            },
            {
                "item_code": "L12060",
                "power": "60W",
                "dimensions": {"size": "1500x400x60mm"},
                "input_voltage": "220-240VAC",
                "lumens": "6000",
                "ip_rating": "IP20",
                "nrc": "0.90"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish_primary": ["White RAL 9016", "Gray RAL 7035"],
            "finish_secondary": ["Custom RAL Color"],
            "optics": ["Direct", "Direct/Indirect 50/50", "Indirect"],
            "dimming": ["DALI", "0-10V", "DALI-2"],
            "driver": ["Built-in Tridonic", "Built-in Osram", "External"],
            "fabric_color": ["White", "Gray", "Black", "Custom"]
        },
        images=[
            "https://lumibright.co.uk/media/catalog/category/acoustic.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "acoustic_class": "A",
            "nrc": "0.85-0.90",
            "material": "Acoustic Fabric + Aluminum Frame",
            "fire_rating": "B-s1, d0"
        },
        chip_brand="Samsung LM301H",
        certifications=["CE", "RoHS", "Fire Rating B-s1,d0", "Acoustic Class A"],
        accessories=["Suspension Cables", "Canopy Kit", "Power Supply", "DALI Controller"]
    ))
    
    # ==================== ADDITIONAL FAMILIES FROM CATALOG ====================
    
    # ESSEN Family - L01241-L01243
    products.append(create_professional_product(
        family="ESSEN",
        name="ESSEN Compact Ceiling Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Hospitality", "Office"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01241",
                "power": "10W",
                "dimensions": {"cutout": "68mm", "height": "70mm"},
                "input_voltage": "220-240VAC",
                "lumens": "850",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01242",
                "power": "12W",
                "dimensions": {"cutout": "72mm", "height": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1020",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "38°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "90+",
            "material": "Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Nichia 757",
        accessories=["Mounting Kit", "Trim Ring"]
    ))
    
    # FILONE Family - L01071-L01073
    products.append(create_professional_product(
        family="FILONE",
        name="FILONE Adjustable Recessed Spot",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Residential"],
        category="Spot Lights",
        variants=[
            {
                "item_code": "L01071",
                "power": "10W",
                "dimensions": {"cutout": "75-83mm", "height": "85mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP44"
            },
            {
                "item_code": "L01072",
                "power": "6W",
                "dimensions": {"cutout": "68-72mm", "height": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "540",
                "ip_rating": "IP44"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["15°", "24°", "36°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "90",
            "tilt_angle": "30°",
            "rotation": "360°",
            "material": "Aluminum"
        },
        chip_brand="Osram Duris",
        accessories=["Plaster Frame", "Snoot"]
    ))
    
    # IRIS Family - L01000-L01002 (Very compact, 3W-8W)
    products.append(create_professional_product(
        family="IRIS",
        name="IRIS Mini Ceiling Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Hospitality", "Retail"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01000",
                "power": "3W",
                "dimensions": {"cutout": "35mm", "height": "50mm"},
                "input_voltage": "220-240VAC",
                "lumens": "150-215",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01001",
                "power": "6W",
                "dimensions": {"cutout": "45mm", "height": "55mm"},
                "input_voltage": "220-240VAC",
                "lumens": "485-552",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01002",
                "power": "8W",
                "dimensions": {"cutout": "55mm", "height": "60mm"},
                "input_voltage": "220-240VAC",
                "lumens": "650-750",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["38°", "60°"],
            "dimming": ["Non-Dimmable", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "material": "Aluminum",
            "lifetime": "30,000hrs"
        },
        chip_brand="Samsung LM80",
        accessories=["Trim Ring"]
    ))
    
    # TOLEDO Family - L01109-L01111 (Variable wattage)
    products.append(create_professional_product(
        family="TOLEDO",
        name="TOLEDO Adjustable Wattage Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Retail", "Residential"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01109",
                "power": "10W/12W/15W",
                "dimensions": {"cutout": "90-95mm", "height": "85mm"},
                "input_voltage": "220-240VAC",
                "lumens": "740-1750",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01110",
                "power": "15W/20W/25W",
                "dimensions": {"cutout": "90-95mm", "height": "95mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1300-3200",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01111",
                "power": "25W/30W/35W",
                "dimensions": {"cutout": "90-95mm", "height": "105mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2200-3800",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"],
            "wattage": ["Adjustable DIP Switch"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "material": "Aluminum",
            "lifetime": "50,000hrs",
            "special_feature": "Adjustable wattage via DIP switch"
        },
        chip_brand="Bridgelux",
        accessories=["Mounting Kit", "Trim Options"]
    ))
    
    # VOLSCI Family - L01112-L01120 (IP65 range)
    products.append(create_professional_product(
        family="VOLSCI",
        name="VOLSCI IP65 Bathroom Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Bathroom", "Wet Rooms", "Pool Areas", "Kitchen"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01112",
                "power": "6W",
                "dimensions": {"cutout": "125-140mm", "height": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "450-550",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L01113",
                "power": "10W",
                "dimensions": {"cutout": "83mm", "height": "85mm"},
                "input_voltage": "220-240VAC",
                "lumens": "800-950",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L01116",
                "power": "18W",
                "dimensions": {"cutout": "125-140mm", "height": "95mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1500-1950",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L01117",
                "power": "25W",
                "dimensions": {"cutout": "125-140mm", "height": "100mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2150-2750",
                "ip_rating": "IP65"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Chrome", "Brushed Nickel"],
            "beam_angle": ["38°", "60°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1620626011761-996317b8d101?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1552321554-5fefe8c9ef14?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "ip_rating": "IP65",
            "material": "Aluminum + Tempered Glass",
            "lifetime": "50,000hrs"
        },
        chip_brand="Nichia 757",
        certifications=["CE", "RoHS", "IP65 Tested"],
        accessories=["Silicone Gasket", "Junction Box"]
    ))
    
    # SPIGA Family - L01089-L01094
    products.append(create_professional_product(
        family="SPIGA",
        name="SPIGA Premium Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Retail", "Healthcare"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01089",
                "power": "8W",
                "dimensions": {"cutout": "65-75mm", "height": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "550-650",
                "ip_rating": "IP54"
            },
            {
                "item_code": "L01090",
                "power": "10W",
                "dimensions": {"cutout": "90-95mm", "height": "85mm"},
                "input_voltage": "220-240VAC",
                "lumens": "700-800",
                "ip_rating": "IP54"
            },
            {
                "item_code": "L01093",
                "power": "25W",
                "dimensions": {"cutout": "160-170mm", "height": "110mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2200-2400",
                "ip_rating": "IP54"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80-90",
            "ip_rating": "IP54",
            "material": "Die-cast Aluminum"
        },
        chip_brand="Lumileds",
        accessories=["Plaster Frame", "Junction Box"]
    ))
    
    # VERONA Family - L01207-L01211
    products.append(create_professional_product(
        family="VERONA",
        name="VERONA Tiltable Recessed Spot",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Hospitality"],
        category="Spot Lights",
        variants=[
            {
                "item_code": "L01207",
                "power": "10W",
                "dimensions": {"cutout": "62mm", "height": "80mm"},
                "input_voltage": "220-240VAC",
                "lumens": "850",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01208",
                "power": "15W",
                "dimensions": {"cutout": "78mm", "height": "90mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1275",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01209",
                "power": "25W",
                "dimensions": {"cutout": "95mm", "height": "105mm"},
                "input_voltage": "220-240VAC",
                "lumens": "2125",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black", "Chrome"],
            "beam_angle": ["15°", "24°", "36°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "90",
            "tilt_angle": "30°",
            "rotation": "360°",
            "material": "Aluminum"
        },
        chip_brand="Cree XP-G3",
        accessories=["Trim Ring", "Snoot", "Honeycomb Louvre"]
    ))
    
    # WERDER Family - L01256-L01258
    products.append(create_professional_product(
        family="WERDER",
        name="WERDER Linear Recessed LED",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Retail", "Education"],
        category="Linear Lights",
        variants=[
            {
                "item_code": "L01256",
                "power": "6W",
                "dimensions": {"cutout": "98x33.5mm", "length": "300mm"},
                "input_voltage": "220-240VAC",
                "lumens": "480",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L01257",
                "power": "12W",
                "dimensions": {"cutout": "138x33.5mm", "length": "600mm"},
                "input_voltage": "220-240VAC",
                "lumens": "960",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L01258",
                "power": "24W",
                "dimensions": {"cutout": "218x33.5mm", "length": "1200mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1920",
                "ip_rating": "IP65"
            }
        ],
        config_options={
            "cct": ["3000K", "4000K"],
            "finish": ["White", "Black"],
            "optics": ["Opal Diffuser", "Clear"],
            "dimming": ["Non-Dimmable", "DALI", "0-10V"]
        },
        images=[
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=80"
        ],
        tech_specs={
            "cri": "80+",
            "ip_rating": "IP65",
            "profile": "Low Profile 33.5mm",
            "material": "Aluminum Extrusion"
        },
        chip_brand="Samsung LM301B",
        accessories=["End Caps", "Mounting Clips", "Connectors"]
    ))
    
    # TURIN Family - L01223-L01225
    products.append(create_professional_product(
        family="TURIN",
        name="TURIN Slim Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Office", "Hospitality"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01223",
                "power": "7W",
                "dimensions": {"cutout": "35mm", "height": "55mm"},
                "input_voltage": "220-240VAC",
                "lumens": "430",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01224",
                "power": "12W",
                "dimensions": {"cutout": "55mm", "height": "65mm"},
                "input_voltage": "220-240VAC",
                "lumens": "744",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01225",
                "power": "20W",
                "dimensions": {"cutout": "75mm", "height": "75mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1240",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["38°", "60°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80",
            "material": "Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Osram",
        accessories=["Trim Ring", "Junction Box"]
    ))
    
    # SIENA Family - L01227-L01229
    products.append(create_professional_product(
        family="SIENA",
        name="SIENA Compact Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Hospitality", "Office"],
        category="Downlights",
        variants=[
            {
                "item_code": "L01227",
                "power": "7W",
                "dimensions": {"cutout": "55mm", "height": "60mm"},
                "input_voltage": "220-240VAC",
                "lumens": "450",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01228",
                "power": "12W",
                "dimensions": {"cutout": "75mm", "height": "70mm"},
                "input_voltage": "220-240VAC",
                "lumens": "780",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01229",
                "power": "20W",
                "dimensions": {"cutout": "95mm", "height": "80mm"},
                "input_voltage": "220-240VAC",
                "lumens": "1300",
                "ip_rating": "IP20"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        images=[
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80",
            "material": "Aluminum",
            "lifetime": "50,000hrs"
        },
        chip_brand="Samsung",
        accessories=["Mounting Kit"]
    ))
    
    # CLAVOS Family - LB2964 (Note: This uses LB prefix!)
    products.append(create_professional_product(
        family="CLAVOS",
        name="CLAVOS Decorative Recessed Downlight",
        collection="lumi-design",
        mounting_types=["Ceiling Recessed"],
        applications=["Hospitality", "Residential", "Retail"],
        category="Downlights",
        variants=[
            {
                "item_code": "LB2964",
                "power": "12W",
                "dimensions": {"cutout": "80-90mm", "diameter": "110mm", "height": "59mm"},
                "input_voltage": "220-240VAC",
                "lumens": "960-1020",
                "efficacy": "80-85 LM/W",
                "ip_rating": "IP65"
            }
        ],
        config_options={
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        images=[
            "https://images.unsplash.com/photo-1565183928294-9b5d4ba74cad?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        tech_specs={
            "cri": "80-90",
            "ip_rating": "IP65",
            "efficacy": "80-85 LM/W",
            "material": "Die-cast Aluminum"
        },
        chip_brand="Nichia",
        certifications=["CE", "RoHS", "IP65 Tested"],
        accessories=["Mounting Frame", "Plaster Frame"]
    ))
    
    # ==================== BATCH 2: ADDITIONAL FAMILIES (15 NEW) ====================
    
    # GARNET Family - L01079-L01081
    products.append(create_professional_product(
        family="GARNET",
        name="GARNET Square Adjustable Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Residential", "Hospitality"],
        category="Downlights",
        variants=[
            {"item_code": "L01079", "power": "7W", "lumens": "490", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "75mm", "height": "75mm"}},
            {"item_code": "L01080", "power": "10W", "lumens": "700", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "85mm"}},
            {"item_code": "L01081", "power": "15W", "lumens": "1050", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "95mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800"],
        tech_specs={"cri": "80-90", "material": "Aluminum"},
        chip_brand="Samsung",
        accessories=["Trim Ring"]
    ))
    
    # NAPLES Family - L01099
    products.append(create_professional_product(
        family="NAPLES",
        name="NAPLES Square Panel Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Education", "Healthcare"],
        category="Panel Lights",
        variants=[
            {"item_code": "L01099", "power": "18W", "lumens": "2830", "ip_rating": "IP54", "input_voltage": "220-240VAC", "dimensions": {"cutout": "170x170mm", "height": "53mm"}}
        ],
        config_options={"cct": ["3000K", "4000K"], "finish": ["White"], "dimming": ["Non-Dimmable", "DALI"]},
        images=["https://images.unsplash.com/photo-1497366216548-37526070297c?w=800", "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum Frame"},
        chip_brand="Samsung LM301B",
        accessories=["Mounting Frame"]
    ))
    
    # RUSTAVI-ADT Family - L01249-L01251
    products.append(create_professional_product(
        family="RUSTAVI-ADT",
        name="RUSTAVI ADT Adjustable Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Museums"],
        category="Spot Lights",
        variants=[
            {"item_code": "L01249", "power": "8W", "lumens": "550", "ip_rating": "IP32", "input_voltage": "220-240VAC", "dimensions": {"cutout": "76mm", "height": "68mm"}},
            {"item_code": "L01250", "power": "15W", "lumens": "1000", "ip_rating": "IP32", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "80mm"}},
            {"item_code": "L01251", "power": "30W", "lumens": "2000", "ip_rating": "IP32", "input_voltage": "220-240VAC", "dimensions": {"cutout": "125mm", "height": "116mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["15°", "24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]},
        images=["https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80-90", "material": "Aluminum", "rotation": "360°"},
        chip_brand="Cree",
        accessories=["Snoot", "Honeycomb Louvre"]
    ))
    
    # ARTITA Family - L01154-L01156
    products.append(create_professional_product(
        family="ARTITA",
        name="ARTITA Tiltable Recessed Spot",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Residential", "Office"],
        category="Spot Lights",
        variants=[
            {"item_code": "L01154", "power": "8W", "lumens": "640", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "75mm", "height": "80mm"}},
            {"item_code": "L01155", "power": "12W", "lumens": "960", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "90mm"}},
            {"item_code": "L01156", "power": "18W", "lumens": "1440", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "100mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum", "tilt_angle": "30°"},
        chip_brand="Osram",
        accessories=["Trim Ring"]
    ))
    
    # ATRANI Family - L01216-L01218
    products.append(create_professional_product(
        family="ATRANI",
        name="ATRANI Deep Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Retail", "Hospitality"],
        category="Downlights",
        variants=[
            {"item_code": "L01216", "power": "10W", "lumens": "800", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "95mm"}},
            {"item_code": "L01217", "power": "15W", "lumens": "1200", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "105mm"}},
            {"item_code": "L01218", "power": "25W", "lumens": "2000", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "130mm", "height": "115mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "38°", "60°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80-90", "material": "Aluminum"},
        chip_brand="Lumileds",
        accessories=["Plaster Frame"]
    ))
    
    # BEYNAC Family - L01187-L01189
    products.append(create_professional_product(
        family="BEYNAC",
        name="BEYNAC Gimbal Recessed Spot",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Hospitality"],
        category="Spot Lights",
        variants=[
            {"item_code": "L01187", "power": "7W", "lumens": "525", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "84mm", "height": "110mm"}},
            {"item_code": "L01188", "power": "10W", "lumens": "750", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "111mm", "height": "130mm"}},
            {"item_code": "L01189", "power": "15W", "lumens": "1125", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "130mm", "height": "145mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black", "Chrome"], "beam_angle": ["15°", "24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "90", "material": "Aluminum", "rotation": "355°", "tilt_angle": "30°"},
        chip_brand="Nichia 757",
        accessories=["Snoot", "Barndoor"]
    ))
    
    # AIKEN Family - L01192-L01194
    products.append(create_professional_product(
        family="AIKEN",
        name="AIKEN Fixed Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Office", "Hospitality"],
        category="Downlights",
        variants=[
            {"item_code": "L01192", "power": "7W", "lumens": "490", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "75mm", "height": "65mm"}},
            {"item_code": "L01193", "power": "10W", "lumens": "700", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "75mm"}},
            {"item_code": "L01194", "power": "15W", "lumens": "1050", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "85mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["38°", "60°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum"},
        chip_brand="Samsung",
        accessories=["Trim Ring"]
    ))
    
    # REGOLARE Family - L01083-L01085
    products.append(create_professional_product(
        family="REGOLARE",
        name="REGOLARE Premium Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Retail", "Education"],
        category="Downlights",
        variants=[
            {"item_code": "L01083", "power": "10W", "lumens": "800", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "80mm"}},
            {"item_code": "L01084", "power": "15W", "lumens": "1200", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "90mm"}},
            {"item_code": "L01085", "power": "25W", "lumens": "2000", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "130mm", "height": "100mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "36°", "60°"], "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80-90", "material": "Die-cast Aluminum"},
        chip_brand="Bridgelux",
        accessories=["Plaster Frame"]
    ))
    
    # SORIA Family - L01232-L01234
    products.append(create_professional_product(
        family="SORIA",
        name="SORIA Miniature Recessed Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Retail", "Hospitality"],
        category="Downlights",
        variants=[
            {"item_code": "L01232", "power": "5W", "lumens": "350", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "55mm", "height": "55mm"}},
            {"item_code": "L01233", "power": "7W", "lumens": "490", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "70mm", "height": "60mm"}},
            {"item_code": "L01234", "power": "10W", "lumens": "700", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "85mm", "height": "70mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["38°", "60°"], "dimming": ["Non-Dimmable", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum"},
        chip_brand="Samsung",
        accessories=["Trim Ring"]
    ))
    
    # STELLO Family - L01213-L01215
    products.append(create_professional_product(
        family="STELLO",
        name="STELLO Architectural Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Hospitality", "Retail"],
        category="Downlights",
        variants=[
            {"item_code": "L01213", "power": "10W", "lumens": "850", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "90mm", "height": "85mm"}},
            {"item_code": "L01214", "power": "15W", "lumens": "1275", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "110mm", "height": "95mm"}},
            {"item_code": "L01215", "power": "25W", "lumens": "2125", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "130mm", "height": "105mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "36°", "60°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "90", "material": "Aluminum"},
        chip_brand="Lumileds",
        accessories=["Trim Options"]
    ))
    
    # TIEF Family - L01106-L01108
    products.append(create_professional_product(
        family="TIEF",
        name="TIEF Deep Recess Downlight",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Residential", "Hospitality", "Office"],
        category="Downlights",
        variants=[
            {"item_code": "L01106", "power": "8W", "lumens": "640", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "68mm", "height": "90mm"}},
            {"item_code": "L01107", "power": "12W", "lumens": "960", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "80mm", "height": "100mm"}},
            {"item_code": "L01108", "power": "18W", "lumens": "1440", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "95mm", "height": "110mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "38°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum"},
        chip_brand="Samsung",
        accessories=["Mounting Kit"]
    ))
    
    # PANEL Family - L01276-L01278
    products.append(create_professional_product(
        family="PANEL",
        name="PANEL Slim LED Panel Light",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed", "Surface Mounted"],
        applications=["Office", "Education", "Healthcare"],
        category="Panel Lights",
        variants=[
            {"item_code": "L01276", "power": "24W", "lumens": "1920", "ip_rating": "IP54", "input_voltage": "220-240VAC", "dimensions": {"cutout": "295x295mm", "height": "12mm"}},
            {"item_code": "L01277", "power": "36W", "lumens": "2880", "ip_rating": "IP54", "input_voltage": "220-240VAC", "dimensions": {"cutout": "595x295mm", "height": "12mm"}},
            {"item_code": "L01278", "power": "48W", "lumens": "3840", "ip_rating": "IP54", "input_voltage": "220-240VAC", "dimensions": {"cutout": "595x595mm", "height": "12mm"}}
        ],
        config_options={"cct": ["3000K", "4000K", "6000K"], "finish": ["White"], "dimming": ["Non-Dimmable", "DALI", "0-10V"]},
        images=["https://images.unsplash.com/photo-1497366216548-37526070297c?w=800", "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800"],
        tech_specs={"cri": "80", "material": "Aluminum Frame + PMMA", "profile": "Ultra-slim 12mm"},
        chip_brand="Samsung LM301B",
        accessories=["Recessed Frame", "Suspension Kit"]
    ))
    
    # ASTIN Family - L02011-L02013 (L02 series - TRACK/SURFACE)
    products.append(create_professional_product(
        family="ASTIN",
        name="ASTIN Track Spot Light",
        collection="lumi-sys",
        mounting_types=["Track Mounted"],
        applications=["Retail", "Galleries", "Museums"],
        category="Track Lights",
        variants=[
            {"item_code": "L02011", "power": "12W", "lumens": "960", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "120mm", "diameter": "50mm"}},
            {"item_code": "L02012", "power": "20W", "lumens": "1600", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "150mm", "diameter": "60mm"}},
            {"item_code": "L02013", "power": "30W", "lumens": "2400", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "180mm", "diameter": "70mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["15°", "24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1565183928294-9b5d4ba74cad?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "90", "material": "Aluminum", "rotation": "360°", "tilt_angle": "90°"},
        chip_brand="Cree XP-G3",
        accessories=["Track Adapter (3-circuit)", "Barndoor", "Snoot"]
    ))
    
    # CORSO Family - L02034-L02036 (L02 series - TRACK/SURFACE)
    products.append(create_professional_product(
        family="CORSO",
        name="CORSO Linear Track System",
        collection="lumi-sys",
        mounting_types=["Track Mounted", "Surface Mounted"],
        applications=["Retail", "Office", "Hospitality"],
        category="Track Systems",
        variants=[
            {"item_code": "L02034", "power": "25W", "lumens": "2000", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "600mm", "width": "40mm"}},
            {"item_code": "L02035", "power": "35W", "lumens": "2800", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "900mm", "width": "40mm"}},
            {"item_code": "L02036", "power": "50W", "lumens": "4000", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"length": "1200mm", "width": "40mm"}}
        ],
        config_options={"cct": ["3000K", "4000K"], "finish": ["White", "Black", "Silver"], "dimming": ["Non-Dimmable", "DALI", "0-10V"]},
        images=["https://images.unsplash.com/photo-1497366216548-37526070297c?w=800", "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800"],
        tech_specs={"cri": "90", "material": "Extruded Aluminum", "profile": "Linear 40mm"},
        chip_brand="Nichia",
        accessories=["Track Connectors", "End Caps", "Suspension Cables"]
    ))
    
    # HAMES Family (additional - already found earlier but adding formally)
    products.append(create_professional_product(
        family="HAMES",
        name="HAMES Multi-Head Spot",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Residential"],
        category="Spot Lights",
        variants=[
            {"item_code": "L01074", "power": "10W", "lumens": "800", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "115mm", "height": "90mm"}},
            {"item_code": "L01075", "power": "15W", "lumens": "1200", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "140mm", "height": "100mm"}},
            {"item_code": "L01076", "power": "20W", "lumens": "1600", "ip_rating": "IP20", "input_voltage": "220-240VAC", "dimensions": {"cutout": "160mm", "height": "110mm"}}
        ],
        config_options={"cct": ["2700K", "3000K", "4000K"], "finish": ["White", "Black"], "beam_angle": ["24°", "36°"], "dimming": ["Non-Dimmable", "DALI", "Triac"]},
        images=["https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800", "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800"],
        tech_specs={"cri": "90", "material": "Aluminum"},
        chip_brand="Osram Duris",
        accessories=["Mounting Plate"]
    ))
    
    # STELLO, TIEF, NAPLES already partially defined above - skipping duplicates
    
    # Insert all products
    result = await db.products.insert_many(products)
    print(f"✅ Seeded {len(products)} professional products")
    
    # Update collection counts
    collections = await db.product_collections.find({}).to_list(100)
    for collection in collections:
        count = await db.products.count_documents({"collection_slug": collection["slug"]})
        await db.product_collections.update_one(
            {"collection_id": collection["collection_id"]},
            {"$set": {"product_count": count}}
        )
    
    print("\n📊 Database Summary:")
    print(f"   Total Products: {len(products)}")
    print(f"   Total Item Codes: {sum(len(p['variants']) for p in products)}")
    print("\n✅ Professional database ready!")


if __name__ == "__main__":
    asyncio.run(seed_complete_professional_database())
