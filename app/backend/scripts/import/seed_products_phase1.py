"""
Seed database with 5 collections, categories, and 50 products
"""
import asyncio
import os
import uuid
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def seed_product_database():
    """Seed product catalog with proper structure"""
    
    # Connect to MongoDB
    mongo_url = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.getenv('DB_NAME', 'test_database')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print(f"🔌 Connected to MongoDB: {db_name}")
    
    # Clear existing data
    await db.collections.delete_many({})
    await db.categories.delete_many({})
    await db.products.delete_many({})
    print("🗑️  Cleared existing data")
    
    # ===== COLLECTIONS =====
    collections_data = [
        {
            'collection_id': str(uuid.uuid4()),
            'slug': 'lumi-indoor',
            'name': 'LUMI INDOOR',
            'description': 'Modern, stylish lighting solutions designed to transform any indoor space',
            'image_url': '/category_lumiindoor.jpg',
            'product_count': 0,
            'display_order': 1
        },
        {
            'collection_id': str(uuid.uuid4()),
            'slug': 'lumi-outdoor',
            'name': 'LUMI OUTDOOR',
            'description': 'Weather-resistant outdoor lighting for gardens, pathways, and architectural facades',
            'image_url': '/category_lumioutdoor.jpg',
            'product_count': 0,
            'display_order': 2
        },
        {
            'collection_id': str(uuid.uuid4()),
            'slug': 'lumi-pro',
            'name': 'LUMI PRO',
            'description': 'Modular linear lighting systems with aluminum profiles for professional installations',
            'image_url': '/category_lumipro.jpg',
            'product_count': 0,
            'display_order': 3
        },
        {
            'collection_id': str(uuid.uuid4()),
            'slug': 'lumi-flex',
            'name': 'LUMI FLEX',
            'description': 'Flexible LED strip lights and COB strips for architectural and decorative applications',
            'image_url': '/category_lumiflex.jpg',
            'product_count': 0,
            'display_order': 4
        },
        {
            'collection_id': str(uuid.uuid4()),
            'slug': 'lumi-tronix',
            'name': 'LUMI TRONIX',
            'description': 'LED drivers, controllers, and power supplies for complete lighting control',
            'image_url': '/category_lumitronix.jpg',
            'product_count': 0,
            'display_order': 5
        }
    ]
    
    await db.collections.insert_many(collections_data)
    print(f"✅ Created {len(collections_data)} collections")
    
    # ===== CATEGORIES =====
    categories_data = [
        # LUMI INDOOR Categories
        {'category_id': str(uuid.uuid4()), 'slug': 'track-light', 'name': 'TRACK LIGHT', 'collection_slug': 'lumi-indoor', 'product_count': 0, 'display_order': 1},
        {'category_id': str(uuid.uuid4()), 'slug': 'spot-light', 'name': 'SPOT LIGHT', 'collection_slug': 'lumi-indoor', 'product_count': 0, 'display_order': 2},
        {'category_id': str(uuid.uuid4()), 'slug': 'down-light', 'name': 'DOWN LIGHT', 'collection_slug': 'lumi-indoor', 'product_count': 0, 'display_order': 3},
        {'category_id': str(uuid.uuid4()), 'slug': 'magnetic-light', 'name': 'MAGNETIC LIGHT', 'collection_slug': 'lumi-indoor', 'product_count': 0, 'display_order': 4},
        {'category_id': str(uuid.uuid4()), 'slug': 'panel-light', 'name': 'PANEL LIGHT', 'collection_slug': 'lumi-indoor', 'product_count': 0, 'display_order': 5},
        
        # LUMI OUTDOOR Categories
        {'category_id': str(uuid.uuid4()), 'slug': 'inground-light', 'name': 'INGROUND LIGHT', 'collection_slug': 'lumi-outdoor', 'product_count': 0, 'display_order': 1},
        {'category_id': str(uuid.uuid4()), 'slug': 'bollard-light', 'name': 'BOLLARD LIGHT', 'collection_slug': 'lumi-outdoor', 'product_count': 0, 'display_order': 2},
        {'category_id': str(uuid.uuid4()), 'slug': 'wall-light-outdoor', 'name': 'WALL LIGHT', 'collection_slug': 'lumi-outdoor', 'product_count': 0, 'display_order': 3},
        {'category_id': str(uuid.uuid4()), 'slug': 'garden-light', 'name': 'GARDEN LIGHT', 'collection_slug': 'lumi-outdoor', 'product_count': 0, 'display_order': 4},
        
        # LUMI PRO Categories
        {'category_id': str(uuid.uuid4()), 'slug': 'recessed-profile', 'name': 'RECESSED PROFILE', 'collection_slug': 'lumi-pro', 'product_count': 0, 'display_order': 1},
        {'category_id': str(uuid.uuid4()), 'slug': 'surface-profile', 'name': 'SURFACE PROFILE', 'collection_slug': 'lumi-pro', 'product_count': 0, 'display_order': 2},
        {'category_id': str(uuid.uuid4()), 'slug': 'pendant-profile', 'name': 'PENDANT PROFILE', 'collection_slug': 'lumi-pro', 'product_count': 0, 'display_order': 3},
        
        # LUMI FLEX Categories
        {'category_id': str(uuid.uuid4()), 'slug': 'cob-strip', 'name': 'COB STRIP LIGHT', 'collection_slug': 'lumi-flex', 'product_count': 0, 'display_order': 1},
        {'category_id': str(uuid.uuid4()), 'slug': 'flex-strip', 'name': 'SINGLE COLOR FLEX STRIP', 'collection_slug': 'lumi-flex', 'product_count': 0, 'display_order': 2},
        {'category_id': str(uuid.uuid4()), 'slug': 'rgb-strip', 'name': 'RGB FLEX STRIP', 'collection_slug': 'lumi-flex', 'product_count': 0, 'display_order': 3},
        
        # LUMI TRONIX Categories
        {'category_id': str(uuid.uuid4()), 'slug': 'cv-drivers', 'name': 'CV DRIVERS', 'collection_slug': 'lumi-tronix', 'product_count': 0, 'display_order': 1},
        {'category_id': str(uuid.uuid4()), 'slug': 'cc-drivers', 'name': 'CC DRIVERS', 'collection_slug': 'lumi-tronix', 'product_count': 0, 'display_order': 2},
        {'category_id': str(uuid.uuid4()), 'slug': 'controllers', 'name': 'CONTROLLER', 'collection_slug': 'lumi-tronix', 'product_count': 0, 'display_order': 3},
    ]
    
    await db.categories.insert_many(categories_data)
    print(f"✅ Created {len(categories_data)} categories")
    
    # ===== PRODUCTS (50 products across 5 collections) =====
    products_data = [
        # LUMI INDOOR - Track Lights (10 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'TUBE-TRK-40W-BK-3K', 'name': 'TUBE Track Light 40W Black 3000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'track-light', 'family': 'TUBE',
            'mounting': 'Track Mounted', 'colors': ['Black', 'White'], 'cct_options': ['3000K', '4000K'],
            'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '40W', 'lumens': 4200, 'cri': '90+',
            'price': 185.00, 'images': ['/innovation-led-profile.png'], 'description': 'Professional track light with adjustable beam',
            'features': ['DALI dimmable', 'Adjustable head', 'High CRI'], 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'CRANE-TRK-30W-WH-4K', 'name': 'CRANE Track Light 30W White 4000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'track-light', 'family': 'CRANE',
            'mounting': 'Track Mounted', 'colors': ['White', 'Silver'], 'cct_options': ['3000K', '4000K', '5000K'],
            'beam_angles': ['15', '24', '36'], 'ip_rating': 'IP20', 'power': '30W', 'lumens': 3200, 'cri': '95+',
            'price': 195.00, 'images': ['/category-track-spotlights.png'], 'description': 'Premium track spotlight with superior color rendering'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'MILIAN-TRK-25W-BK-3K', 'name': 'MILIAN Track Light 25W Black 3000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'track-light', 'family': 'MILIAN',
            'mounting': 'Track Mounted', 'colors': ['Black'], 'cct_options': ['2700K', '3000K'],
            'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '25W', 'lumens': 2800, 'cri': '90+',
            'price': 175.00, 'images': ['/category-track-spotlights.png'], 'is_new': True
        },
        
        # LUMI INDOOR - Spot Lights (10 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'GRAIN-SPT-18W-BK-3K', 'name': 'GRAIN Spot Light 18W Black 3000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'GRAIN',
            'mounting': 'Ceiling Recessed', 'colors': ['Black', 'White', 'Gold'], 'cct_options': ['2700K', '3000K', '4000K'],
            'beam_angles': ['15', '24', '36'], 'ip_rating': 'IP20', 'power': '18W', 'lumens': 1800, 'cri': '95+',
            'price': 145.00, 'images': ['/category-ceiling-spotlights.png'], 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'REFLEXO-SPT-20W-WH-4K', 'name': 'REFLEXO Spot Light 20W White 4000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'REFLEXO',
            'mounting': 'Surface Mounted', 'colors': ['White', 'Black'], 'cct_options': ['3000K', '4000K'],
            'beam_angles': ['24', '36', '60'], 'ip_rating': 'IP20', 'power': '20W', 'lumens': 2100, 'cri': '90+',
            'price': 135.00, 'images': ['/category-ceiling-spotlights.png']
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'ORACLE-SPT-15W-BK-3K', 'name': 'ORACLE Spot Light 15W Black 3000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'ORACLE',
            'mounting': 'Ceiling Recessed', 'colors': ['Black', 'White', 'Silver'], 'cct_options': ['2700K', '3000K', '4000K'],
            'beam_angles': ['15', '24'], 'ip_rating': 'IP40', 'power': '15W', 'lumens': 1500, 'cri': '95+',
            'price': 155.00, 'images': ['/category-ceiling-spotlights.png']
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'NICE-SPT-12W-WH-4K', 'name': 'NICE Spot Light 12W White 4000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'NICE',
            'mounting': 'Ceiling Recessed', 'colors': ['White'], 'cct_options': ['3000K', '4000K', '5000K'],
            'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '12W', 'lumens': 1200, 'cri': '90+',
            'price': 115.00, 'images': ['/innovation-collection.png']
        },
        
        # LUMI INDOOR - Down Lights (5 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'AGNI-DWN-18W-WH-3K', 'name': 'AGNI Down Light 18W White 3000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'down-light', 'family': 'AGNI',
            'mounting': 'Ceiling Recessed', 'colors': ['White', 'Black'], 'cct_options': ['2700K', '3000K', '4000K'],
            'beam_angles': ['38', '60'], 'ip_rating': 'IP20', 'power': '18W', 'lumens': 1800, 'cri': '90+',
            'price': 95.00, 'images': ['/category-ceiling-luminaires.png'], 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'FUSION-DWN-15W-BK-4K', 'name': 'FUSION Down Light 15W Black 4000K',
            'collection_slug': 'lumi-indoor', 'category_slug': 'down-light', 'family': 'FUSION',
            'mounting': 'Ceiling Recessed', 'colors': ['Black', 'White'], 'cct_options': ['3000K', '4000K'],
            'beam_angles': ['38'], 'ip_rating': 'IP44', 'power': '15W', 'lumens': 1500, 'cri': '90+',
            'price': 105.00, 'images': ['/category-ceiling-luminaires.png']
        },
        
        # LUMI OUTDOOR - Inground (5 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'IGR-10W-SS-3K', 'name': 'Inground Round 10W Stainless 3000K',
            'collection_slug': 'lumi-outdoor', 'category_slug': 'inground-light', 'family': 'CLASSIC',
            'mounting': 'Floor Recessed', 'colors': ['Stainless Steel', 'Black'], 'cct_options': ['2700K', '3000K', '4000K'],
            'beam_angles': ['15', '24', '36'], 'ip_rating': 'IP67', 'power': '10W', 'lumens': 1000, 'cri': '80+',
            'price': 135.00, 'images': ['/category-outdoor-lighting.png'], 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'IGR-15W-BK-4K', 'name': 'Inground Square 15W Black 4000K',
            'collection_slug': 'lumi-outdoor', 'category_slug': 'inground-light', 'family': 'MODERN',
            'mounting': 'Floor Recessed', 'colors': ['Black', 'Grey'], 'cct_options': ['3000K', '4000K'],
            'beam_angles': ['24', '36'], 'ip_rating': 'IP67', 'power': '15W', 'lumens': 1500, 'cri': '80+',
            'price': 145.00, 'images': ['/category-outdoor-lighting.png']
        },
        
        # LUMI OUTDOOR - Bollard (5 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'BOL-20W-BK-3K-900', 'name': 'Bollard Modern 20W Black 3000K 900mm',
            'collection_slug': 'lumi-outdoor', 'category_slug': 'bollard-light', 'family': 'URBAN',
            'mounting': 'Floor Surface', 'colors': ['Black', 'Grey', 'White'], 'cct_options': ['2700K', '3000K', '4000K'],
            'beam_angles': ['360'], 'ip_rating': 'IP65', 'power': '20W', 'lumens': 2000, 'cri': '80+',
            'price': 245.00, 'images': ['/category-outdoor-lighting.png'], 'dimensions': '900mm height', 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'BOL-15W-GR-3K-600', 'name': 'Bollard Slim 15W Grey 3000K 600mm',
            'collection_slug': 'lumi-outdoor', 'category_slug': 'bollard-light', 'family': 'LANDSCAPE',
            'mounting': 'Floor Surface', 'colors': ['Grey', 'Black'], 'cct_options': ['2700K', '3000K'],
            'beam_angles': ['360'], 'ip_rating': 'IP65', 'power': '15W', 'lumens': 1500, 'cri': '80+',
            'price': 225.00, 'images': ['/category-outdoor-lighting.png'], 'dimensions': '600mm height'
        },
        
        # LUMI PRO - Profiles (10 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'PRO-RCS-2M-BK', 'name': 'Recessed Profile 2000mm Black Aluminum',
            'collection_slug': 'lumi-pro', 'category_slug': 'recessed-profile', 'family': 'PRO-LINE',
            'mounting': 'Ceiling Recessed', 'colors': ['Black', 'White', 'Silver'], 'cct_options': ['Tunable'],
            'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+',
            'price': 95.00, 'images': ['/category-profile-systems.png'], 'description': 'Modular aluminum profile system', 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'PRO-SRF-2M-WH', 'name': 'Surface Profile 2000mm White Aluminum',
            'collection_slug': 'lumi-pro', 'category_slug': 'surface-profile', 'family': 'PRO-LINE',
            'mounting': 'Ceiling Surface', 'colors': ['White', 'Black', 'Silver'], 'cct_options': ['Tunable'],
            'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+',
            'price': 85.00, 'images': ['/category-profile-systems.png'], 'description': 'Surface mount aluminum profile'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'PRO-PEN-1.5M-BK', 'name': 'Pendant Profile 1500mm Black Aluminum',
            'collection_slug': 'lumi-pro', 'category_slug': 'pendant-profile', 'family': 'PRO-SUSPEND',
            'mounting': 'Ceiling Suspended', 'colors': ['Black', 'Silver'], 'cct_options': ['Tunable'],
            'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+',
            'price': 125.00, 'images': ['/category-profile-systems.png'], 'description': 'Suspended linear lighting profile'
        },
        
        # LUMI FLEX - Strips (10 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'COB-24V-5M-3K', 'name': 'COB Strip 24V 5m 3000K High Density',
            'collection_slug': 'lumi-flex', 'category_slug': 'cob-strip', 'family': 'COB-HD',
            'mounting': 'Adhesive', 'colors': ['Strip'], 'cct_options': ['2700K', '3000K', '4000K', '6000K'],
            'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '15W/m', 'lumens': 1500, 'cri': '90+',
            'price': 45.00, 'images': ['/innovation-collection.png'], 'description': 'Spotless COB LED strip', 'is_featured': True
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'FLEX-24V-5M-3K', 'name': 'Single Color Flex Strip 24V 5m 3000K',
            'collection_slug': 'lumi-flex', 'category_slug': 'flex-strip', 'family': 'FLEX-BASIC',
            'mounting': 'Adhesive', 'colors': ['Strip'], 'cct_options': ['2700K', '3000K', '4000K', '6000K'],
            'beam_angles': ['120'], 'ip_rating': 'IP65', 'power': '12W/m', 'lumens': 1200, 'cri': '80+',
            'price': 35.00, 'images': ['/innovation-collection.png'], 'description': 'Waterproof LED strip'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'RGB-24V-5M', 'name': 'RGB Flex Strip 24V 5m Full Color',
            'collection_slug': 'lumi-flex', 'category_slug': 'rgb-strip', 'family': 'RGB-PRO',
            'mounting': 'Adhesive', 'colors': ['RGB'], 'cct_options': ['RGB'],
            'beam_angles': ['120'], 'ip_rating': 'IP65', 'power': '14W/m', 'lumens': 1000, 'cri': 'N/A',
            'price': 55.00, 'images': ['/innovation-collection.png'], 'description': 'Full color RGB strip with controller'
        },
        
        # LUMI TRONIX - Drivers (10 products)
        {
            'product_id': str(uuid.uuid4()), 'sku': 'DRV-CV-60W-24V', 'name': 'CV Driver 60W 24V Constant Voltage',
            'collection_slug': 'lumi-tronix', 'category_slug': 'cv-drivers', 'family': 'CV-SERIES',
            'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'],
            'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': '60W', 'lumens': 0, 'cri': 'N/A',
            'price': 35.00, 'images': ['/innovation-collection.png'], 'description': 'Constant voltage LED driver', 'voltage': '220-240V AC / 24V DC'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'DRV-CV-100W-24V', 'name': 'CV Driver 100W 24V Constant Voltage',
            'collection_slug': 'lumi-tronix', 'category_slug': 'cv-drivers', 'family': 'CV-SERIES',
            'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'],
            'beam_angles': ['N/A'], 'ip_rating': 'IP67', 'power': '100W', 'lumens': 0, 'cri': 'N/A',
            'price': 55.00, 'images': ['/innovation-collection.png'], 'description': 'Waterproof constant voltage driver', 'voltage': '220-240V AC / 24V DC'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'DRV-CC-40W-1050', 'name': 'CC Driver 40W 1050mA Constant Current',
            'collection_slug': 'lumi-tronix', 'category_slug': 'cc-drivers', 'family': 'CC-SERIES',
            'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'],
            'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': '40W', 'lumens': 0, 'cri': 'N/A',
            'price': 42.00, 'images': ['/innovation-collection.png'], 'description': 'Constant current LED driver 1050mA', 'voltage': '220-240V AC'
        },
        {
            'product_id': str(uuid.uuid4()), 'sku': 'CTRL-DALI-4CH', 'name': 'DALI Controller 4 Channel',
            'collection_slug': 'lumi-tronix', 'category_slug': 'controllers', 'family': 'DALI-PRO',
            'mounting': 'DIN Rail', 'colors': ['Grey'], 'cct_options': ['N/A'],
            'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': 'N/A', 'lumens': 0, 'cri': 'N/A',
            'price': 185.00, 'images': ['/innovation-collection.png'], 'description': 'Professional DALI lighting controller'
        }
    ]
    
    # Add more products to reach 50 total
    products_data.extend([
        # Additional Track Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'WIPPER-TRK-35W-WH-4K', 'name': 'WIPPER Track Light 35W White 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'track-light', 'family': 'WIPPER', 'mounting': 'Track Mounted', 'colors': ['White', 'Black'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '35W', 'lumens': 3700, 'cri': '90+', 'price': 180.00, 'images': ['/category-track-spotlights.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'OVEGA-TRK-28W-BK-3K', 'name': 'OVEGA Track Light 28W Black 3000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'track-light', 'family': 'OVEGA', 'mounting': 'Track Mounted', 'colors': ['Black'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['15', '24'], 'ip_rating': 'IP20', 'power': '28W', 'lumens': 3000, 'cri': '95+', 'price': 205.00, 'images': ['/category-track-spotlights.png']},
        
        # Additional Spot Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'FUSION-SPT-22W-WH-4K', 'name': 'FUSION Spot Light 22W White 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'FUSION', 'mounting': 'Ceiling Recessed', 'colors': ['White', 'Silver'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['24', '36'], 'ip_rating': 'IP40', 'power': '22W', 'lumens': 2300, 'cri': '90+', 'price': 140.00, 'images': ['/category-ceiling-spotlights.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'METEOR-SPT-16W-BK-3K', 'name': 'METEOR Spot Light 16W Black 3000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'METEOR', 'mounting': 'Surface Mounted', 'colors': ['Black', 'White'], 'cct_options': ['2700K', '3000K', '4000K'], 'beam_angles': ['24'], 'ip_rating': 'IP20', 'power': '16W', 'lumens': 1650, 'cri': '95+', 'price': 150.00, 'images': ['/innovation-collection.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'PICCOLO-SPT-10W-WH-4K', 'name': 'PICCOLO Spot Light 10W White 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'spot-light', 'family': 'PICCOLO', 'mounting': 'Ceiling Recessed', 'colors': ['White'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '10W', 'lumens': 1000, 'cri': '90+', 'price': 95.00, 'images': ['/innovation-collection.png']},
        
        # Additional Down Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'TRESCO-DWN-20W-BK-3K', 'name': 'TRESCO Down Light 20W Black 3000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'down-light', 'family': 'TRESCO', 'mounting': 'Ceiling Recessed', 'colors': ['Black', 'White'], 'cct_options': ['2700K', '3000K', '4000K'], 'beam_angles': ['38', '60'], 'ip_rating': 'IP20', 'power': '20W', 'lumens': 2000, 'cri': '90+', 'price': 115.00, 'images': ['/category-ceiling-luminaires.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'BENEATH-DWN-12W-WH-4K', 'name': 'BENEATH Down Light 12W White 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'down-light', 'family': 'BENEATH', 'mounting': 'Ceiling Recessed', 'colors': ['White'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['60'], 'ip_rating': 'IP44', 'power': '12W', 'lumens': 1200, 'cri': '90+', 'price': 85.00, 'images': ['/category-ceiling-luminaires.png']},
        
        # Magnetic Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'MAG-SPOT-15W-BK-3K', 'name': 'Magnetic Spot 15W Black 3000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'magnetic-light', 'family': 'MAG-PRO', 'mounting': 'Magnetic Track', 'colors': ['Black', 'White'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['24', '36'], 'ip_rating': 'IP20', 'power': '15W', 'lumens': 1500, 'cri': '90+', 'price': 125.00, 'images': ['/innovation-collection.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'MAG-LIN-20W-WH-4K', 'name': 'Magnetic Linear 20W White 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'magnetic-light', 'family': 'MAG-LINE', 'mounting': 'Magnetic Track', 'colors': ['White', 'Silver'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '20W', 'lumens': 2000, 'cri': '90+', 'price': 145.00, 'images': ['/category-profile-systems.png']},
        
        # Panel Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'PNL-40W-600-4K', 'name': 'Panel Light 40W 600x600mm 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'panel-light', 'family': 'PANEL-SQUARE', 'mounting': 'Ceiling Recessed', 'colors': ['White'], 'cct_options': ['3000K', '4000K', '6000K'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '40W', 'lumens': 4000, 'cri': '80+', 'price': 125.00, 'images': ['/innovation-collection.png'], 'dimensions': '600x600mm'},
        {'product_id': str(uuid.uuid4()), 'sku': 'PNL-36W-1200-4K', 'name': 'Panel Light 36W 300x1200mm 4000K', 'collection_slug': 'lumi-indoor', 'category_slug': 'panel-light', 'family': 'PANEL-RECT', 'mounting': 'Ceiling Recessed', 'colors': ['White'], 'cct_options': ['4000K', '6000K'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '36W', 'lumens': 3600, 'cri': '80+', 'price': 115.00, 'images': ['/innovation-collection.png'], 'dimensions': '300x1200mm'},
        
        # Additional Outdoor - Wall Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'WALL-OUT-12W-BK-3K', 'name': 'Outdoor Wall Light 12W Black 3000K', 'collection_slug': 'lumi-outdoor', 'category_slug': 'wall-light-outdoor', 'family': 'WALL-MODERN', 'mounting': 'Wall Surface', 'colors': ['Black', 'Grey'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['90'], 'ip_rating': 'IP65', 'power': '12W', 'lumens': 1200, 'cri': '80+', 'price': 115.00, 'images': ['/category-outdoor-lighting.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'WALL-OUT-18W-GR-4K', 'name': 'Outdoor Wall Light 18W Grey 4000K', 'collection_slug': 'lumi-outdoor', 'category_slug': 'wall-light-outdoor', 'family': 'WALL-CUBE', 'mounting': 'Wall Surface', 'colors': ['Grey', 'Black'], 'cct_options': ['3000K', '4000K'], 'beam_angles': ['120'], 'ip_rating': 'IP65', 'power': '18W', 'lumens': 1800, 'cri': '80+', 'price': 135.00, 'images': ['/category-outdoor-lighting.png']},
        
        # Garden Lights
        {'product_id': str(uuid.uuid4()), 'sku': 'GRD-8W-BK-3K', 'name': 'Garden Spike Light 8W Black 3000K', 'collection_slug': 'lumi-outdoor', 'category_slug': 'garden-light', 'family': 'GARDEN-CLASSIC', 'mounting': 'Ground Spike', 'colors': ['Black', 'Bronze'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['24', '36'], 'ip_rating': 'IP65', 'power': '8W', 'lumens': 800, 'cri': '80+', 'price': 95.00, 'images': ['/category-outdoor-lighting.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'GRD-12W-BRZ-3K', 'name': 'Garden Spike Light 12W Bronze 3000K', 'collection_slug': 'lumi-outdoor', 'category_slug': 'garden-light', 'family': 'GARDEN-PRO', 'mounting': 'Ground Spike', 'colors': ['Bronze', 'Black'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['15', '24'], 'ip_rating': 'IP67', 'power': '12W', 'lumens': 1200, 'cri': '90+', 'price': 115.00, 'images': ['/category-outdoor-lighting.png']},
        
        # Additional Inground
        {'product_id': str(uuid.uuid4()), 'sku': 'IGR-8W-SS-3K-SQ', 'name': 'Inground Square 8W Stainless 3000K', 'collection_slug': 'lumi-outdoor', 'category_slug': 'inground-light', 'family': 'COMPACT', 'mounting': 'Floor Recessed', 'colors': ['Stainless Steel'], 'cct_options': ['2700K', '3000K', '4000K'], 'beam_angles': ['24'], 'ip_rating': 'IP67', 'power': '8W', 'lumens': 800, 'cri': '80+', 'price': 125.00, 'images': ['/category-outdoor-lighting.png']},
        
        # Additional Bollards
        {'product_id': str(uuid.uuid4()), 'sku': 'BOL-12W-GR-3K-450', 'name': 'Bollard Compact 12W Grey 3000K 450mm', 'collection_slug': 'lumi-outdoor', 'category_slug': 'bollard-light', 'family': 'MINI', 'mounting': 'Floor Surface', 'colors': ['Grey'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['360'], 'ip_rating': 'IP65', 'power': '12W', 'lumens': 1200, 'cri': '80+', 'price': 195.00, 'images': ['/category-outdoor-lighting.png'], 'dimensions': '450mm height'},
        
        # Additional Profiles
        {'product_id': str(uuid.uuid4()), 'sku': 'PRO-RCS-1M-WH', 'name': 'Recessed Profile 1000mm White Aluminum', 'collection_slug': 'lumi-pro', 'category_slug': 'recessed-profile', 'family': 'PRO-LINE', 'mounting': 'Ceiling Recessed', 'colors': ['White', 'Black'], 'cct_options': ['Tunable'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+', 'price': 55.00, 'images': ['/category-profile-systems.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'PRO-SRF-1M-BK', 'name': 'Surface Profile 1000mm Black Aluminum', 'collection_slug': 'lumi-pro', 'category_slug': 'surface-profile', 'family': 'PRO-LINE', 'mounting': 'Ceiling Surface', 'colors': ['Black', 'White'], 'cct_options': ['Tunable'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+', 'price': 48.00, 'images': ['/category-profile-systems.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'PRO-PEN-2M-WH', 'name': 'Pendant Profile 2000mm White Aluminum', 'collection_slug': 'lumi-pro', 'category_slug': 'pendant-profile', 'family': 'PRO-SUSPEND', 'mounting': 'Ceiling Suspended', 'colors': ['White', 'Silver'], 'cct_options': ['Tunable'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': 'Per meter', 'lumens': 0, 'cri': '90+', 'price': 135.00, 'images': ['/category-profile-systems.png']},
        
        # Additional Flex Strips
        {'product_id': str(uuid.uuid4()), 'sku': 'COB-24V-5M-4K', 'name': 'COB Strip 24V 5m 4000K High Density', 'collection_slug': 'lumi-flex', 'category_slug': 'cob-strip', 'family': 'COB-HD', 'mounting': 'Adhesive', 'colors': ['Strip'], 'cct_options': ['3000K', '4000K', '6000K'], 'beam_angles': ['120'], 'ip_rating': 'IP67', 'power': '15W/m', 'lumens': 1500, 'cri': '90+', 'price': 52.00, 'images': ['/innovation-collection.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'COB-12V-5M-3K', 'name': 'COB Strip 12V 5m 3000K Standard', 'collection_slug': 'lumi-flex', 'category_slug': 'cob-strip', 'family': 'COB-STD', 'mounting': 'Adhesive', 'colors': ['Strip'], 'cct_options': ['2700K', '3000K'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '10W/m', 'lumens': 1000, 'cri': '90+', 'price': 38.00, 'images': ['/innovation-collection.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'FLEX-12V-5M-4K', 'name': 'Single Color Flex Strip 12V 5m 4000K', 'collection_slug': 'lumi-flex', 'category_slug': 'flex-strip', 'family': 'FLEX-BASIC', 'mounting': 'Adhesive', 'colors': ['Strip'], 'cct_options': ['3000K', '4000K', '6000K'], 'beam_angles': ['120'], 'ip_rating': 'IP20', 'power': '9.6W/m', 'lumens': 960, 'cri': '80+', 'price': 28.00, 'images': ['/innovation-collection.png']},
        
        # Additional Drivers
        {'product_id': str(uuid.uuid4()), 'sku': 'DRV-CV-150W-24V', 'name': 'CV Driver 150W 24V Constant Voltage', 'collection_slug': 'lumi-tronix', 'category_slug': 'cv-drivers', 'family': 'CV-SERIES', 'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'], 'beam_angles': ['N/A'], 'ip_rating': 'IP67', 'power': '150W', 'lumens': 0, 'cri': 'N/A', 'price': 75.00, 'images': ['/innovation-collection.png'], 'voltage': '220-240V AC / 24V DC'},
        {'product_id': str(uuid.uuid4()), 'sku': 'DRV-CC-60W-1400', 'name': 'CC Driver 60W 1400mA Constant Current', 'collection_slug': 'lumi-tronix', 'category_slug': 'cc-drivers', 'family': 'CC-SERIES', 'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'], 'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': '60W', 'lumens': 0, 'cri': 'N/A', 'price': 48.00, 'images': ['/innovation-collection.png'], 'voltage': '220-240V AC'},
        {'product_id': str(uuid.uuid4()), 'sku': 'DRV-CC-80W-1750', 'name': 'CC Driver 80W 1750mA Constant Current', 'collection_slug': 'lumi-tronix', 'category_slug': 'cc-drivers', 'family': 'CC-SERIES', 'mounting': 'External', 'colors': ['Black'], 'cct_options': ['N/A'], 'beam_angles': ['N/A'], 'ip_rating': 'IP67', 'power': '80W', 'lumens': 0, 'cri': 'N/A', 'price': 65.00, 'images': ['/innovation-collection.png'], 'voltage': '220-240V AC'},
        {'product_id': str(uuid.uuid4()), 'sku': 'CTRL-DMX-8CH', 'name': 'DMX Controller 8 Channel', 'collection_slug': 'lumi-tronix', 'category_slug': 'controllers', 'family': 'DMX-PRO', 'mounting': 'DIN Rail', 'colors': ['Grey'], 'cct_options': ['N/A'], 'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': 'N/A', 'lumens': 0, 'cri': 'N/A', 'price': 245.00, 'images': ['/innovation-collection.png']},
        {'product_id': str(uuid.uuid4()), 'sku': 'CTRL-RGB-WIFI', 'name': 'RGB Controller WiFi Smart', 'collection_slug': 'lumi-tronix', 'category_slug': 'controllers', 'family': 'SMART-CTRL', 'mounting': 'External', 'colors': ['White'], 'cct_options': ['N/A'], 'beam_angles': ['N/A'], 'ip_rating': 'IP20', 'power': 'N/A', 'lumens': 0, 'cri': 'N/A', 'price': 95.00, 'images': ['/innovation-collection.png']}
    ])
    
    await db.products.insert_many(products_data)
    print(f"✅ Created {len(products_data)} products")
    
    # Update product counts
    for collection in collections_data:
        count = await db.products.count_documents({'collection_slug': collection['slug']})
        await db.collections.update_one(
            {'slug': collection['slug']},
            {'$set': {'product_count': count}}
        )
    
    for category in categories_data:
        count = await db.products.count_documents({'category_slug': category['slug']})
        await db.categories.update_one(
            {'slug': category['slug']},
            {'$set': {'product_count': count}}
        )
    
    print("✅ Updated product counts")
    print(f"\n🎉 Database seeded successfully!")
    print(f"   Collections: {len(collections_data)}")
    print(f"   Categories: {len(categories_data)}")
    print(f"   Products: {len(products_data)}")

if __name__ == "__main__":
    asyncio.run(seed_product_database())
