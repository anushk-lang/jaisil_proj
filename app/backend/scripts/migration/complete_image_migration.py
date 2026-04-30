#!/usr/bin/env python3
"""
Download remaining images and update database to achieve 100% local hosting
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

IMAGE_DIR = Path('/app/frontend/public/product-images')
ERP_BASE = "https://erp.ihgind.com"

async def download_image(session, url):
    """Download single image"""
    try:
        filename = Path(urlparse(url).path).name
        dest_path = IMAGE_DIR / filename
        
        if dest_path.exists():
            return True, "EXISTS", filename
        
        response = await session.get(url, timeout=10.0)
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            return True, "DOWNLOADED", filename
        return False, f"HTTP_{response.status_code}", filename
    except Exception as e:
        return False, type(e).__name__, filename

async def main():
    print("=" * 100)
    print("FINAL IMAGE MIGRATION - 100% COMPLETION")
    print("=" * 100)
    
    # Get all products NOT using local images
    remaining = list(db.products.find({
        'is_accessory': {'$ne': True},
        'primary_image': {'$not': {'$regex': '^/product-images/', '$options': 'i'}}
    }, {
        'product_id': 1,
        'name': 1,
        'primary_image': 1,
        'images': 1
    }))
    
    print(f"\n📊 Found {len(remaining)} products with remote images")
    
    # Collect all unique URLs and convert to full URLs
    unique_urls = set()
    
    for p in remaining:
        primary = p.get('primary_image', '')
        
        # Convert to full URL if needed
        if primary:
            if primary.startswith('http'):
                unique_urls.add(primary)
            elif primary.startswith('/'):
                # Handle both /files/ and /private/files/
                unique_urls.add(f"{ERP_BASE}{primary}")
        
        # Also check images array
        for img in p.get('images', []):
            if img:
                if img.startswith('http'):
                    unique_urls.add(img)
                elif img.startswith('/'):
                    unique_urls.add(f"{ERP_BASE}{img}")
    
    print(f"✅ Found {len(unique_urls)} unique image URLs")
    
    # Check which need downloading
    downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
    urls_to_download = [
        url for url in unique_urls
        if Path(urlparse(url).path).name not in downloaded_files
    ]
    
    print(f"📂 Already have: {len(unique_urls) - len(urls_to_download)}")
    print(f"⬇️  Need to download: {len(urls_to_download)}")
    
    # Download
    if urls_to_download:
        print(f"\n🔧 Downloading remaining images...")
        
        downloaded = 0
        failed = 0
        failed_urls = []
        
        async with httpx.AsyncClient() as session:
            batch_size = 50
            semaphore = asyncio.Semaphore(30)
            
            for i in range(0, len(urls_to_download), batch_size):
                batch = urls_to_download[i:i + batch_size]
                
                async def download_with_limit(url):
                    async with semaphore:
                        return await download_image(session, url)
                
                results = await asyncio.gather(*[download_with_limit(url) for url in batch])
                
                for url, result in zip(batch, results):
                    success, status, filename = result
                    if success:
                        downloaded += 1
                    else:
                        failed += 1
                        failed_urls.append((url, status))
                
                progress = min(i + batch_size, len(urls_to_download))
                print(f"   {progress} / {len(urls_to_download)} ({progress/len(urls_to_download)*100:.0f}%)")
        
        print(f"\n✅ Downloaded: {downloaded}")
        print(f"⚠️  Failed: {failed}")
        
        if failed_urls[:5]:
            print(f"\n📝 Sample failures:")
            for url, status in failed_urls[:5]:
                print(f"   {status}: {url[:80]}")
    
    # Update database
    print(f"\n🔧 Updating database for all {len(remaining)} products...")
    
    # Refresh downloaded files
    downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
    
    bulk_ops = []
    updated_count = 0
    
    for product in remaining:
        updates = {}
        
        # Update primary_image
        primary = product.get('primary_image', '')
        if primary:
            # Get filename
            if primary.startswith('http'):
                filename = Path(urlparse(primary).path).name
            elif primary.startswith('/'):
                filename = Path(primary).name
            else:
                continue
            
            if filename in downloaded_files:
                updates['primary_image'] = f"/product-images/{filename}"
                updates['display_image'] = f"/product-images/{filename}"
                updated_count += 1
        
        # Update images array
        images = product.get('images', [])
        if images:
            new_images = []
            for img in images:
                if not img:
                    continue
                
                # Get filename
                if img.startswith('http'):
                    filename = Path(urlparse(img).path).name
                elif img.startswith('/'):
                    filename = Path(img).name
                else:
                    new_images.append(img)
                    continue
                
                if filename in downloaded_files:
                    new_images.append(f"/product-images/{filename}")
                else:
                    new_images.append(img)
            
            if new_images != images:
                updates['images'] = new_images
        
        if updates:
            updates['updated_at'] = datetime.now(timezone.utc)
            bulk_ops.append(UpdateOne(
                {'product_id': product['product_id']},
                {'$set': updates}
            ))
    
    if bulk_ops:
        print(f"   Prepared {len(bulk_ops)} updates")
        result = db.products.bulk_write(bulk_ops, ordered=False)
        print(f"   ✅ Updated {result.modified_count} products")
    
    # Final verification
    print(f"\n📊 FINAL STATS:")
    
    total_products = db.products.count_documents({'is_accessory': {'$ne': True}})
    
    with_local = db.products.count_documents({
        'is_accessory': {'$ne': True},
        'primary_image': {'$regex': '^/product-images/', '$options': 'i'}
    })
    
    still_remote = total_products - with_local
    
    local_images = sum(1 for f in IMAGE_DIR.iterdir() if f.is_file())
    
    print(f"   Total products: {total_products:,}")
    print(f"   Local images on disk: {local_images:,}")
    print(f"   Products using local images: {with_local:,} ({with_local/total_products*100:.2f}%)")
    print(f"   Still remote: {still_remote:,} ({still_remote/total_products*100:.2f}%)")
    
    if still_remote == 0:
        print(f"\n🎉 100% LOCAL HOSTING ACHIEVED!")
    
    print("\n" + "=" * 100)
    print("MIGRATION COMPLETE")
    print("=" * 100)

if __name__ == '__main__':
    asyncio.run(main())
