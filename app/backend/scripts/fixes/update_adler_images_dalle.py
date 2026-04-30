#!/usr/bin/env python3
"""
Final update: Link all DALL-E 3 generated images to ADLER products
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

# Final image mappings with DALL-E 3 generated images
ADLER_IMAGES_FINAL = {
    "LA9403": {
        "product_id": "f7258e47-dbc0-4752-8958-fbe246db2860",
        "images": [
            {
                "url": "/generated-applications/adler/la9403_stadium.jpg",
                "alt": "ADLER LA9403 500W illuminating professional sports stadium",
                "context": "Stadium Full Illumination"
            },
            {
                "url": "/generated-applications/adler/la9403_building.jpg",
                "alt": "ADLER LA9403 500W facade lighting on Dubai office tower",
                "context": "Commercial Building Facade"
            },
            {
                "url": "/generated-applications/adler/la9403_industrial.jpg",
                "alt": "ADLER LA9403 500W industrial perimeter security lighting",
                "context": "Industrial Facility Perimeter"
            }
        ]
    },
    "LA9410": {
        "product_id": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",
        "images": [
            {
                "url": "/generated-applications/adler/la9410_parking.jpg",
                "alt": "ADLER LA9410 300W parking structure illumination",
                "context": "Multi-Level Parking Structure"
            },
            {
                "url": "/generated-applications/adler/la9410_loading.jpg",
                "alt": "ADLER LA9410 300W loading dock area lighting",
                "context": "Commercial Loading Dock"
            }
        ]
    },
    "LA9417": {
        "product_id": "5d10b2c7-e9f1-4304-bed6-900e102e2870",
        "images": [
            {
                "url": "/generated-applications/adler/la9417_hotel.jpg",
                "alt": "ADLER LA9417 50W compact accent lighting at luxury hotel entrance",
                "context": "Luxury Hotel Entrance Accent"
            },
            {
                "url": "/generated-applications/adler/la9417_retail.jpg",
                "alt": "ADLER LA9417 50W retail facade feature lighting",
                "context": "Premium Retail Facade Lighting"
            }
        ]
    },
    "LA9419": {
        "product_id": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",
        "images": [
            {
                "url": "/generated-applications/adler/la9419_stadium.jpg",
                "alt": "ADLER LA9419 600W ultra-bright stadium illumination",
                "context": "Professional Stadium Ultra-Bright"
            },
            {
                "url": "/generated-applications/adler/la9419_industrial.jpg",
                "alt": "ADLER LA9419 600W large-scale industrial complex lighting",
                "context": "Large-Scale Industrial Complex"
            }
        ]
    },
    "LA9420": {
        "product_id": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4",
        "images": [
            {
                "url": "/generated-applications/adler/la9420_commercial.jpg",
                "alt": "ADLER LA9420 350W office complex perimeter lighting",
                "context": "Modern Office Complex Perimeter"
            },
            {
                "url": "/generated-applications/adler/la9420_landscape.jpg",
                "alt": "ADLER LA9420 350W premium landscape lighting Dubai villa",
                "context": "Premium Landscape and Hardscape"
            }
        ]
    }
}

async def update_all_images():
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"FINAL IMAGE UPDATE - ALL ADLER PRODUCTS")
    print(f"{'='*80}\n")
    
    for base_code, data in ADLER_IMAGES_FINAL.items():
        print(f"📦 {base_code}: Updating with {len(data['images'])} DALL-E 3 images")
        
        result = await db.products.update_one(
            {"product_id": data['product_id']},
            {
                "$set": {
                    "application_images": data['images'],
                    "image_count": len(data['images']),
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        print(f"   ✅ Updated (matched: {result.matched_count})")
        for img in data['images']:
            print(f"      • {img['context']}")
        print()
    
    print(f"{'='*80}")
    print(f"✅ ALL 5 ADLER PRODUCTS UPDATED")
    print(f"{'='*80}")
    print(f"Total: 11 professional DALL-E 3 images linked")
    print(f"{'='*80}\n")
    
    client.close()

asyncio.run(update_all_images())
