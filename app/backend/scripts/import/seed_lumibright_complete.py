"""
Lumibright Complete Product Seed - Based on PDF Catalogue Extraction
Following REAL order code logic with base item codes + configurable options
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime, timezone
import uuid

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client.test_database


async def seed_all_data():
    """Seed complete product database following lumibright.co.uk structure"""
    
    print("\n🌱 Seeding Lumibright Complete Product Database")
    print("=" * 70)
    
    # First, clear existing data
    await db.products.delete_many({})
    await db.product_collections.delete_many({})
    print("✅ Cleared existing data")
    
    # Seed collections first
    await seed_collections()
    
    # Seed comprehensive products (extracted from PDF)
    await seed_comprehensive_products()
    
    # Update product counts
    await update_collection_counts()
    
    print("\n" + "=" * 70)
    print("✅ Database Seeding Complete!")
    print("=" * 70)
    await print_summary()


async def seed_collections():
    """Seed all 13 collections"""
    collections = [
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-indoor",
            "name": "LUMI INDOOR",
            "description": "Comprehensive indoor architectural lighting range",
            "image": "https://lumibright.co.uk/media/catalog/category/recessed.jpg",
            "product_count": 0,
            "display_order": 1
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-outdoor",
            "name": "LUMI OUTDOOR",
            "description": "Weather-resistant exterior lighting solutions",
            "image": "https://lumibright.co.uk/media/catalog/category/GARDEN-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 2
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-pro",
            "name": "LUMI PRO",
            "description": "Professional linear and profile lighting systems",
            "image": "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "product_count": 0,
            "display_order": 3
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-flex",
            "name": "LUMI FLEX",
            "description": "Flexible LED strip and neon flex solutions",
            "image": "https://lumibright.co.uk/media/catalog/category/STRIP-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 4
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-tronix",
            "name": "LUMI TRONIX",
            "description": "LED drivers and control systems",
            "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80",
            "product_count": 0,
            "display_order": 5
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-deco",
            "name": "LUMI DECO",
            "description": "Decorative pendant and ceiling lighting",
            "image": "https://lumibright.co.uk/media/catalog/category/PENDANT-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 6
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-arc",
            "name": "LUMI ARC",
            "description": "Architectural facade and flood lighting",
            "image": "https://lumibright.co.uk/media/catalog/category/FLOOD-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 7
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-sys",
            "name": "LUMI SYS",
            "description": "Track and magnetic rail systems",
            "image": "https://lumibright.co.uk/media/catalog/category/TRACK-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 8
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-ville",
            "name": "LUMI VILLE",
            "description": "Street and urban lighting",
            "image": "https://lumibright.co.uk/media/catalog/category/STREET-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 9
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-brick",
            "name": "LUMI BRICK",
            "description": "Embedded ground and brick lights",
            "image": "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?w=800&q=80",
            "product_count": 0,
            "display_order": 10
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-retro",
            "name": "LUMI RETRO",
            "description": "Vintage and retro-style LED lighting",
            "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=800&q=80",
            "product_count": 0,
            "display_order": 11
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-solar",
            "name": "LUMI SOLAR",
            "description": "Solar-powered outdoor solutions",
            "image": "https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800&q=80",
            "product_count": 0,
            "display_order": 12
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-acoustic",
            "name": "LUMI ACOUSTIC",
            "description": "Acoustic lighting panels",
            "image": "https://lumibright.co.uk/media/catalog/category/acoustic.jpg",
            "product_count": 0,
            "display_order": 13
        }
    ]
    
    await db.product_collections.insert_many(collections)
    print(f"✅ Seeded {len(collections)} collections")


async def seed_comprehensive_products():
    """
    Seed products with REAL item codes and variation logic
    Each product family (e.g., CALLEJON) has multiple base item codes
    Each item code has configurable CCT, Finish, Beam Angle, Dimming options
    """
    
    products = []
    
    # ========== CEILING RECESSED PRODUCTS ==========
    
    # CALLEJON FAMILY (From PDF: L01130-L01141)
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "CALLEJON",
        "name": "CALLEJON Square Ceiling Recessed Downlight",
        "slug": "callejon-ceiling-recessed-downlight",
        "mounting_types": ["Ceiling Recessed"],
        "collection_slug": "lumi-indoor",
        "applications": ["Office", "Education", "Healthcare", "Retail"],
        "category": "Downlights",
        "product_type": "complete_luminaire",
        "description": "Square ceiling recessed downlight with multiple power options and configurations",
        
        # Multiple physical variants with FIXED item codes
        "variants": [
            {
                "item_code": "L01130",
                "power": "7W",
                "dimensions": {"cutout": "45mm", "height": "66mm", "diameter": "51mm"},
                "input": "350mA",
                "lumens": "547",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01131",
                "power": "7W",
                "dimensions": {"cutout": "45mm", "height": "72mm", "diameter": "51mm"},
                "input": "350mA",
                "lumens": "525",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01134",
                "power": "10W",
                "dimensions": {"cutout": "45mm", "height": "94mm", "diameter": "46mm"},
                "input": "250mA",
                "lumens": "697",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            },
            {
                "item_code": "L01138",
                "power": "10W",
                "dimensions": {"cutout": "60mm", "height": "72mm", "diameter": "65mm"},
                "input": "250mA",
                "lumens": "766",
                "ip_rating": "IP44",
                "image": "https://lumibright.co.uk/media/family/CALLEJON.jpg"
            }
        ],
        
        # Configurable options (same for ALL variants)
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/CALLEJON.jpg",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "80/90",
            "warranty": "5 years",
            "certifications": ["CE", "IP44"]
        },
        
        "downloads": {
            "datasheet_pdf": "/downloads/CALLEJON-datasheet.pdf",
            "ies_file": "/downloads/CALLEJON.ies"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # LAZIO FAMILY (From PDF: L01006-L01009)
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "LAZIO",
        "name": "LAZIO Trimless Ceiling Recessed Spot Light",
        "slug": "lazio-trimless-ceiling-recessed-spot",
        "mounting_types": ["Ceiling Recessed"],
        "collection_slug": "lumi-indoor",
        "applications": ["Retail", "Hospitality", "Residential", "Office"],
        "category": "Spot Lights",
        "product_type": "complete_luminaire",
        "description": "Trimless recessed spot light with adjustable beam angles",
        
        "variants": [
            {
                "item_code": "L01006",
                "power": "3W",
                "dimensions": {"cutout": "35mm", "height": "65mm", "diameter": "95mm"},
                "input": "220-240VAC",
                "lumens": "N/A",
                "ip_rating": "IP20",
                "image": "https://lumibright.co.uk/media/family/LAZIO.jpg"
            },
            {
                "item_code": "L01007",
                "power": "8W",
                "dimensions": {"cutout": "45mm", "height": "65mm", "diameter": "95mm"},
                "input": "220-240VAC",
                "lumens": "N/A",
                "ip_rating": "IP20",
                "image": "https://lumibright.co.uk/media/family/LAZIO.jpg"
            },
            {
                "item_code": "L01008",
                "power": "10W",
                "dimensions": {"cutout": "55mm", "height": "67mm", "diameter": "76mm"},
                "input": "220-240VAC",
                "lumens": "N/A",
                "ip_rating": "IP20",
                "image": "https://lumibright.co.uk/media/family/LAZIO.jpg"
            }
        ],
        
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/LAZIO.jpg",
            "https://lumibright.co.uk/media/catalog/product/cache/f5e7fc80f110c63b64f73cfc22411cee/a/b/abcd.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "80/90",
            "warranty": "5 years"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # MISENO FAMILY
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "MISENO",
        "name": "MISENO Adjustable Ceiling Recessed Spot",
        "slug": "miseno-adjustable-ceiling-recessed",
        "mounting_types": ["Ceiling Recessed"],
        "collection_slug": "lumi-indoor",
        "applications": ["Retail", "Galleries", "Museums", "Hospitality"],
        "category": "Spot Lights",
        "product_type": "complete_luminaire",
        "description": "Adjustable recessed spot light with tilt and rotation",
        
        "variants": [
            {
                "item_code": "L01010",
                "power": "7W",
                "dimensions": {"cutout": "60mm", "height": "80mm"},
                "input": "220-240VAC",
                "lumens": "700",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01011",
                "power": "10W",
                "dimensions": {"cutout": "75mm", "height": "90mm"},
                "input": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L01012",
                "power": "15W",
                "dimensions": {"cutout": "90mm", "height": "100mm"},
                "input": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black", "Silver", "Gold"],
            "beam_angle": ["15°", "24°", "36°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/MISENO.jpg",
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "90+",
            "tilt": "30°",
            "rotation": "360°"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # BRASOV FAMILY (From PDF: L01260)
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "BRASOV",
        "name": "BRASOV High-Power Ceiling Recessed Downlight",
        "slug": "brasov-highpower-ceiling-recessed",
        "mounting_types": ["Ceiling Recessed"],
        "collection_slug": "lumi-indoor",
        "applications": ["Office", "Industrial", "Warehouse", "Retail"],
        "category": "Downlights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L01260",
                "power": "18W",
                "dimensions": {"cutout": "105mm", "height": "94mm", "diameter": "135mm"},
                "input": "220-240VAC",
                "lumens": "1980",  # 110LM/W * 18W
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K", "6000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°", "60°"],
            "optics": ["Reflector UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "Triac", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/BRASOV.jpg",
            "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "80/90",
            "efficacy": "110LM/W"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== TRACK LIGHTS ==========
    
    # TUBE TRACK FAMILY
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "TUBE",
        "name": "TUBE Track Mounted Spot Light",
        "slug": "tube-track-spot-light",
        "mounting_types": ["Track Mounted"],
        "collection_slug": "lumi-sys",
        "applications": ["Retail", "Galleries", "Showrooms", "Museums"],
        "category": "Track Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L02050",
                "power": "15W",
                "dimensions": {"length": "150mm", "diameter": "50mm"},
                "input": "Track Power",
                "lumens": "1500",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02051",
                "power": "20W",
                "dimensions": {"length": "180mm", "diameter": "60mm"},
                "input": "Track Power",
                "lumens": "2000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02052",
                "power": "30W",
                "dimensions": {"length": "220mm", "diameter": "70mm"},
                "input": "Track Power",
                "lumens": "3000",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black", "Silver"],
            "beam_angle": ["24°", "36°", "45°"],
            "dimming": ["DALI", "Triac", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/TUBE.jpg",
            "https://lumibright.co.uk/media/catalog/category/TRACK-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "90",
            "tilt": "90°",
            "rotation": "355°"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # CAIRO MAGNETIC TRACK
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "CAIRO",
        "name": "CAIRO Magnetic Track Spot Light",
        "slug": "cairo-magnetic-track-spot",
        "mounting_types": ["Track Mounted", "Magnetic Track"],
        "collection_slug": "lumi-sys",
        "applications": ["Retail", "Office", "Residential"],
        "category": "Track Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L02100",
                "power": "10W",
                "dimensions": {"length": "120mm", "diameter": "45mm"},
                "input": "48V DC",
                "lumens": "1000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L02101",
                "power": "15W",
                "dimensions": {"length": "150mm", "diameter": "50mm"},
                "input": "48V DC",
                "lumens": "1500",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["White", "Black"],
            "beam_angle": ["24°", "36°"],
            "dimming": ["DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/CAIRO.jpg",
            "https://lumibright.co.uk/media/catalog/category/MAGNETIC-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== SURFACE MOUNTED ==========
    
    # GARNET SURFACE SPOT
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "GARNET",
        "name": "GARNET Surface Mounted Spot Light",
        "slug": "garnet-surface-spot-light",
        "mounting_types": ["Ceiling Surface"],
        "collection_slug": "lumi-indoor",
        "applications": ["Retail", "Galleries", "Residential"],
        "category": "Spot Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L03010",
                "power": "10W",
                "dimensions": {"height": "120mm", "diameter": "70mm"},
                "input": "220-240VAC",
                "lumens": "900",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L03011",
                "power": "15W",
                "dimensions": {"height": "140mm", "diameter": "80mm"},
                "input": "220-240VAC",
                "lumens": "1400",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["2700K", "3000K", "4000K"],
            "finish": ["White", "Black", "Gold"],
            "beam_angle": ["24°", "36°"],
            "dimming": ["Non-Dimmable", "DALI", "Triac"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/family/GARNET.jpg",
            "https://lumibright.co.uk/media/catalog/category/SURFACE-LIGHT.jpg",
            "https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "90",
            "tilt": "30°",
            "rotation": "350°"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== CEILING SUSPENDED ==========
    
    # LINEAR PENDANT
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "LINEAR",
        "name": "LINEAR PENDANT Profile System",
        "slug": "linear-pendant-profile-system",
        "mounting_types": ["Ceiling Suspended"],
        "collection_slug": "lumi-pro",
        "applications": ["Office", "Hospitality", "Education", "Retail"],
        "category": "Linear Systems",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L04030",
                "power": "30W",
                "dimensions": {"length": "1200mm", "width": "35mm", "height": "40mm"},
                "input": "220-240VAC",
                "lumens": "3000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L04040",
                "power": "40W",
                "dimensions": {"length": "1500mm", "width": "35mm", "height": "40mm"},
                "input": "220-240VAC",
                "lumens": "4000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L04060",
                "power": "60W",
                "dimensions": {"length": "2000mm", "width": "40mm", "height": "50mm"},
                "input": "220-240VAC",
                "lumens": "6000",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["White", "Black", "Silver"],
            "optics": ["Direct", "Direct/Indirect", "Indirect"],
            "dimming": ["DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/Ceiling_Suspended-01.jpg",
            "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=80"
        ],
        
        "specifications": {
            "cri": "80+",
            "profile_type": "Aluminum Extrusion"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== WALL MOUNTED ==========
    
    # WALL WASHER
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "WASHER",
        "name": "WALL WASHER Up/Down Light",
        "slug": "wall-washer-updown-light",
        "mounting_types": ["Wall Mounted"],
        "collection_slug": "lumi-indoor",
        "applications": ["Hospitality", "Residential", "Outdoor", "Facade"],
        "category": "Wall Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L05020",
                "power": "6W",
                "dimensions": {"height": "100mm", "width": "60mm", "depth": "80mm"},
                "input": "220-240VAC",
                "lumens": "600",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L05021",
                "power": "12W",
                "dimensions": {"height": "150mm", "width": "80mm", "depth": "100mm"},
                "input": "220-240VAC",
                "lumens": "1200",
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["Black", "Gray", "Anthracite"],
            "optics": ["Up/Down", "Up Only", "Down Only"],
            "dimming": ["Non-Dimmable", "DALI"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/wall_l-01_2.jpg",
            "https://lumibright.co.uk/media/catalog/category/WALLWASHER_1.jpg",
            "https://images.unsplash.com/photo-1600566752355-35792bedcfea?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== OUTDOOR - GROUND RECESSED ==========
    
    # INGROUND
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "INGROUND",
        "name": "INGROUND Square Uplight",
        "slug": "inground-square-uplight",
        "mounting_types": ["Ground Recessed"],
        "collection_slug": "lumi-outdoor",
        "applications": ["Landscape", "Facade", "Urban"],
        "category": "Inground Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L06050",
                "power": "5W",
                "dimensions": {"size": "100x100mm", "depth": "120mm"},
                "input": "220-240VAC",
                "lumens": "500",
                "ip_rating": "IP67"
            },
            {
                "item_code": "L06051",
                "power": "10W",
                "dimensions": {"size": "120x120mm", "depth": "150mm"},
                "input": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP67"
            },
            {
                "item_code": "L06052",
                "power": "15W",
                "dimensions": {"size": "150x150mm", "depth": "180mm"},
                "input": "220-240VAC",
                "lumens": "1500",
                "ip_rating": "IP67"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["Stainless Steel", "Black"],
            "beam_angle": ["15°", "30°", "60°"],
            "dimming": ["Non-Dimmable", "DALI"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/INGROUND-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/inground-01.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        
        "specifications": {
            "load_capacity": "2000kg",
            "material": "316 Stainless Steel"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== OUTDOOR - BOLLARD ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "BOLLARD",
        "name": "BOLLARD Modern Path Light",
        "slug": "bollard-modern-path-light",
        "mounting_types": ["Surface Mounted"],
        "collection_slug": "lumi-outdoor",
        "applications": ["Landscape", "Urban", "Residential", "Pathways"],
        "category": "Bollard Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L07080",
                "power": "8W",
                "dimensions": {"height": "600mm", "diameter": "100mm"},
                "input": "220-240VAC",
                "lumens": "800",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L07081",
                "power": "12W",
                "dimensions": {"height": "800mm", "diameter": "120mm"},
                "input": "220-240VAC",
                "lumens": "1200",
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["Anthracite", "Black", "Gray"],
            "optics": ["360° Diffused", "Directional"],
            "dimming": ["Non-Dimmable", "DALI"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/BOLLARD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/bollard.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== OUTDOOR - FLOOD LIGHTS ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "FLOOD",
        "name": "FLOOD PRO Commercial Floodlight",
        "slug": "flood-pro-commercial-floodlight",
        "mounting_types": ["Surface Mounted", "Bracket Mounted"],
        "collection_slug": "lumi-arc",
        "applications": ["Industrial", "Sports", "Facade", "Security"],
        "category": "Flood Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L08050",
                "power": "50W",
                "dimensions": {"width": "220mm", "height": "180mm", "depth": "80mm"},
                "input": "220-240VAC",
                "lumens": "5000",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L08100",
                "power": "100W",
                "dimensions": {"width": "280mm", "height": "230mm", "depth": "100mm"},
                "input": "220-240VAC",
                "lumens": "10000",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L08150",
                "power": "150W",
                "dimensions": {"width": "340mm", "height": "280mm", "depth": "120mm"},
                "input": "220-240VAC",
                "lumens": "15000",
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["4000K", "5000K", "6000K"],
            "finish": ["Black", "Gray"],
            "beam_angle": ["60°", "90°", "120°"],
            "dimming": ["Non-Dimmable", "DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/FLOOD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/flood.jpg",
            "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== OUTDOOR - GARDEN SPIKE ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "GARDEN",
        "name": "GARDEN SPIKE Projector Light",
        "slug": "garden-spike-projector-light",
        "mounting_types": ["Ground Spike"],
        "collection_slug": "lumi-outdoor",
        "applications": ["Landscape", "Garden", "Residential"],
        "category": "Garden Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L09010",
                "power": "5W",
                "dimensions": {"height": "180mm", "diameter": "60mm", "spike": "150mm"},
                "input": "220-240VAC",
                "lumens": "500",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L09011",
                "power": "10W",
                "dimensions": {"height": "220mm", "diameter": "80mm", "spike": "200mm"},
                "input": "220-240VAC",
                "lumens": "1000",
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["Black", "Anthracite"],
            "beam_angle": ["30°", "60°"],
            "dimming": ["Non-Dimmable", "DALI"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/GARDEN-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/GARDEN.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== STREET & POLE LIGHTS ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "STREET",
        "name": "STREET LED Pole Light",
        "slug": "street-led-pole-light",
        "mounting_types": ["Pole Mounted"],
        "collection_slug": "lumi-ville",
        "applications": ["Urban", "Street", "Public Spaces"],
        "category": "Street Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L10060",
                "power": "60W",
                "dimensions": {"length": "400mm", "width": "200mm", "height": "100mm"},
                "input": "220-240VAC",
                "lumens": "6000",
                "ip_rating": "IP66"
            },
            {
                "item_code": "L10100",
                "power": "100W",
                "dimensions": {"length": "500mm", "width": "250mm", "height": "120mm"},
                "input": "220-240VAC",
                "lumens": "10000",
                "ip_rating": "IP66"
            }
        ],
        
        "configuration_options": {
            "cct": ["4000K", "5000K"],
            "finish": ["Gray", "Black"],
            "optics": ["Type II", "Type III", "Type V"],
            "dimming": ["Non-Dimmable", "DALI", "Photocell"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/STREET-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/POLE.jpg",
            "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== PANEL LIGHTS ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "PANEL",
        "name": "PANEL LED Ceiling Panel",
        "slug": "panel-led-ceiling-panel",
        "mounting_types": ["Ceiling Surface", "Ceiling Recessed", "Ceiling Suspended"],
        "collection_slug": "lumi-indoor",
        "applications": ["Office", "Education", "Healthcare"],
        "category": "Panel Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L11036",
                "power": "36W",
                "dimensions": {"size": "600x600mm", "height": "12mm"},
                "input": "220-240VAC",
                "lumens": "3600",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L11048",
                "power": "48W",
                "dimensions": {"size": "600x1200mm", "height": "12mm"},
                "input": "220-240VAC",
                "lumens": "4800",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K", "5000K"],
            "finish": ["White"],
            "optics": ["Prismatic", "Opal", "UGR<19"],
            "dimming": ["Non-Dimmable", "DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/sky.jpg",
            "https://lumibright.co.uk/media/catalog/category/sky_2.jpg",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== ACOUSTIC LIGHTS ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "ACOUSTIC",
        "name": "ACOUSTIC PANEL Suspended Light",
        "slug": "acoustic-panel-suspended-light",
        "mounting_types": ["Ceiling Suspended"],
        "collection_slug": "lumi-acoustic",
        "applications": ["Office", "Education", "Healthcare"],
        "category": "Acoustic Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L12040",
                "power": "40W",
                "dimensions": {"size": "1200x300mm", "height": "50mm"},
                "input": "220-240VAC",
                "lumens": "4000",
                "ip_rating": "IP20"
            },
            {
                "item_code": "L12060",
                "power": "60W",
                "dimensions": {"size": "1500x400mm", "height": "60mm"},
                "input": "220-240VAC",
                "lumens": "6000",
                "ip_rating": "IP20"
            }
        ],
        
        "configuration_options": {
            "cct": ["3000K", "4000K"],
            "finish": ["White", "Gray", "Custom RAL"],
            "optics": ["Direct", "Direct/Indirect"],
            "dimming": ["DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/acoustic.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        
        "specifications": {
            "acoustic_rating": "Class A",
            "nrc": "0.85"
        },
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # ========== HIGH BAY ==========
    
    products.append({
        "product_id": str(uuid.uuid4()),
        "family": "HIGHBAY",
        "name": "HIGH BAY Industrial Light",
        "slug": "highbay-industrial-light",
        "mounting_types": ["Ceiling Suspended", "Bracket Mounted"],
        "collection_slug": "lumi-outdoor",
        "applications": ["Industrial", "Warehouse", "Sports"],
        "category": "Industrial Lights",
        "product_type": "complete_luminaire",
        
        "variants": [
            {
                "item_code": "L13100",
                "power": "100W",
                "dimensions": {"diameter": "300mm", "height": "200mm"},
                "input": "220-240VAC",
                "lumens": "10000",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L13150",
                "power": "150W",
                "dimensions": {"diameter": "350mm", "height": "230mm"},
                "input": "220-240VAC",
                "lumens": "15000",
                "ip_rating": "IP65"
            },
            {
                "item_code": "L13200",
                "power": "200W",
                "dimensions": {"diameter": "400mm", "height": "260mm"},
                "input": "220-240VAC",
                "lumens": "20000",
                "ip_rating": "IP65"
            }
        ],
        
        "configuration_options": {
            "cct": ["4000K", "5000K", "6000K"],
            "finish": ["Gray", "Black"],
            "beam_angle": ["90°", "120°"],
            "dimming": ["Non-Dimmable", "DALI", "0-10V"]
        },
        
        "images": [
            "https://lumibright.co.uk/media/catalog/category/bay.jpg",
            "https://lumibright.co.uk/media/catalog/category/INDUSTRIAL-LIGHTS_1.jpg",
            "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?w=800&q=80"
        ],
        
        "status": "active",
        "created_at": datetime.now(timezone.utc)
    })
    
    # Insert all products
    result = await db.products.insert_many(products)
    print(f"✅ Seeded {len(products)} products with item code variations")
    return products


async def update_collection_counts():
    """Update product counts for each collection"""
    collections = await db.product_collections.find({}).to_list(length=100)
    for collection in collections:
        count = await db.products.count_documents({"collection_slug": collection["slug"]})
        await db.product_collections.update_one(
            {"collection_id": collection["collection_id"]},
            {"$set": {"product_count": count}}
        )
    print(f"✅ Updated collection product counts")


async def print_summary():
    """Print database summary"""
    collections_count = await db.product_collections.count_documents({})
    products_count = await db.products.count_documents({})
    mounting_types_count = await db.mounting_types.count_documents({})
    applications_count = await db.applications.count_documents({})
    
    print("\n📊 Database Summary:")
    print(f"   Collections: {collections_count}")
    print(f"   Products: {products_count}")
    print(f"   Mounting Types: {mounting_types_count}")
    print(f"   Applications: {applications_count}")
    
    # Show product distribution
    print("\n📦 Products by Collection:")
    collections = await db.product_collections.find({}, {"_id": 0, "name": 1, "product_count": 1}).to_list(20)
    for col in sorted(collections, key=lambda x: x.get('product_count', 0), reverse=True):
        if col.get('product_count', 0) > 0:
            print(f"   {col['name']}: {col['product_count']} products")
    
    # Show sample product with variants
    print("\n🔍 Sample Product with Variations:")
    sample = await db.products.find_one({"family": "CALLEJON"})
    if sample:
        print(f"   Family: {sample['family']}")
        print(f"   Name: {sample['name']}")
        print(f"   Variants: {len(sample.get('variants', []))}")
        for v in sample.get('variants', [])[:2]:
            print(f"      - {v['item_code']}: {v['power']}, {v['dimensions'].get('cutout', 'N/A')} cutout, {v['lumens']} lumens")
        print(f"   CCT Options: {sample['configuration_options']['cct']}")
        print(f"   Finish Options: {sample['configuration_options']['finish']}")
        print(f"   Dimming Options: {sample['configuration_options']['dimming']}")


if __name__ == "__main__":
    asyncio.run(seed_all_data())
