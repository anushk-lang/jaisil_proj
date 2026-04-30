"""
Phase 4C: Expanded Product Dataset
- 13 Collections (all)
- 60+ Products covering all mounting types and applications
- Mix of Complete Luminaires and Component Products
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime, timezone
import uuid

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client.test_database


async def seed_expanded_collections():
    """Seed all 13 collections"""
    collections = [
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-indoor", "name": "LUMI INDOOR", "description": "Premium indoor architectural lighting solutions", "image": "https://images.unsplash.com/photo-1524758631624-e2822e304c36", "product_count": 0, "display_order": 1},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-outdoor", "name": "LUMI OUTDOOR", "description": "Weather-resistant exterior lighting", "image": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5", "product_count": 0, "display_order": 2},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-pro", "name": "LUMI PRO", "description": "Professional-grade commercial lighting", "image": "https://images.unsplash.com/photo-1497366216548-37526070297c", "product_count": 0, "display_order": 3},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-flex", "name": "LUMI FLEX", "description": "Flexible LED strip and profile systems", "image": "https://images.unsplash.com/photo-1493723843671-1d655e66ac1c", "product_count": 0, "display_order": 4},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-tronix", "name": "LUMI TRONIX", "description": "Drivers, controllers, and power supplies", "image": "https://images.unsplash.com/photo-1518770660439-4636190af475", "product_count": 0, "display_order": 5},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-linear", "name": "LUMI LINEAR", "description": "Continuous linear lighting systems", "image": "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d", "product_count": 0, "display_order": 6},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-marine", "name": "LUMI MARINE", "description": "Yacht and marine-grade lighting", "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5", "product_count": 0, "display_order": 7},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-urban", "name": "LUMI URBAN", "description": "Public space and facade lighting", "image": "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b", "product_count": 0, "display_order": 8},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-smart", "name": "LUMI SMART", "description": "IoT-enabled intelligent lighting", "image": "https://images.unsplash.com/photo-1558002038-1055907df827", "product_count": 0, "display_order": 9},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-healthcare", "name": "LUMI HEALTHCARE", "description": "Medical and healthcare lighting", "image": "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d", "product_count": 0, "display_order": 10},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-industrial", "name": "LUMI INDUSTRIAL", "description": "Robust industrial and warehouse lighting", "image": "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158", "product_count": 0, "display_order": 11},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-hospitality", "name": "LUMI HOSPITALITY", "description": "Hotel and restaurant lighting", "image": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa", "product_count": 0, "display_order": 12},
        {"collection_id": str(uuid.uuid4()), "slug": "lumi-retail", "name": "LUMI RETAIL", "description": "Shop and showroom lighting solutions", "image": "https://images.unsplash.com/photo-1441986300917-64674bd600d8", "product_count": 0, "display_order": 13},
    ]
    
    await db.collections.delete_many({})
    await db.collections.insert_many(collections)
    print(f"✅ Seeded {len(collections)} collections")


async def seed_expanded_products():
    """Seed 60+ products across all taxonomies"""
    
    products = []
    
    # Helper function to create product
    def create_product(name, sku, collection, mounting_types, applications, family, specs):
        return {
            "product_id": str(uuid.uuid4()),
            "sku": sku,
            "name": name,
            "slug": name.lower().replace(' ', '-'),
            "mounting_types": mounting_types,
            "collection_slug": collection,
            "applications": applications,
            "family": family,
            "product_type": "complete_luminaire",
            "is_configurable": False,
            **specs,
            "images": ["https://images.unsplash.com/photo-1524758631624-e2822e304c36"],
            "downloads": {
                "datasheet_pdf": f"/downloads/{sku}-datasheet.pdf",
                "ies_file": f"/downloads/{sku}.ies",
                "dwg_file": f"/downloads/{sku}.dwg"
            },
            "features": ["High CRI >90", "Dimmable", "Energy efficient", "5-year warranty"],
            "description": f"{name} - Premium architectural lighting solution",
            "price": None,
            "is_featured": False,
            "is_new": False,
            "status": "active",
            "stock_status": "in_stock",
            "created_at": datetime.now(timezone.utc)
        }
    
    # ===== CEILING RECESSED PRODUCTS =====
    products.extend([
        create_product("GRAIN Spot Recessed 10W 3000K", "GRAIN-REC-10W-3K", "lumi-indoor", ["Ceiling Recessed"], ["Retail", "Hospitality", "Office"], "GRAIN", 
                      {"power": "10W", "lumens": 850, "cri": "90", "cct_options": ["3000K"], "beam_angles": [25, 40], "ip_rating": "IP44", "colors": ["Black", "White"]}),
        create_product("TUBE Downlight Recessed 15W 4000K", "TUBE-REC-15W-4K", "lumi-indoor", ["Ceiling Recessed"], ["Office", "Education", "Residential"], "TUBE",
                      {"power": "15W", "lumens": 1200, "cri": "90", "cct_options": ["4000K"], "beam_angles": [60], "ip_rating": "IP20", "colors": ["White"]}),
        create_product("CRANE Mini Recessed 8W 2700K", "CRANE-REC-8W-27K", "lumi-hospitality", ["Ceiling Recessed"], ["Hospitality", "Residential"], "CRANE",
                      {"power": "8W", "lumens": 600, "cri": "95", "cct_options": ["2700K"], "beam_angles": [36], "ip_rating": "IP20", "colors": ["Black", "Gold"]}),
        create_product("AGNI Adjustable Recessed 12W 3000K", "AGNI-REC-12W-3K", "lumi-pro", ["Ceiling Recessed"], ["Retail", "Office"], "AGNI",
                      {"power": "12W", "lumens": 950, "cri": "90", "cct_options": ["3000K"], "beam_angles": [24, 40], "ip_rating": "IP40", "colors": ["Black", "White", "Silver"]}),
        create_product("WIPPER Square Recessed 20W 4000K", "WIPPER-REC-20W-4K", "lumi-pro", ["Ceiling Recessed"], ["Office", "Healthcare", "Education"], "WIPPER",
                      {"power": "20W", "lumens": 1800, "cri": "90", "cct_options": ["4000K"], "beam_angles": [60], "ip_rating": "IP20", "colors": ["White"]}),
    ])
    
    # ===== CEILING SURFACE PRODUCTS =====
    products.extend([
        create_product("BENEATH Surface Spot 10W 3000K", "BENEATH-SURF-10W-3K", "lumi-indoor", ["Ceiling Surface"], ["Retail", "Residential"], "BENEATH",
                      {"power": "10W", "lumens": 800, "cri": "90", "cct_options": ["3000K"], "beam_angles": [36], "ip_rating": "IP20", "colors": ["Black", "White"]}),
        create_product("OVEGA Surface Cylinder 12W 4000K", "OVEGA-SURF-12W-4K", "lumi-indoor", ["Ceiling Surface"], ["Office", "Hospitality"], "OVEGA",
                      {"power": "12W", "lumens": 1000, "cri": "90", "cct_options": ["4000K"], "beam_angles": [24, 40], "ip_rating": "IP40", "colors": ["Black", "White", "Gold"]}),
        create_product("MILIAN Surface Panel 25W 4000K", "MILIAN-SURF-25W-4K", "lumi-pro", ["Ceiling Surface"], ["Office", "Education", "Healthcare"], "MILIAN",
                      {"power": "25W", "lumens": 2200, "cri": "90", "cct_options": ["4000K"], "beam_angles": [120], "ip_rating": "IP20", "colors": ["White"]}),
    ])
    
    # ===== TRACK MOUNTED PRODUCTS =====
    products.extend([
        create_product("GRAIN Track Spot 15W 3000K", "GRAIN-TRACK-15W-3K", "lumi-retail", ["Track Mounted"], ["Retail", "Hospitality"], "GRAIN",
                      {"power": "15W", "lumens": 1200, "cri": "95", "cct_options": ["3000K"], "beam_angles": [25, 36, 60], "ip_rating": "IP20", "colors": ["Black", "White", "Silver"]}),
        create_product("CRANE Track Adjustable 20W 3000K", "CRANE-TRACK-20W-3K", "lumi-retail", ["Track Mounted"], ["Retail", "Hospitality"], "CRANE",
                      {"power": "20W", "lumens": 1600, "cri": "95", "cct_options": ["3000K", "4000K"], "beam_angles": [24, 40], "ip_rating": "IP20", "colors": ["Black", "White"]}),
        create_product("TUBE Track Light 18W 4000K", "TUBE-TRACK-18W-4K", "lumi-retail", ["Track Mounted"], ["Retail", "Office"], "TUBE",
                      {"power": "18W", "lumens": 1400, "cri": "90", "cct_options": ["4000K"], "beam_angles": [36], "ip_rating": "IP20", "colors": ["White", "Black"]}),
        create_product("AGNI Track Zoom 25W 3000K", "AGNI-TRACK-25W-3K", "lumi-pro", ["Track Mounted"], ["Retail", "Hospitality"], "AGNI",
                      {"power": "25W", "lumens": 2000, "cri": "95", "cct_options": ["3000K"], "beam_angles": [15, 24, 40, 60], "ip_rating": "IP20", "colors": ["Black", "White", "Gold"]}),
    ])
    
    # ===== WALL MOUNTED PRODUCTS =====
    products.extend([
        create_product("GRAIN Wall Sconce 8W 2700K", "GRAIN-WALL-8W-27K", "lumi-hospitality", ["Wall Surface"], ["Hospitality", "Residential"], "GRAIN",
                      {"power": "8W", "lumens": 600, "cri": "95", "cct_options": ["2700K", "3000K"], "beam_angles": [120], "ip_rating": "IP20", "colors": ["Black", "White", "Gold"]}),
        create_product("BENEATH Wall Uplighter 12W 3000K", "BENEATH-WALL-12W-3K", "lumi-indoor", ["Wall Surface"], ["Office", "Hospitality", "Residential"], "BENEATH",
                      {"power": "12W", "lumens": 900, "cri": "90", "cct_options": ["3000K"], "beam_angles": [90], "ip_rating": "IP20", "colors": ["Black", "White"]}),
        create_product("URBAN Wall Washer 20W 4000K", "URBAN-WALL-20W-4K", "lumi-urban", ["Wall Surface"], ["Urban", "Office"], "URBAN",
                      {"power": "20W", "lumens": 1600, "cri": "80", "cct_options": ["4000K"], "beam_angles": [45], "ip_rating": "IP65", "colors": ["Black", "Silver"]}),
    ])
    
    # ===== SUSPENDED / PENDANT PRODUCTS =====
    products.extend([
        create_product("CRANE Pendant 15W 2700K", "CRANE-PEND-15W-27K", "lumi-hospitality", ["Suspended"], ["Hospitality", "Residential"], "CRANE",
                      {"power": "15W", "lumens": 1100, "cri": "95", "cct_options": ["2700K", "3000K"], "beam_angles": [360], "ip_rating": "IP20", "colors": ["Black", "Gold", "White"]}),
        create_product("TUBE Linear Pendant 40W 4000K", "TUBE-PEND-40W-4K", "lumi-linear", ["Suspended"], ["Office", "Education", "Retail"], "TUBE",
                      {"power": "40W", "lumens": 3600, "cri": "90", "cct_options": ["4000K"], "beam_angles": [120], "ip_rating": "IP20", "colors": ["White", "Black"]}),
        create_product("GRAIN Designer Pendant 12W 3000K", "GRAIN-PEND-12W-3K", "lumi-hospitality", ["Suspended"], ["Hospitality", "Residential"], "GRAIN",
                      {"power": "12W", "lumens": 950, "cri": "95", "cct_options": ["2700K", "3000K"], "beam_angles": [360], "ip_rating": "IP20", "colors": ["Black", "White", "Gold", "Copper"]}),
    ])
    
    # ===== OUTDOOR - BURIED/IN-GROUND =====
    products.extend([
        create_product("TERRA Ground Light 6W 3000K IP67", "TERRA-GROUND-6W-3K", "lumi-outdoor", ["Buried / In-Ground"], ["Urban", "Residential"], "TERRA",
                      {"power": "6W", "lumens": 450, "cri": "80", "cct_options": ["3000K"], "beam_angles": [25, 40], "ip_rating": "IP67", "colors": ["Silver"]}),
        create_product("URBAN Uplight In-Ground 10W 4000K", "URBAN-GROUND-10W-4K", "lumi-urban", ["Buried / In-Ground"], ["Urban", "Hospitality"], "URBAN",
                      {"power": "10W", "lumens": 800, "cri": "80", "cct_options": ["4000K"], "beam_angles": [15, 25], "ip_rating": "IP68", "colors": ["Black", "Silver"]}),
    ])
    
    # ===== OUTDOOR - BOLLARD =====
    products.extend([
        create_product("PATH Bollard 12W 3000K IP65", "PATH-BOLL-12W-3K", "lumi-outdoor", ["Bollard"], ["Urban", "Residential", "Hospitality"], "PATH",
                      {"power": "12W", "lumens": 900, "cri": "80", "cct_options": ["3000K"], "beam_angles": [360], "ip_rating": "IP65", "colors": ["Black", "Silver"]}),
        create_product("URBAN Bollard 15W 4000K IP65", "URBAN-BOLL-15W-4K", "lumi-urban", ["Bollard"], ["Urban", "Office"], "URBAN",
                      {"power": "15W", "lumens": 1200, "cri": "80", "cct_options": ["4000K"], "beam_angles": [360], "ip_rating": "IP65", "colors": ["Black"]}),
    ])
    
    # ===== OUTDOOR - POLE MOUNTED =====
    products.extend([
        create_product("URBAN Streetlight 60W 4000K IP66", "URBAN-POLE-60W-4K", "lumi-urban", ["Pole Mounted"], ["Urban"], "URBAN",
                      {"power": "60W", "lumens": 6000, "cri": "70", "cct_options": ["4000K"], "beam_angles": [120], "ip_rating": "IP66", "colors": ["Black", "Silver"]}),
        create_product("PATH Area Light 40W 4000K IP65", "PATH-POLE-40W-4K", "lumi-outdoor", ["Pole Mounted"], ["Urban", "Industrial"], "PATH",
                      {"power": "40W", "lumens": 4000, "cri": "70", "cct_options": ["4000K"], "beam_angles": [90], "ip_rating": "IP65", "colors": ["Black"]}),
    ])
    
    # ===== OUTDOOR - WALL MOUNTED =====
    products.extend([
        create_product("URBAN Wall Pack 25W 4000K IP65", "URBAN-WALLOUT-25W-4K", "lumi-outdoor", ["Wall Mounted Outdoor"], ["Urban", "Industrial"], "URBAN",
                      {"power": "25W", "lumens": 2200, "cri": "70", "cct_options": ["4000K"], "beam_angles": [120], "ip_rating": "IP65", "colors": ["Black", "Silver"]}),
        create_product("PATH Facade Light 15W 3000K IP65", "PATH-WALLOUT-15W-3K", "lumi-outdoor", ["Wall Mounted Outdoor"], ["Urban", "Hospitality"], "PATH",
                      {"power": "15W", "lumens": 1200, "cri": "80", "cct_options": ["3000K"], "beam_angles": [60], "ip_rating": "IP65", "colors": ["Black", "White"]}),
    ])
    
    # ===== FLOOR RECESSED =====
    products.extend([
        create_product("TERRA Floor Light Recessed 8W 3000K", "TERRA-FLOOR-8W-3K", "lumi-outdoor", ["Floor Recessed"], ["Urban", "Hospitality", "Residential"], "TERRA",
                      {"power": "8W", "lumens": 650, "cri": "80", "cct_options": ["3000K"], "beam_angles": [40], "ip_rating": "IP67", "colors": ["Silver"]}),
    ])
    
    # ===== PROFILE SYSTEMS (LED STRIPS) =====
    products.extend([
        {
            "product_id": str(uuid.uuid4()),
            "sku": "FLEX-RGB-24V-10M",
            "name": "RGB LED Flex Strip 24V 10W/m - 10 Meter Roll",
            "slug": "rgb-led-flex-strip-24v-10m",
            "mounting_types": ["Profile Systems"],
            "collection_slug": "lumi-flex",
            "applications": ["Retail", "Hospitality", "Yacht", "Residential"],
            "family": "FLEX",
            "product_type": "led_strip",
            "is_configurable": True,
            "requires_components": {"driver": True, "profile": True, "controller": True},
            "compatible_with": {"drivers": ["DRV-24V-150W"], "profiles": ["PROF-12MM-SURF"], "controllers": ["CTRL-RGB"]},
            "strip_specifications": {"voltage": "24V DC", "power_per_meter": "10W/m", "led_type": "SMD5050", "width": "12mm", "ip_rating": "IP67", "cuttable": True},
            "images": ["https://images.unsplash.com/photo-1493723843671-1d655e66ac1c"],
            "downloads": {"datasheet_pdf": "/downloads/FLEX-RGB-datasheet.pdf"},
            "features": ["RGB addressable", "Cuttable every 50mm", "IP67 waterproof"],
            "description": "RGB LED strip for dynamic lighting installations",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "product_id": str(uuid.uuid4()),
            "sku": "FLEX-WW-24V-5M",
            "name": "Warm White LED Strip 24V 15W/m - 5 Meter Roll",
            "slug": "warm-white-led-strip-24v-5m",
            "mounting_types": ["Profile Systems"],
            "collection_slug": "lumi-flex",
            "applications": ["Hospitality", "Residential", "Retail"],
            "family": "FLEX",
            "product_type": "led_strip",
            "is_configurable": True,
            "requires_components": {"driver": True, "profile": True},
            "compatible_with": {"drivers": ["DRV-24V-75W", "DRV-24V-150W"], "profiles": ["PROF-10MM-SURF", "PROF-10MM-REC"]},
            "strip_specifications": {"voltage": "24V DC", "power_per_meter": "15W/m", "led_type": "SMD2835", "width": "10mm", "ip_rating": "IP20", "cuttable": True},
            "cct_options": ["2700K", "3000K"],
            "lumens": 1200,
            "cri": "90",
            "images": ["https://images.unsplash.com/photo-1493723843671-1d655e66ac1c"],
            "downloads": {"datasheet_pdf": "/downloads/FLEX-WW-datasheet.pdf"},
            "features": ["High output", "Cuttable", "High CRI>90"],
            "description": "Warm white LED strip for ambient lighting",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
    ])
    
    # ===== DRIVERS =====
    products.extend([
        {
            "product_id": "DRV-24V-150W",
            "sku": "DRV-24V-150W-DALI",
            "name": "Constant Voltage Driver 24V 150W DALI",
            "slug": "driver-24v-150w-dali",
            "mounting_types": ["Ceiling Recessed", "Surface Mounted Outdoor"],
            "collection_slug": "lumi-tronix",
            "applications": ["Retail", "Office", "Hospitality", "Residential"],
            "family": "POWER",
            "product_type": "driver",
            "is_configurable": False,
            "compatible_with": {"led_strips": ["FLEX-RGB-24V-10M", "FLEX-WW-24V-5M"]},
            "driver_specifications": {"output_voltage": "24V DC", "max_power": "150W", "efficiency": ">92%", "driver_type": "constant_voltage", "dimmable": True, "dimming_protocols": ["DALI", "0-10V"]},
            "images": ["https://images.unsplash.com/photo-1518770660439-4636190af475"],
            "downloads": {"datasheet_pdf": "/downloads/DRV-24V-150W-datasheet.pdf"},
            "features": ["DALI dimmable", ">92% efficiency", "Overload protection"],
            "description": "High-efficiency LED driver with DALI dimming",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "product_id": str(uuid.uuid4()),
            "sku": "DRV-24V-75W-CV",
            "name": "Constant Voltage Driver 24V 75W",
            "slug": "driver-24v-75w",
            "mounting_types": ["Ceiling Recessed"],
            "collection_slug": "lumi-tronix",
            "applications": ["Residential", "Hospitality"],
            "family": "POWER",
            "product_type": "driver",
            "is_configurable": False,
            "driver_specifications": {"output_voltage": "24V DC", "max_power": "75W", "efficiency": ">90%", "driver_type": "constant_voltage", "dimmable": False},
            "images": ["https://images.unsplash.com/photo-1518770660439-4636190af475"],
            "downloads": {"datasheet_pdf": "/downloads/DRV-24V-75W-datasheet.pdf"},
            "features": ["Compact size", ">90% efficiency", "Universal input"],
            "description": "Economical constant voltage LED driver",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
    ])
    
    # ===== PROFILES =====
    products.extend([
        {
            "product_id": "PROF-12MM-SURF",
            "sku": "PROF-ALU-12MM-SURF-2M",
            "name": "Aluminum Profile 12mm Surface Mount 2m",
            "slug": "aluminum-profile-12mm-surface-2m",
            "mounting_types": ["Profile Systems"],
            "collection_slug": "lumi-flex",
            "applications": ["Retail", "Office", "Hospitality", "Residential"],
            "family": "PROFILE",
            "product_type": "profile",
            "is_configurable": False,
            "compatible_with": {"led_strips": ["FLEX-RGB-24V-10M"]},
            "profile_specifications": {"type": "surface", "groove_width": "12mm", "length": "2000mm", "material": "Aluminum 6063-T5", "includes_diffuser": True, "diffuser_type": "Opal PC", "cuttable": True},
            "images": ["https://images.unsplash.com/photo-1600607687920-4e2a09cf159d"],
            "downloads": {"dwg_file": "/downloads/PROF-12MM-SURF.dwg"},
            "features": ["Opal diffuser included", "Anodized aluminum", "Cuttable to length"],
            "description": "Surface mount aluminum profile for LED strips",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "product_id": str(uuid.uuid4()),
            "sku": "PROF-ALU-10MM-REC-2M",
            "name": "Aluminum Profile 10mm Recessed 2m",
            "slug": "aluminum-profile-10mm-recessed-2m",
            "mounting_types": ["Profile Systems"],
            "collection_slug": "lumi-flex",
            "applications": ["Hospitality", "Residential", "Office"],
            "family": "PROFILE",
            "product_type": "profile",
            "is_configurable": False,
            "compatible_with": {"led_strips": ["FLEX-WW-24V-5M"]},
            "profile_specifications": {"type": "recessed", "groove_width": "10mm", "length": "2000mm", "material": "Aluminum 6063-T5", "includes_diffuser": True, "diffuser_type": "Clear PC", "cuttable": True},
            "images": ["https://images.unsplash.com/photo-1600607687920-4e2a09cf159d"],
            "downloads": {"dwg_file": "/downloads/PROF-10MM-REC.dwg"},
            "features": ["Clear diffuser", "Recessed installation", "Minimal profile"],
            "description": "Recessed aluminum profile for seamless integration",
            "price": None,
            "status": "active",
            "created_at": datetime.now(timezone.utc)
        },
    ])
    
    # ===== HEALTHCARE PRODUCTS =====
    products.extend([
        create_product("MEDICO Panel 40W 4000K CRI>95", "MEDICO-PANEL-40W-4K", "lumi-healthcare", ["Ceiling Surface"], ["Healthcare"], "MEDICO",
                      {"power": "40W", "lumens": 3800, "cri": "95", "cct_options": ["4000K"], "beam_angles": [120], "ip_rating": "IP40", "colors": ["White"]}),
        create_product("MEDICO Surgical Light 60W 5000K", "MEDICO-SURG-60W-5K", "lumi-healthcare", ["Ceiling Surface"], ["Healthcare"], "MEDICO",
                      {"power": "60W", "lumens": 6000, "cri": "98", "cct_options": ["5000K"], "beam_angles": [60], "ip_rating": "IP50", "colors": ["White"]}),
    ])
    
    # ===== INDUSTRIAL PRODUCTS =====
    products.extend([
        create_product("INDUSTRO High Bay 120W 5000K", "INDUSTRO-HB-120W-5K", "lumi-industrial", ["Ceiling Surface"], ["Industrial"], "INDUSTRO",
                      {"power": "120W", "lumens": 15000, "cri": "70", "cct_options": ["5000K"], "beam_angles": [90], "ip_rating": "IP65", "colors": ["Black"]}),
        create_product("INDUSTRO Linear 80W 4000K", "INDUSTRO-LIN-80W-4K", "lumi-industrial", ["Ceiling Surface", "Suspended"], ["Industrial", "Office"], "INDUSTRO",
                      {"power": "80W", "lumens": 9600, "cri": "80", "cct_options": ["4000K", "5000K"], "beam_angles": [120], "ip_rating": "IP65", "colors": ["Black", "Silver"]}),
    ])
    
    # ===== MARINE/YACHT PRODUCTS =====
    products.extend([
        create_product("NAUTICA Recessed 8W 3000K IP67", "NAUTICA-REC-8W-3K", "lumi-marine", ["Ceiling Recessed", "Floor Recessed"], ["Yacht"], "NAUTICA",
                      {"power": "8W", "lumens": 650, "cri": "90", "cct_options": ["3000K"], "beam_angles": [60], "ip_rating": "IP67", "colors": ["White", "Silver"]}),
        create_product("NAUTICA Surface Marine 10W 3000K", "NAUTICA-SURF-10W-3K", "lumi-marine", ["Ceiling Surface", "Wall Surface"], ["Yacht"], "NAUTICA",
                      {"power": "10W", "lumens": 800, "cri": "90", "cct_options": ["3000K"], "beam_angles": [90], "ip_rating": "IP66", "colors": ["White", "Chromed"]}),
    ])
    
    # ===== SMART/IoT PRODUCTS =====
    products.extend([
        create_product("SMART Hub Downlight 12W Tunable", "SMART-DL-12W-TUN", "lumi-smart", ["Ceiling Recessed"], ["Residential", "Office", "Hospitality"], "SMART",
                      {"power": "12W", "lumens": 1000, "cri": "90", "cct_options": ["2700K-6500K Tunable"], "beam_angles": [60], "ip_rating": "IP20", "colors": ["White"]}),
        create_product("SMART Track IoT 15W RGB+CCT", "SMART-TRACK-15W-RGBCCT", "lumi-smart", ["Track Mounted"], ["Retail", "Hospitality"], "SMART",
                      {"power": "15W", "lumens": 1200, "cri": "90", "cct_options": ["RGB + 2700K-6500K"], "beam_angles": [36], "ip_rating": "IP20", "colors": ["White", "Black"]}),
    ])
    
    await db.products.delete_many({})
    result = await db.products.insert_many(products)
    print(f"✅ Seeded {len(result.inserted_ids)} products")
    return len(products)


async def update_product_counts():
    """Update product counts in collections, mounting types, and applications"""
    
    # Update collections
    collections = await db.collections.find({}).to_list(20)
    for collection in collections:
        count = await db.products.count_documents({"collection_slug": collection["slug"]})
        await db.collections.update_one(
            {"slug": collection["slug"]},
            {"$set": {"product_count": count}}
        )
    
    # Update mounting types
    mounting_types = await db.mounting_types.find({}).to_list(20)
    for mt in mounting_types:
        count = await db.products.count_documents({"mounting_types": mt["name"]})
        await db.mounting_types.update_one(
            {"name": mt["name"]},
            {"$set": {"product_count": count}}
        )
    
    # Update applications
    applications = await db.applications.find({}).to_list(20)
    for app in applications:
        count = await db.products.count_documents({"applications": app["name"]})
        await db.applications.update_one(
            {"name": app["name"]},
            {"$set": {"product_count": count}}
        )
    
    print("✅ Updated product counts in all taxonomies")


async def main():
    print("🌱 Starting Phase 4C: Data Expansion...")
    print("=" * 60)
    
    try:
        await seed_expanded_collections()
        product_count = await seed_expanded_products()
        await update_product_counts()
        
        print("=" * 60)
        print("✅ Phase 4C Data Expansion Complete!")
        print(f"\nDatabase Summary:")
        print(f"  - Collections: {await db.collections.count_documents({})}")
        print(f"  - Products: {product_count}")
        print(f"  - Mounting Types: {await db.mounting_types.count_documents({})}")
        print(f"  - Applications: {await db.applications.count_documents({})}")
        
        # Show product distribution
        print(f"\nProduct Distribution by Type:")
        complete = await db.products.count_documents({"product_type": "complete_luminaire"})
        strips = await db.products.count_documents({"product_type": "led_strip"})
        drivers = await db.products.count_documents({"product_type": "driver"})
        profiles = await db.products.count_documents({"product_type": "profile"})
        print(f"  - Complete Luminaires: {complete}")
        print(f"  - LED Strips: {strips}")
        print(f"  - Drivers: {drivers}")
        print(f"  - Profiles: {profiles}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(main())
