"""
Download all product images from external URLs and store locally
This script fetches images from erp.ihgind.com and saves them to /app/backend/static/product-images/
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
import httpx
from pathlib import Path

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
IMAGE_DIR = Path('/app/backend/static/product-images')
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

async def download_and_update_images():
    """Download images and update database with local paths"""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client.lumibright
    
    # Get all products with external image URLs
    products = await db.products.find({
        'image_url': {'$regex': '^https://erp.ihgind.com'}
    }).to_list(None)
    
    print(f"Found {len(products)} products with external image URLs")
    
    downloaded = 0
    failed = 0
    
    async with httpx.AsyncClient(timeout=30.0) as http_client:
        for product in products:
            try:
                external_url = product.get('image_url')
                if not external_url:
                    continue
                
                # Extract filename from URL
                filename = external_url.split('/')[-1]
                local_path = IMAGE_DIR / filename
                
                # Skip if already downloaded
                if local_path.exists():
                    # Update database with local path
                    await db.products.update_one(
                        {'_id': product['_id']},
                        {'$set': {'image_url': f'/files/product-images/{filename}'}}
                    )
                    continue
                
                # Download image
                response = await http_client.get(external_url)
                if response.status_code == 200:
                    # Save to local file
                    local_path.write_bytes(response.content)
                    
                    # Update database with local path
                    await db.products.update_one(
                        {'_id': product['_id']},
                        {'$set': {'image_url': f'/files/product-images/{filename}'}}
                    )
                    
                    downloaded += 1
                    if downloaded % 50 == 0:
                        print(f"Downloaded {downloaded} images...")
                else:
                    print(f"Failed to download {filename}: HTTP {response.status_code}")
                    failed += 1
                    
            except Exception as e:
                print(f"Error processing {product.get('sku', 'unknown')}: {e}")
                failed += 1
                continue
    
    print(f"\nCompleted!")
    print(f"Downloaded: {downloaded}")
    print(f"Failed: {failed}")
    
    client.close()

if __name__ == '__main__':
    asyncio.run(download_and_update_images())
