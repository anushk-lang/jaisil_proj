#!/usr/bin/env python3
"""
Audit and fix the remaining 241 products with remote image paths
"""

import os
from pymongo import MongoClient
from pathlib import Path

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')

print("=" * 100)
print("AUDIT: REMAINING PRODUCTS WITH REMOTE IMAGES")
print("=" * 100)

# Get products NOT using local images
remaining_products = list(db.products.find({
    'is_accessory': {'$ne': True},
    'primary_image': {'$not': {'$regex': '^/product-images/', '$options': 'i'}}
}, {
    'product_id': 1,
    'name': 1,
    'primary_image': 1,
    'images': 1,
    'collection_slug': 1
}))

print(f"\n📊 Found {len(remaining_products)} products not using local images")

# Categorize by image path type
erp_full = []
relative_paths = []
other_paths = []
no_image = []

for p in remaining_products:
    primary = p.get('primary_image', '')
    
    if not primary:
        no_image.append(p)
    elif 'erp.ihgind.com' in primary:
        erp_full.append(p)
    elif primary.startswith('/files/'):
        relative_paths.append(p)
    else:
        other_paths.append(p)

print(f"\n📋 Breakdown:")
print(f"   - Full ERP URLs (https://erp...): {len(erp_full)}")
print(f"   - Relative paths (/files/...): {len(relative_paths)}")
print(f"   - Other paths: {len(other_paths)}")
print(f"   - No image: {len(no_image)}")

# Collect unique image URLs to download
unique_urls = set()

for p in erp_full:
    img = p.get('primary_image', '')
    if img:
        unique_urls.add(img)
    for img_url in p.get('images', []):
        if img_url and 'erp.ihgind.com' in img_url:
            unique_urls.add(img_url)

for p in relative_paths:
    img = p.get('primary_image', '')
    if img and img.startswith('/files/'):
        full_url = f"https://erp.ihgind.com{img}"
        unique_urls.add(full_url)
    for img_url in p.get('images', []):
        if img_url and img_url.startswith('/files/'):
            unique_urls.add(f"https://erp.ihgind.com{img_url}")

# Check which are already downloaded
downloaded_files = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
from urllib.parse import urlparse

urls_to_download = []
for url in unique_urls:
    filename = Path(urlparse(url).path).name
    if filename not in downloaded_files:
        urls_to_download.append(url)

print(f"\n🎯 Unique images needed:")
print(f"   - Total unique URLs: {len(unique_urls)}")
print(f"   - Already downloaded: {len(unique_urls) - len(urls_to_download)}")
print(f"   - Need to download: {len(urls_to_download)}")

# Show samples
if erp_full:
    print(f"\n📝 Sample ERP URLs (first 5):")
    for p in erp_full[:5]:
        print(f"   {p['name'][:60]}")
        print(f"   {p.get('primary_image', '')[:70]}")

if relative_paths:
    print(f"\n📝 Sample relative paths (first 5):")
    for p in relative_paths[:5]:
        print(f"   {p['name'][:60]}")
        print(f"   {p.get('primary_image', '')}")

if other_paths:
    print(f"\n📝 Other paths (first 5):")
    for p in other_paths[:5]:
        print(f"   {p['name'][:60]}")
        print(f"   {p.get('primary_image', '')}")

print("\n" + "=" * 100)
print("AUDIT COMPLETE")
print("=" * 100)
