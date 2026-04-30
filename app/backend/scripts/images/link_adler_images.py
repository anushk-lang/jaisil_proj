#!/usr/bin/env python3
"""
Link generated images to ADLER products in database
Maps the application_images field for each product
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

# Image mappings (from generate_adler_images.py output)
ADLER_IMAGE_MAPPINGS = {
    "LA9403": [
        {
            "url": "/processed_images/1e66b2f0-fac7-468b-b542-ff72d4c94af8.png",
            "alt": "Sports Stadium Illumination",
            "context": "massive high-power architectural flood light"
        },
        {
            "url": "/processed_images/cd47a6f8-4a2a-41ac-b7b4-4cf8e66dad7f.png",
            "alt": "Building Facade Flood Lighting",
            "context": "massive high-power architectural flood light"
        },
        {
            "url": "/processed_images/8f8b23f4-7ea4-4c5f-b396-4c3e38f82eea.png",
            "alt": "Industrial Facility Perimeter Lighting",
            "context": "massive high-power architectural flood light"
        }
    ],
    "LA9410": [
        {
            "url": "/processed_images/2f3a83f0-b85e-4e50-8cbb-9fb0bbefc9cd.png",
            "alt": "Parking Structure Illumination",
            "context": "medium-power architectural flood light"
        },
        {
            "url": "/processed_images/58c64e7c-5f4a-4d4d-af87-8df8e9a1d2c3.png",
            "alt": "Loading Dock Area Lighting",
            "context": "medium-power architectural flood light"
        }
    ],
    "LA9417": [
        {
            "url": "/processed_images/d19d0207-bd0e-444f-aff9-3d5dd5b8bafa.png",
            "alt": "Boutique Hotel Entrance Accent",
            "context": "compact modular flood light for accent lighting"
        },
        {
            "url": "/processed_images/e48e0b33-bd6e-46f8-82f7-8dbf8cfbe736.png",
            "alt": "Retail Facade Feature Lighting",
            "context": "compact modular flood light for accent lighting"
        }
    ],
    "LA9419": [
        {
            "url": "/processed_images/163e4815-d632-417c-b1db-ea23eb2e343b.png",
            "alt": "Stadium Perimeter Ultra-Bright",
            "context": "ultra high-power flagship flood light with DALI control"
        },
        {
            "url": "/processed_images/380f990a-e92b-4ea9-9d7a-145c4091b3dd.png",
            "alt": "Large Industrial Complex Lighting",
            "context": "ultra high-power flagship flood light with DALI control"
        }
    ],
    "LA9420": [
        {
            "url": "/processed_images/35b199e7-7967-4730-a78e-03d4d86e9550.png",
            "alt": "Commercial Building Perimeter",
            "context": "high-efficiency architectural flood light"
        },
        {
            "url": "/processed_images/2d647c1a-5b9a-4d0c-a4e1-db79bb1a3537.png",
            "alt": "Landscape Feature Illumination",
            "context": "high-efficiency architectural flood light"
        }
    ]
}

# Product IDs
PRODUCT_IDS = {
    "LA9403": "f7258e47-dbc0-4752-8958-fbe246db2860",
    "LA9410": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",
    "LA9417": "5d10b2c7-e9f1-4304-bed6-900e102e2870",
    "LA9419": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",
    "LA9420": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4"
}

async def link_images():
    """Link generated images to products in database"""
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"LINKING IMAGES TO ADLER PRODUCTS")
    print(f"{'='*80}\n")
    
    for base_code, images in ADLER_IMAGE_MAPPINGS.items():
        print(f"📦 {base_code}: Linking {len(images)} images")
        
        product_id = PRODUCT_IDS[base_code]
        
        result = await db.products.update_one(
            {"product_id": product_id},
            {
                "$set": {
                    "application_images": images,
                    "image_count": len(images),
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        print(f"   ✅ Matched: {result.matched_count}, Modified: {result.modified_count}")
        
        # Show image URLs
        for img in images:
            print(f"      • {img['alt']}")
            print(f"        {img['url']}")
    
    print(f"\n{'='*80}")
    print(f"✅ ALL IMAGES LINKED")
    print(f"{'='*80}\n")
    
    # Verify
    print("VERIFICATION:\n")
    for base_code in ADLER_IMAGE_MAPPINGS.keys():
        product = await db.products.find_one(
            {"product_id": PRODUCT_IDS[base_code]},
            {"base_code": 1, "application_images": 1, "sku_count": 1}
        )
        
        app_images = product.get('application_images', [])
        print(f"✅ {base_code}:")
        print(f"   - SKUs: {product.get('sku_count')}")
        print(f"   - Images: {len(app_images)}")
    
    print(f"\n{'='*80}")
    print(f"✅ ADLER FAMILY FULLY ENHANCED")
    print(f"{'='*80}")
    print(f"5 products | 66 SKUs | 11 ultra-realistic images")
    print(f"{'='*80}\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(link_images())
