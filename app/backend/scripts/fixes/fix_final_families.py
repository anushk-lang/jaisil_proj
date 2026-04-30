#!/usr/bin/env python3
"""
Fix the final 3 families by getting images from Excel file
"""

import asyncio
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
from pathlib import Path
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

IMAGE_DIR = Path('/app/frontend/public/product-images')

# Mapping of family to image URL from Excel
FAMILY_IMAGE_URLS = {
    '3528 SERIES': 'https://erp.ihgind.com//files/lb9958_1.jpg',
    '2835 SERIES': 'https://erp.ihgind.com//files/lb9995_1_1.jpg',
    'COB SERIES': 'https://erp.ihgind.com//files/LUMIFLEX-COB-IP67.jpg'  # From earlier analysis
}

async def download_image(session, url, filename):
    """Download a single image"""
    try:
        dest_path = IMAGE_DIR / filename
        
        if dest_path.exists():
            print(f"  ✓ Already exists: {filename}")
            return True, "exists"
        
        print(f"  ⬇️  Downloading: {url}")
        response = await session.get(url, timeout=15.0, follow_redirects=True)
        
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            print(f"  ✅ Downloaded: {filename} ({len(response.content)} bytes)")
            return True, "downloaded"
        else:
            print(f"  ❌ HTTP {response.status_code}")
            return False, f"http_{response.status_code}"
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False, str(type(e).__name__)

async def main():
    print("=" * 100)
    print("FIX FINAL 3 FAMILIES WITH IMAGES FROM EXCEL")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    async with httpx.AsyncClient() as session:
        for family_name, image_url in FAMILY_IMAGE_URLS.items():
            print(f"\n🔧 Processing family: {family_name}")
            
            # Extract filename from URL
            filename = Path(image_url).name
            
            # Download image
            success, status = await download_image(session, image_url, filename)
            
            if success:
                local_path = f"/product-images/{filename}"
                
                # Update ALL products in this family
                result = await db.products.update_many(
                    {"family": family_name},
                    {"$set": {
                        "display_image": local_path,
                        "primary_image": local_path,
                        "image_url": local_path
                    }}
                )
                
                print(f"  ✓ Updated {result.modified_count} products with image: {local_path}")
    
    # Final verification
    print("\n" + "=" * 100)
    print("FINAL VERIFICATION")
    print("=" * 100)
    
    # Check families with real images
    families_pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
            }
        },
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    
    result = await db.products.aggregate(families_pipeline).to_list(1)
    families_with_images = result[0]['total'] if result else 0
    
    # Total families
    all_families_pipeline = [
        {"$match": {"family": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    
    result2 = await db.products.aggregate(all_families_pipeline).to_list(1)
    total_families = result2[0]['total'] if result2 else 0
    
    print(f"✅ Families with real images: {families_with_images} / {total_families} ({families_with_images/total_families*100:.1f}%)")
    
    # Check if any families still without images
    remaining_pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "$or": [
                    {"display_image": {"$regex": "placeholder"}},
                    {"display_image": {"$exists": False}},
                    {"display_image": None},
                    {"display_image": ""}
                ]
            }
        },
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    
    result3 = await db.products.aggregate(remaining_pipeline).to_list(1)
    families_without = result3[0]['total'] if result3 else 0
    
    if families_without == 0:
        print(f"🎉 ALL FAMILIES NOW HAVE IMAGES!")
    else:
        print(f"⚠️  {families_without} families still without images")
    
    print("=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
