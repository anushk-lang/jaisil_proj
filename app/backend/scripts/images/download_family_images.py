#!/usr/bin/env python3
"""
Download one representative image per family from ERP URLs
This ensures each family has at least one real product image
"""

import os
import asyncio
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
from pathlib import Path
from urllib.parse import urlparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

IMAGE_DIR = Path('/app/frontend/public/product-images')
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

async def download_image(session, url, filename):
    """Download a single image from URL"""
    try:
        dest_path = IMAGE_DIR / filename
        
        # Skip if already exists
        if dest_path.exists():
            logger.info(f"  ✓ Already exists: {filename}")
            return True, "exists"
        
        logger.info(f"  ⬇️  Downloading: {url}")
        response = await session.get(url, timeout=15.0, follow_redirects=True)
        
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            logger.info(f"  ✅ Downloaded: {filename} ({len(response.content)} bytes)")
            return True, "downloaded"
        else:
            logger.warning(f"  ❌ HTTP {response.status_code}: {url}")
            return False, f"http_{response.status_code}"
            
    except httpx.TimeoutException:
        logger.warning(f"  ⏱️  Timeout: {url}")
        return False, "timeout"
    except Exception as e:
        logger.error(f"  ❌ Error downloading {url}: {str(e)}")
        return False, str(type(e).__name__)

async def main():
    print("=" * 100)
    print("FAMILY IMAGE DOWNLOADER")
    print("Download one representative image per product family from ERP")
    print("=" * 100)
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Step 1: Find all families that need images
    print("\n📊 Analyzing families...")
    
    # Get families and their first product with an ERP image URL
    pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "image_url": {"$regex": "erp.ihgind.com"}
            }
        },
        {
            "$group": {
                "_id": "$family",
                "first_product_id": {"$first": "$_id"},
                "first_sku": {"$first": "$sku"},
                "first_image_url": {"$first": "$image_url"},
                "product_count": {"$sum": 1}
            }
        },
        {"$sort": {"product_count": -1}}
    ]
    
    families_to_download = []
    async for family_doc in db.products.aggregate(pipeline):
        families_to_download.append(family_doc)
    
    total_families = len(families_to_download)
    print(f"✅ Found {total_families} families with ERP images")
    
    if total_families == 0:
        print("\n⚠️  No families found with ERP image URLs!")
        print("Checking image_url field in database...")
        sample = await db.products.find_one({"image_url": {"$exists": True}})
        if sample:
            print(f"Sample image_url: {sample.get('image_url')}")
        client.close()
        return
    
    # Step 2: Download images
    print(f"\n⬇️  Downloading {total_families} family images...")
    
    downloaded = 0
    existed = 0
    failed = 0
    failed_families = []
    
    async with httpx.AsyncClient() as session:
        for idx, family_doc in enumerate(families_to_download, 1):
            family_name = family_doc["_id"]
            image_url = family_doc["first_image_url"]
            product_id = family_doc["first_product_id"]
            
            # Extract filename from URL
            filename = Path(urlparse(image_url).path).name
            
            # Ensure filename is valid
            if not filename or filename == "":
                filename = f"family_{family_name.lower().replace(' ', '_')}.jpg"
            
            print(f"\n[{idx}/{total_families}] Family: {family_name} ({family_doc['product_count']} products)")
            
            # Download the image
            success, status = await download_image(session, image_url, filename)
            
            if success:
                # Update the product in database to use local path
                local_path = f"/product-images/{filename}"
                
                await db.products.update_one(
                    {"_id": product_id},
                    {"$set": {"display_image": local_path}}
                )
                
                logger.info(f"  ✓ Updated product {family_doc.get('first_sku', 'N/A')} with local image")
                
                if status == "exists":
                    existed += 1
                else:
                    downloaded += 1
            else:
                failed += 1
                failed_families.append((family_name, image_url, status))
    
    # Summary
    print("\n" + "=" * 100)
    print("DOWNLOAD SUMMARY")
    print("=" * 100)
    print(f"✅ Total families processed: {total_families}")
    print(f"   - Downloaded: {downloaded}")
    print(f"   - Already existed: {existed}")
    print(f"   - Failed: {failed}")
    
    if failed_families:
        print(f"\n⚠️  Failed families ({len(failed_families)}):")
        for family_name, url, status in failed_families[:10]:
            print(f"   - {family_name}: {status} - {url[:60]}")
    
    print("\n✅ DOWNLOAD COMPLETE!")
    print("=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
