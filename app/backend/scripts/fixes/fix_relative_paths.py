#!/usr/bin/env python3
"""
Download images from relative /files/ paths and update database
"""

import os
import asyncio
import httpx
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone
from pathlib import Path

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')
ERP_BASE = "https://erp.ihgind.com"

async def download_image(session, url, filename):
    """Download image from full URL"""
    try:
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
    print("DOWNLOAD AND FIX RELATIVE PATH IMAGES")
    print("=" * 100)
    
    # Get all products with relative /files/ paths
    products_with_relative = list(db.products.find({
        'is_accessory': {'$ne': True},
        'primary_image': {'$regex': '^/files/'}
    }, {
        'product_id': 1,
        'name': 1,
        'primary_image': 1,
        'images': 1
    }).limit(20000))  # Process first 20k
    
    print(f"\n📊 Found {len(products_with_relative):,} products with relative paths")
    
    # Collect unique image filenames
    unique_images = {}  # filename -> full_url
    for p in products_with_relative:
        primary = p.get('primary_image', '')
        if primary and primary.startswith('/files/'):
            filename = Path(primary).name
            full_url = f"{ERP_BASE}{primary}"
            unique_images[filename] = full_url
        
        for img in p.get('images', []):
            if img and img.startswith('/files/'):
                filename = Path(img).name
                full_url = f"{ERP_BASE}{img}"
                unique_images[filename] = full_url
    
    print(f"✅ Found {len(unique_images):,} unique images to download")
    
    # Check which are already downloaded
    downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
    to_download = {
        fname: url for fname, url in unique_images.items()
        if fname not in downloaded_files
    }
    
    print(f"📂 Already have: {len(unique_images) - len(to_download):,}")
    print(f"⬇️  Need to download: {len(to_download):,}")
    
    # Download
    if to_download:
        print(f"\n🔧 Downloading...")
        downloaded = 0
        failed = 0
        
        async with httpx.AsyncClient() as session:
            batch_size = 100
            semaphore = asyncio.Semaphore(50)
            items = list(to_download.items())
            
            for i in range(0, len(items), batch_size):
                batch = items[i:i + batch_size]
                
                async def download_with_limit(fname, url):
                    async with semaphore:
                        return await download_image(session, url, fname)
                
                results = await asyncio.gather(*[download_with_limit(f, u) for f, u in batch])
                
                for success, status, _ in results:
                    if success:
                        downloaded += 1
                    else:
                        failed += 1
                
                progress = min(i + batch_size, len(items))
                print(f"   {progress:,} / {len(items):,} ({progress/len(items)*100:.0f}%)")
        
        print(f"\n✅ Downloaded: {downloaded:,}")
        print(f"⚠️  Failed: {failed:,}")
    
    # Update database
    print(f"\n🔧 Updating database...")
    
    # Refresh downloaded files list
    downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
    
    bulk_ops = []
    for product in products_with_relative:
        updates = {}
        
        # Update primary_image
        primary = product.get('primary_image', '')
        if primary and primary.startswith('/files/'):
            filename = Path(primary).name
            if filename in downloaded_files:
                updates['primary_image'] = f"/product-images/{filename}"
                updates['display_image'] = f"/product-images/{filename}"
        
        # Update images array
        images = product.get('images', [])
        if images:
            new_images = []
            for img in images:
                if img and img.startswith('/files/'):
                    filename = Path(img).name
                    if filename in downloaded_files:
                        new_images.append(f"/product-images/{filename}")
                    else:
                        new_images.append(img)
                else:
                    new_images.append(img)
            updates['images'] = new_images
        
        if updates:
            updates['updated_at'] = datetime.now(timezone.utc)
            bulk_ops.append(UpdateOne(
                {'product_id': product['product_id']},
                {'$set': updates}
            ))
    
    if bulk_ops:
        # Execute in batches
        batch_size = 5000
        total_updated = 0
        
        for i in range(0, len(bulk_ops), batch_size):
            batch = bulk_ops[i:i + batch_size]
            result = db.products.bulk_write(batch, ordered=False)
            total_updated += result.modified_count
            print(f"   Batch {i//batch_size + 1}: Updated {result.modified_count:,}")
        
        print(f"\n✅ Total database updates: {total_updated:,}")
    
    print("\n" + "=" * 100)
    print("COMPLETE")
    print("=" * 100)

if __name__ == '__main__':
    asyncio.run(main())
