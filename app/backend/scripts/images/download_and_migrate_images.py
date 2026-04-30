#!/usr/bin/env python3
"""
Download all ERP images and update database with local paths
"""

import os
import asyncio
import httpx
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Target directory
IMAGE_DIR = Path('/app/frontend/public/product-images')
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

async def download_image(session, url, dest_path):
    """Download image from URL to local path"""
    try:
        if dest_path.exists():
            return True, "EXISTS"
        
        response = await session.get(url, timeout=15.0)
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            return True, "DOWNLOADED"
        else:
            return False, f"HTTP_{response.status_code}"
    except Exception as e:
        return False, str(type(e).__name__)

async def main():
    print("=" * 100)
    print("ERP IMAGE DOWNLOAD & DATABASE UPDATE")
    print("=" * 100)
    
    # Get all products with ERP images
    products = list(db.products.find({
        'primary_image': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}
    }, {
        'product_id': 1,
        'primary_image': 1,
        'images': 1
    }))
    
    print(f"\n📊 Found {len(products):,} products with ERP images")
    
    # Collect all unique ERP URLs
    all_erp_urls = set()
    for p in products:
        primary = p.get('primary_image', '')
        if primary and 'erp.ihgind.com' in primary:
            all_erp_urls.add(primary)
        
        for img in p.get('images', []):
            if img and 'erp.ihgind.com' in img:
                all_erp_urls.add(img)
    
    print(f"✅ Total unique ERP images to download: {len(all_erp_urls):,}")
    
    # Download images
    print(f"\n🔧 Downloading images...")
    
    downloaded = 0
    existed = 0
    failed = 0
    
    async with httpx.AsyncClient() as session:
        # Process in batches
        batch_size = 50
        all_urls = list(all_erp_urls)
        
        for i in range(0, len(all_urls), batch_size):
            batch = all_urls[i:i + batch_size]
            
            tasks = []
            for url in batch:
                # Extract filename from URL
                filename = Path(urlparse(url).path).name
                dest_path = IMAGE_DIR / filename
                tasks.append(download_image(session, url, dest_path))
            
            results = await asyncio.gather(*tasks)
            
            for success, status in results:
                if success:
                    if status == "DOWNLOADED":
                        downloaded += 1
                    else:
                        existed += 1
                else:
                    failed += 1
            
            # Progress
            progress = min(i + batch_size, len(all_urls))
            print(f"   Progress: {progress:,} / {len(all_urls):,} ({progress/len(all_urls)*100:.1f}%)")
    
    print(f"\n📊 Download Results:")
    print(f"   - Downloaded: {downloaded:,}")
    print(f"   - Already existed: {existed:,}")
    print(f"   - Failed: {failed:,}")
    
    # Update database
    print(f"\n🔧 Updating database with local image paths...")
    
    bulk_ops = []
    for product in products:
        primary = product.get('primary_image', '')
        images = product.get('images', [])
        
        updates = {}
        
        # Update primary_image
        if primary and 'erp.ihgind.com' in primary:
            filename = Path(urlparse(primary).path).name
            local_path = f"/product-images/{filename}"
            updates['primary_image'] = local_path
        
        # Update images array
        new_images = []
        for img in images:
            if img and 'erp.ihgind.com' in img:
                filename = Path(urlparse(img).path).name
                new_images.append(f"/product-images/{filename}")
            else:
                new_images.append(img)
        
        if new_images:
            updates['images'] = new_images
        
        if updates:
            updates['updated_at'] = datetime.now(timezone.utc)
            bulk_ops.append(UpdateOne(
                {'product_id': product['product_id']},
                {'$set': updates}
            ))
    
    # Execute bulk updates
    if bulk_ops:
        print(f"   Updating {len(bulk_ops):,} products...")
        result = db.products.bulk_write(bulk_ops, ordered=False)
        print(f"   ✅ Updated {result.modified_count:,} products")
    
    print("\n" + "=" * 100)
    print("IMAGE MIGRATION COMPLETE")
    print("=" * 100)
    
    print(f"\n🎯 RESULTS:")
    print(f"   - Images downloaded: {downloaded + existed:,}")
    print(f"   - Database records updated: {len(bulk_ops):,}")
    print(f"   - Local image path: /app/frontend/public/product-images/")
    print(f"   - Frontend URL path: /product-images/{{filename}}")

if __name__ == '__main__':
    asyncio.run(main())
