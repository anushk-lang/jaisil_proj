#!/usr/bin/env python3
"""
Robust image downloader with resume capability and progress tracking
"""

import os
import asyncio
import httpx
from pymongo import MongoClient
from pathlib import Path
from urllib.parse import urlparse
import json

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

PROGRESS_FILE = Path('/tmp/image_download_progress.json')

async def download_image(session, url):
    """Download single image"""
    try:
        filename = Path(urlparse(url).path).name
        dest_path = IMAGE_DIR / filename
        
        if dest_path.exists():
            return url, "EXISTS", filename
        
        response = await session.get(url, timeout=10.0)
        if response.status_code == 200:
            dest_path.write_bytes(response.content)
            return url, "DOWNLOADED", filename
        else:
            return url, f"HTTP_{response.status_code}", filename
    except Exception as e:
        return url, f"FAILED_{type(e).__name__}", Path(urlparse(url).path).name

async def main():
    print("=" * 100)
    print("ROBUST IMAGE DOWNLOADER")
    print("=" * 100)
    
    # Get all unique ERP image URLs
    print("\n🔍 Collecting ERP image URLs...")
    all_erp_urls = set()
    
    products = db.products.find({
        'primary_image': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}
    }, {
        'primary_image': 1,
        'images': 1
    })
    
    for p in products:
        primary = p.get('primary_image', '')
        if primary and 'erp.ihgind.com' in primary:
            all_erp_urls.add(primary)
        
        for img in p.get('images', []):
            if img and 'erp.ihgind.com' in img:
                all_erp_urls.add(img)
    
    all_urls = list(all_erp_urls)
    print(f"✅ Found {len(all_urls):,} unique ERP images")
    
    # Load progress if exists
    downloaded_urls = set()
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE) as f:
            progress_data = json.load(f)
            downloaded_urls = set(progress_data.get('completed', []))
        print(f"📂 Resuming: {len(downloaded_urls)} already processed")
    
    # Filter out already downloaded
    urls_to_download = [url for url in all_urls if url not in downloaded_urls]
    
    if not urls_to_download:
        print("✅ All images already downloaded!")
        return
    
    print(f"⬇️  Need to download: {len(urls_to_download):,} images")
    
    # Download with concurrency limit
    print(f"\n🔧 Starting download (50 concurrent)...")
    
    downloaded = 0
    existed = 0
    failed = 0
    failed_urls = []
    
    async with httpx.AsyncClient() as session:
        # Process in batches with concurrency
        batch_size = 100
        concurrent_limit = 50
        
        for i in range(0, len(urls_to_download), batch_size):
            batch = urls_to_download[i:i + batch_size]
            
            # Process batch with semaphore for concurrency control
            semaphore = asyncio.Semaphore(concurrent_limit)
            
            async def download_with_limit(url):
                async with semaphore:
                    return await download_image(session, url)
            
            results = await asyncio.gather(*[download_with_limit(url) for url in batch])
            
            for url, status, filename in results:
                if status == "DOWNLOADED":
                    downloaded += 1
                    downloaded_urls.add(url)
                elif status == "EXISTS":
                    existed += 1
                    downloaded_urls.add(url)
                else:
                    failed += 1
                    failed_urls.append((url, status))
            
            # Save progress
            with open(PROGRESS_FILE, 'w') as f:
                json.dump({
                    'completed': list(downloaded_urls),
                    'failed': failed_urls[:100]  # Save first 100 failures
                }, f)
            
            progress = min(i + batch_size, len(urls_to_download))
            print(f"   Progress: {progress + len(downloaded_urls):,} / {len(all_urls):,} ({(progress + len(downloaded_urls))/len(all_urls)*100:.1f}%)")
    
    print(f"\n📊 Download Results:")
    print(f"   - Downloaded: {downloaded:,}")
    print(f"   - Already existed: {existed:,}")
    print(f"   - Failed: {failed:,}")
    
    if failed_urls[:10]:
        print(f"\n⚠️  Sample failures:")
        for url, status in failed_urls[:5]:
            print(f"   {status}: {url[:70]}")
    
    print("\n✅ IMAGE DOWNLOAD COMPLETE")
    print("=" * 100)

if __name__ == '__main__':
    asyncio.run(main())
