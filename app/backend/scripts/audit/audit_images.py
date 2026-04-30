#!/usr/bin/env python3
"""
Audit ERP image URLs and test accessibility
"""

import os
import asyncio
import httpx
from pymongo import MongoClient
from collections import defaultdict

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

async def test_image_url(url):
    """Test if image URL is accessible"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as http_client:
            response = await http_client.head(url)
            return response.status_code == 200
    except:
        return False

async def main():
    print("=" * 100)
    print("ERP IMAGE ACCESSIBILITY AUDIT")
    print("=" * 100)
    
    # Get unique image URLs
    all_images = set()
    products = db.products.find({
        'is_accessory': {'$ne': True},
        'primary_image': {'$exists': True, '$ne': None, '$ne': ''}
    }, {
        'primary_image': 1
    })
    
    for p in products:
        img = p.get('primary_image', '')
        if img:
            all_images.add(img)
    
    print(f"\n📊 Found {len(all_images):,} unique image URLs")
    
    # Check patterns
    erp_images = [img for img in all_images if 'erp.ihgind.com' in img]
    local_images = [img for img in all_images if not img.startswith('http')]
    other_images = [img for img in all_images if img not in erp_images and img not in local_images]
    
    print(f"\n📋 Image Source Breakdown:")
    print(f"   - ERP (erp.ihgind.com): {len(erp_images):,} images")
    print(f"   - Local/relative paths: {len(local_images):,} images")
    print(f"   - Other sources: {len(other_images):,} images")
    
    # Test sample ERP images
    print(f"\n🔍 Testing accessibility of 10 sample ERP images...")
    sample_erp = list(erp_images)[:10]
    
    results = await asyncio.gather(*[test_image_url(url) for url in sample_erp])
    
    accessible = sum(results)
    print(f"   Accessible: {accessible}/10")
    
    # Show samples
    print(f"\n📝 Sample ERP URLs:")
    for i, url in enumerate(sample_erp[:5], 1):
        status = "✅" if results[i-1] else "❌"
        print(f"   {status} {url}")
    
    print("\n" + "=" * 100)
    print("AUDIT COMPLETE")
    print("=" * 100)
    
    return len(erp_images), len(all_images)

if __name__ == '__main__':
    erp_count, total_count = asyncio.run(main())
    
    print(f"\n🎯 RECOMMENDATION:")
    print(f"   - Download {erp_count:,} ERP images to /app/frontend/public/product-images/")
    print(f"   - Update database to use local paths: /product-images/{{filename}}")
    print(f"   - This will solve CORS issues and improve load times")
