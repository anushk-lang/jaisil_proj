#!/usr/bin/env python3
"""
Continue downloading remaining ERP images
"""

import os
import asyncio
import httpx
from pymongo import MongoClient
from pathlib import Path
from urllib.parse import urlparse

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')

async def download_image(session, url):
    """Download single image"""
    try:
        filename = Path(urlparse(url).path).name
        dest_path = IMAGE_DIR / filename
        
        if dest_path.exists():
            return True, "EXISTS"
        
        response = await session.get(url, timeout=10.0)
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            return True, "DOWNLOADED"
        return False, f"HTTP_{response.status_code}"
    except Exception as e:
        return False, type(e).__name__

async def main():
    print("CONTINUE ERP IMAGE DOWNLOAD")
    print("=" * 70)
    
    # Get all unique ERP URLs still in database
    all_erp_urls = set()
    products = db.products.find({
        'primary_image': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}
    }, {'primary_image': 1, 'images': 1})
    
    for p in products:
        primary = p.get('primary_image', '')
        if primary:
            all_erp_urls.add(primary)
        for img in p.get('images', []):
            if img and 'erp.ihgind.com' in img:
                all_erp_urls.add(img)
    
    all_urls = list(all_erp_urls)
    print(f"📊 Found {len(all_urls):,} unique ERP URLs")
    
    # Check which are already downloaded
    downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
    urls_to_download = [
        url for url in all_urls
        if Path(urlparse(url).path).name not in downloaded_files
    ]
    
    print(f"✅ Already have: {len(all_urls) - len(urls_to_download):,}")
    print(f"⬇️  Need to download: {len(urls_to_download):,}")
    
    if not urls_to_download:
        print("✅ All images already downloaded!")
        return
    
    # Download
    downloaded = 0
    failed = 0
    
    async with httpx.AsyncClient() as session:
        batch_size = 100
        semaphore = asyncio.Semaphore(50)
        
        for i in range(0, len(urls_to_download), batch_size):
            batch = urls_to_download[i:i + batch_size]
            
            async def download_with_limit(url):
                async with semaphore:
                    return await download_image(session, url)
            
            results = await asyncio.gather(*[download_with_limit(url) for url in batch])
            
            for success, status in results:
                if success:
                    downloaded += 1
                else:
                    failed += 1
            
            progress = min(i + batch_size, len(urls_to_download))
            print(f"  {progress:,} / {len(urls_to_download):,} ({progress/len(urls_to_download)*100:.0f}%)")
    
    print(f"\n✅ Downloaded: {downloaded:,}")
    print(f"⚠️  Failed: {failed:,}")
    print("=" * 70)

if __name__ == '__main__':
    asyncio.run(main())
