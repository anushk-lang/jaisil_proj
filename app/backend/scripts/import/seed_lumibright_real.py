"""
Lumibright Real Product Seed Script
Based on actual lumibright.co.uk structure with real product images
One product = Multiple spec variations (user selects CCT, color, beam angle to get order code)
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime, timezone
import uuid

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client.test_database


async def seed_collections():
    """Seed all 13 collections matching lumibright structure"""
    collections = [
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-indoor",
            "name": "LUMI INDOOR",
            "description": "Premium indoor architectural lighting solutions for commercial and residential spaces",
            "image": "https://lumibright.co.uk/media/catalog/category/recessed.jpg",
            "product_count": 0,
            "display_order": 1
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-outdoor",
            "name": "LUMI OUTDOOR",
            "description": "Weather-resistant exterior lighting for facades, landscapes, and urban spaces",
            "image": "https://lumibright.co.uk/media/catalog/category/GARDEN-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 2
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-pro",
            "name": "LUMI PRO",
            "description": "Professional-grade linear and profile lighting systems",
            "image": "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "product_count": 0,
            "display_order": 3
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-flex",
            "name": "LUMI FLEX",
            "description": "Flexible LED strip and neon flex systems",
            "image": "https://images.unsplash.com/photo-1493723843671-1d655e66ac1c?w=800&q=80",
            "product_count": 0,
            "display_order": 4
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-tronix",
            "name": "LUMI TRONIX",
            "description": "LED drivers, controllers, and power management systems",
            "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80",
            "product_count": 0,
            "display_order": 5
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-deco",
            "name": "LUMI DECO",
            "description": "Decorative pendant, ceiling, and wall lighting",
            "image": "https://lumibright.co.uk/media/catalog/category/PENDANT-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 6
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-arc",
            "name": "LUMI ARC",
            "description": "Architectural facade and floodlighting systems",
            "image": "https://lumibright.co.uk/media/catalog/category/FLOOD-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 7
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-sys",
            "name": "LUMI SYS",
            "description": "Track lighting systems and magnetic rails",
            "image": "https://lumibright.co.uk/media/catalog/category/TRACK-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 8
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-ville",
            "name": "LUMI VILLE",
            "description": "Street, pole, and urban landscape lighting",
            "image": "https://lumibright.co.uk/media/catalog/category/STREET-LIGHT_1.jpg",
            "product_count": 0,
            "display_order": 9
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-brick",
            "name": "LUMI BRICK",
            "description": "Embedded ground and brick lighting systems",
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
            "description": "Solar-powered outdoor lighting solutions",
            "image": "https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800&q=80",
            "product_count": 0,
            "display_order": 12
        },
        {
            "collection_id": str(uuid.uuid4()),
            "slug": "lumi-acoustic",
            "name": "LUMI ACOUSTIC",
            "description": "Acoustic lighting panels for sound management",
            "image": "https://lumibright.co.uk/media/catalog/category/acoustic.jpg",
            "product_count": 0,
            "display_order": 13
        }
    ]
    
    await db.product_collections.delete_many({})
    await db.product_collections.insert_many(collections)
    print(f"✅ Seeded {len(collections)} collections")


async def seed_products():
    """
    Seed products with REAL images from lumibright.co.uk
    Following their logic: ONE product with MULTIPLE spec variations
    """
    
    products = []
    
    def create_product(name, sku, collection, mounting_types, applications, family, images, specs, variations):
        """
        Helper to create product with variation support
        variations = list of dicts with keys: cct_options, colors, beam_angles, power_options
        """
        return {
            "product_id": str(uuid.uuid4()),
            "sku": sku,
            "name": name,
            "slug": name.lower().replace(' ', '-').replace('/', '-'),
            "mounting_types": mounting_types,
            "collection_slug": collection,
            "applications": applications,
            "family": family,
            "product_type": "complete_luminaire",
            "is_configurable": len(variations) > 0,
            **specs,
            "images": images,
            "variations": variations,  # NEW: Store all spec variations
            "downloads": {
                "datasheet_pdf": f"/downloads/{sku}-datasheet.pdf",
                "ies_file": f"/downloads/{sku}.ies",
                "dwg_file": f"/downloads/{sku}.dwg"
            },
            "features": ["High CRI >90", "Dimmable", "Energy efficient", "5-year warranty"],
            "description": f"{name} - Professional specification-grade architectural lighting",
            "price": None,
            "is_featured": False,
            "is_new": False,
            "status": "active",
            "stock_status": "in_stock",
            "created_at": datetime.now(timezone.utc)
        }
    
    # ===== CEILING RECESSED PRODUCTS =====
    # Based on real lumibright.co.uk products
    
    products.append(create_product(
        name="LAZIO SERIES Trimless Ceiling Recessed Spot Light",
        sku="LAZIO-SERIES",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Hospitality", "Office", "Residential"],
        family="LAZIO",
        images=[
            "https://lumibright.co.uk/media/catalog/product/cache/f5e7fc80f110c63b64f73cfc22411cee/a/b/abcd.jpg",
            "https://lumibright.co.uk/media/family/LAZIO.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80"
        ],
        specs={
            "power": "8W / 10W / 12W",
            "lumens": "600-937",
            "cri": "90",
            "ip_rating": "IP20",
            "beam_angles": [15, 24, 36, 60],
            "material": "Aluminum",
            "warranty": "5 years"
        },
        variations=[
            {"power": "8W", "cct": "2700K", "color": "White", "beam_angle": 24},
            {"power": "8W", "cct": "3000K", "color": "White", "beam_angle": 36},
            {"power": "10W", "cct": "3000K", "color": "Black", "beam_angle": 24},
            {"power": "12W", "cct": "2700K", "color": "Matt White", "beam_angle": 15},
            {"power": "12W", "cct": "3000K", "color": "Matt Black", "beam_angle": 24},
            {"power": "12W", "cct": "4000K", "color": "Chrome", "beam_angle": 36},
            {"power": "12W", "cct": "6500K", "color": "White", "beam_angle": 60}
        ]
    ))
    
    products.append(create_product(
        name="MISENO Adjustable Ceiling Recessed Spot Light",
        sku="MISENO-SERIES",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Retail", "Galleries", "Museums", "Residential"],
        family="MISENO",
        images=[
            "https://lumibright.co.uk/media/family/MISENO.jpg",
            "https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80"
        ],
        specs={
            "power": "7W / 10W / 15W",
            "lumens": "700-1500",
            "cri": "90+",
            "ip_rating": "IP20",
            "beam_angles": [15, 24, 36],
            "material": "Die-cast Aluminum"
        },
        variations=[
            {"power": "7W", "cct": "3000K", "color": "White", "beam_angle": 24},
            {"power": "10W", "cct": "3000K", "color": "Black", "beam_angle": 15},
            {"power": "15W", "cct": "4000K", "color": "Silver", "beam_angle": 36}
        ]
    ))
    
    products.append(create_product(
        name="CALLEJON Square Ceiling Recessed Downlight",
        sku="CALLEJON-SERIES",
        collection="lumi-indoor",
        mounting_types=["Ceiling Recessed"],
        applications=["Office", "Education", "Healthcare", "Retail"],
        family="CALLEJON",
        images=[
            "https://lumibright.co.uk/media/family/CALLEJON.jpg",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        specs={
            "power": "12W / 18W / 24W",
            "lumens": "1200-2400",
            "cri": "80+",
            "ip_rating": "IP44",
            "beam_angles": [60, 90],
            "material": "Aluminum"
        },
        variations=[
            {"power": "12W", "cct": "4000K", "color": "White", "beam_angle": 60},
            {"power": "18W", "cct": "4000K", "color": "White", "beam_angle": 90},
            {"power": "24W", "cct": "5000K", "color": "White", "beam_angle": 90}
        ]
    ))
    
    # ===== CEILING SURFACE PRODUCTS =====
    
    products.append(create_product(
        name="GARNET Surface Mounted Spot Light",
        sku="GARNET-SERIES",
        collection="lumi-indoor",
        mounting_types=["Ceiling Surface"],
        applications=["Retail", "Galleries", "Residential"],
        family="GARNET",
        images=[
            "https://lumibright.co.uk/media/family/GARNET.jpg",
            "https://lumibright.co.uk/media/catalog/category/SURFACE-LIGHT.jpg",
            "https://images.unsplash.com/photo-1556912172-45b7abe8b7e1?w=800&q=80"
        ],
        specs={
            "power": "10W / 15W",
            "lumens": "900-1400",
            "cri": "90",
            "ip_rating": "IP20",
            "beam_angles": [24, 36],
            "material": "Aluminum"
        },
        variations=[
            {"power": "10W", "cct": "3000K", "color": "Black", "beam_angle": 24},
            {"power": "15W", "cct": "3000K", "color": "White", "beam_angle": 36},
            {"power": "15W", "cct": "4000K", "color": "Gold", "beam_angle": 24}
        ]
    ))
    
    # ===== TRACK LIGHTS =====
    
    products.append(create_product(
        name="TUBE Track Mounted Spot Light",
        sku="TUBE-TRACK",
        collection="lumi-sys",
        mounting_types=["Track Mounted"],
        applications=["Retail", "Galleries", "Showrooms"],
        family="TUBE",
        images=[
            "https://lumibright.co.uk/media/family/TUBE.jpg",
            "https://lumibright.co.uk/media/catalog/category/TRACK-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800&q=80"
        ],
        specs={
            "power": "15W / 20W / 30W",
            "lumens": "1500-3000",
            "cri": "90",
            "ip_rating": "IP20",
            "beam_angles": [24, 36, 45],
            "material": "Aluminum"
        },
        variations=[
            {"power": "15W", "cct": "3000K", "color": "Black", "beam_angle": 24},
            {"power": "20W", "cct": "3000K", "color": "White", "beam_angle": 36},
            {"power": "30W", "cct": "4000K", "color": "Silver", "beam_angle": 45}
        ]
    ))
    
    products.append(create_product(
        name="CAIRO Magnetic Track Spot Light",
        sku="CAIRO-TRACK",
        collection="lumi-sys",
        mounting_types=["Track Mounted", "Magnetic Track"],
        applications=["Retail", "Office", "Residential"],
        family="CAIRO",
        images=[
            "https://lumibright.co.uk/media/family/CAIRO.jpg",
            "https://lumibright.co.uk/media/catalog/category/MAGNETIC-LIGHT_1.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        specs={
            "power": "10W / 15W",
            "lumens": "1000-1500",
            "cri": "90+",
            "ip_rating": "IP20",
            "beam_angles": [24, 36],
            "material": "Aluminum"
        },
        variations=[
            {"power": "10W", "cct": "3000K", "color": "Black", "beam_angle": 24},
            {"power": "15W", "cct": "3000K", "color": "White", "beam_angle": 36}
        ]
    ))
    
    # ===== CEILING SUSPENDED / PENDANT =====
    
    products.append(create_product(
        name="LINEAR PENDANT Profile System",
        sku="LINEAR-PEND",
        collection="lumi-pro",
        mounting_types=["Ceiling Suspended"],
        applications=["Office", "Hospitality", "Education"],
        family="LINEAR",
        images=[
            "https://lumibright.co.uk/media/catalog/category/Ceiling_Suspended-01.jpg",
            "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=80"
        ],
        specs={
            "power": "30W / 40W / 60W",
            "lumens": "3000-6000",
            "cri": "80+",
            "ip_rating": "IP20",
            "beam_angles": [120],
            "material": "Aluminum Profile"
        },
        variations=[
            {"power": "30W", "cct": "4000K", "color": "White", "beam_angle": 120},
            {"power": "40W", "cct": "4000K", "color": "Silver", "beam_angle": 120},
            {"power": "60W", "cct": "4000K", "color": "Black", "beam_angle": 120}
        ]
    ))
    
    # ===== WALL MOUNTED =====
    
    products.append(create_product(
        name="WALL WASHER Up/Down Light",
        sku="WALL-WASHER",
        collection="lumi-indoor",
        mounting_types=["Wall Mounted"],
        applications=["Hospitality", "Residential", "Outdoor"],
        family="WASHER",
        images=[
            "https://lumibright.co.uk/media/catalog/category/wall_l-01_2.jpg",
            "https://lumibright.co.uk/media/catalog/category/WALLWASHER_1.jpg",
            "https://images.unsplash.com/photo-1600566752355-35792bedcfea?w=800&q=80"
        ],
        specs={
            "power": "6W / 12W",
            "lumens": "600-1200",
            "cri": "80",
            "ip_rating": "IP65",
            "beam_angles": [90],
            "material": "Die-cast Aluminum"
        },
        variations=[
            {"power": "6W", "cct": "3000K", "color": "Black", "beam_angle": 90},
            {"power": "12W", "cct": "3000K", "color": "Gray", "beam_angle": 90}
        ]
    ))
    
    # ===== INGROUND / UPLIGHTERS =====
    
    products.append(create_product(
        name="INGROUND Square Uplight",
        sku="INGROUND-SQ",
        collection="lumi-outdoor",
        mounting_types=["Ground Recessed"],
        applications=["Landscape", "Facade", "Urban"],
        family="INGROUND",
        images=[
            "https://lumibright.co.uk/media/catalog/category/INGROUND-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/inground-01.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        specs={
            "power": "5W / 10W / 15W",
            "lumens": "500-1500",
            "cri": "80",
            "ip_rating": "IP67",
            "beam_angles": [15, 30],
            "material": "Stainless Steel"
        },
        variations=[
            {"power": "5W", "cct": "3000K", "color": "Stainless", "beam_angle": 15},
            {"power": "10W", "cct": "3000K", "color": "Stainless", "beam_angle": 30},
            {"power": "15W", "cct": "4000K", "color": "Black", "beam_angle": 30}
        ]
    ))
    
    # ===== BOLLARD LIGHTS =====
    
    products.append(create_product(
        name="BOLLARD Modern Path Light",
        sku="BOLLARD-PATH",
        collection="lumi-outdoor",
        mounting_types=["Surface Mounted"],
        applications=["Landscape", "Urban", "Residential"],
        family="BOLLARD",
        images=[
            "https://lumibright.co.uk/media/catalog/category/BOLLARD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/bollard.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        specs={
            "power": "8W / 12W",
            "lumens": "800-1200",
            "cri": "70",
            "ip_rating": "IP65",
            "beam_angles": [360],
            "material": "Aluminum + PC"
        },
        variations=[
            {"power": "8W", "cct": "3000K", "color": "Anthracite", "beam_angle": 360},
            {"power": "12W", "cct": "4000K", "color": "Black", "beam_angle": 360}
        ]
    ))
    
    # ===== FLOOD LIGHTS =====
    
    products.append(create_product(
        name="FLOOD PRO Commercial Floodlight",
        sku="FLOOD-COMM",
        collection="lumi-arc",
        mounting_types=["Surface Mounted", "Bracket Mounted"],
        applications=["Industrial", "Sports", "Facade"],
        family="FLOOD",
        images=[
            "https://lumibright.co.uk/media/catalog/category/FLOOD-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/flood.jpg",
            "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=800&q=80"
        ],
        specs={
            "power": "50W / 100W / 150W",
            "lumens": "5000-15000",
            "cri": "70",
            "ip_rating": "IP65",
            "beam_angles": [60, 90, 120],
            "material": "Die-cast Aluminum"
        },
        variations=[
            {"power": "50W", "cct": "4000K", "color": "Black", "beam_angle": 60},
            {"power": "100W", "cct": "5000K", "color": "Black", "beam_angle": 90},
            {"power": "150W", "cct": "6000K", "color": "Gray", "beam_angle": 120}
        ]
    ))
    
    # ===== PROJECTOR / GARDEN LIGHTS =====
    
    products.append(create_product(
        name="GARDEN SPIKE Projector Light",
        sku="GARDEN-PROJ",
        collection="lumi-outdoor",
        mounting_types=["Ground Spike"],
        applications=["Landscape", "Garden", "Residential"],
        family="GARDEN",
        images=[
            "https://lumibright.co.uk/media/catalog/category/GARDEN-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/GARDEN.jpg",
            "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800&q=80"
        ],
        specs={
            "power": "5W / 10W",
            "lumens": "500-1000",
            "cri": "80",
            "ip_rating": "IP65",
            "beam_angles": [30, 60],
            "material": "Aluminum"
        },
        variations=[
            {"power": "5W", "cct": "3000K", "color": "Black", "beam_angle": 30},
            {"power": "10W", "cct": "3000K", "color": "Anthracite", "beam_angle": 60}
        ]
    ))
    
    # ===== LINEAR / PROFILE LIGHTS =====
    
    products.append(create_product(
        name="RECESSED LINEAR Profile System",
        sku="REC-LINEAR",
        collection="lumi-pro",
        mounting_types=["Ceiling Recessed", "Wall Recessed"],
        applications=["Office", "Retail", "Hospitality"],
        family="PROFILE",
        images=[
            "https://lumibright.co.uk/media/catalog/category/wallwasherlight_2.jpg",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=80",
            "https://images.unsplash.com/photo-1600585154526-990dced4db0d?w=800&q=80"
        ],
        specs={
            "power": "18W/m / 24W/m",
            "lumens": "1800-2400 per meter",
            "cri": "90",
            "ip_rating": "IP20",
            "beam_angles": [120],
            "material": "Aluminum Profile"
        },
        variations=[
            {"power": "18W/m", "cct": "3000K", "color": "White", "beam_angle": 120},
            {"power": "24W/m", "cct": "4000K", "color": "Black", "beam_angle": 120}
        ]
    ))
    
    # ===== PANEL LIGHTS =====
    
    products.append(create_product(
        name="PANEL LED Ceiling Panel",
        sku="PANEL-CEIL",
        collection="lumi-indoor",
        mounting_types=["Ceiling Surface", "Ceiling Recessed", "Ceiling Suspended"],
        applications=["Office", "Education", "Healthcare"],
        family="PANEL",
        images=[
            "https://lumibright.co.uk/media/catalog/category/sky.jpg",
            "https://lumibright.co.uk/media/catalog/category/sky_2.jpg",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800&q=80"
        ],
        specs={
            "power": "36W / 40W / 48W",
            "lumens": "3600-4800",
            "cri": "80",
            "ip_rating": "IP20",
            "beam_angles": [120],
            "material": "Aluminum Frame + PMMA"
        },
        variations=[
            {"power": "36W", "cct": "4000K", "color": "White", "beam_angle": 120},
            {"power": "40W", "cct": "4000K", "color": "White", "beam_angle": 120},
            {"power": "48W", "cct": "5000K", "color": "White", "beam_angle": 120}
        ]
    ))
    
    # ===== INDUSTRIAL / HIGH BAY =====
    
    products.append(create_product(
        name="HIGH BAY Industrial Light",
        sku="HIGHBAY-IND",
        collection="lumi-outdoor",
        mounting_types=["Ceiling Suspended", "Bracket Mounted"],
        applications=["Industrial", "Warehouse", "Sports"],
        family="HIGHBAY",
        images=[
            "https://lumibright.co.uk/media/catalog/category/bay.jpg",
            "https://lumibright.co.uk/media/catalog/category/INDUSTRIAL-LIGHTS_1.jpg",
            "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?w=800&q=80"
        ],
        specs={
            "power": "100W / 150W / 200W",
            "lumens": "10000-20000",
            "cri": "70",
            "ip_rating": "IP65",
            "beam_angles": [90, 120],
            "material": "Die-cast Aluminum"
        },
        variations=[
            {"power": "100W", "cct": "5000K", "color": "Gray", "beam_angle": 90},
            {"power": "150W", "cct": "5000K", "color": "Black", "beam_angle": 120},
            {"power": "200W", "cct": "6000K", "color": "Gray", "beam_angle": 120}
        ]
    ))
    
    # ===== STREET & POLE LIGHTS =====
    
    products.append(create_product(
        name="STREET LED Pole Light",
        sku="STREET-POLE",
        collection="lumi-ville",
        mounting_types=["Pole Mounted"],
        applications=["Urban", "Street", "Public Spaces"],
        family="STREET",
        images=[
            "https://lumibright.co.uk/media/catalog/category/STREET-LIGHT_1.jpg",
            "https://lumibright.co.uk/media/catalog/category/POLE.jpg",
            "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?w=800&q=80"
        ],
        specs={
            "power": "60W / 100W / 150W",
            "lumens": "6000-15000",
            "cri": "70",
            "ip_rating": "IP66",
            "beam_angles": [120, 150],
            "material": "Die-cast Aluminum"
        },
        variations=[
            {"power": "60W", "cct": "4000K", "color": "Gray", "beam_angle": 120},
            {"power": "100W", "cct": "5000K", "color": "Black", "beam_angle": 150},
            {"power": "150W", "cct": "5000K", "color": "Gray", "beam_angle": 150}
        ]
    ))
    
    # ===== ACOUSTIC LIGHTS =====
    
    products.append(create_product(
        name="ACOUSTIC PANEL Suspended Light",
        sku="ACOUSTIC-PEND",
        collection="lumi-acoustic",
        mounting_types=["Ceiling Suspended"],
        applications=["Office", "Education", "Healthcare"],
        family="ACOUSTIC",
        images=[
            "https://lumibright.co.uk/media/catalog/category/acoustic.jpg",
            "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
            "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800&q=80"
        ],
        specs={
            "power": "40W / 60W",
            "lumens": "4000-6000",
            "cri": "80",
            "ip_rating": "IP20",
            "beam_angles": [120],
            "material": "Acoustic Fabric + Aluminum"
        },
        variations=[
            {"power": "40W", "cct": "4000K", "color": "White", "beam_angle": 120},
            {"power": "60W", "cct": "4000K", "color": "Gray", "beam_angle": 120}
        ]
    ))
    
    # Insert all products
    await db.products.delete_many({})
    await db.products.insert_many(products)
    print(f"✅ Seeded {len(products)} products with real images and variation support")


async def main():
    """Main seed function"""
    print("\n🌱 Starting Lumibright Real Product Seeding...")
    print("=" * 60)
    
    await seed_collections()
    await seed_products()
    
    # Update product counts
    collections = await db.product_collections.find({}).to_list(length=100)
    for collection in collections:
        count = await db.products.count_documents({"collection_slug": collection["slug"]})
        await db.product_collections.update_one(
            {"collection_id": collection["collection_id"]},
            {"$set": {"product_count": count}}
        )
    
    print("=" * 60)
    print("✅ Seeding Complete!")
    print("\nDatabase Summary:")
    print(f"  • Collections: {await db.product_collections.count_documents({})}")
    print(f"  • Products: {await db.products.count_documents({})}")
    print(f"  • Mounting Types: {await db.mounting_types.count_documents({})}")
    print(f"  • Applications: {await db.applications.count_documents({})}")
    

if __name__ == "__main__":
    asyncio.run(main())
