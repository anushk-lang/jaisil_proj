"""
Audit all collections and find missing mounting type images
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
backend_url = os.getenv('REACT_APP_BACKEND_URL') or 'http://localhost:8001'

collections = [
    'lumi-indoor', 'lumi-outdoor', 'lumi-retro', 'lumi-flex', 
    'lumi-tronix', 'lumi-deco', 'lumi-arc', 'lumi-sys', 
    'lumi-ville', 'lumi-brick', 'lumi-solar'
]

existing_images = set()
for f in os.listdir('/app/frontend/public/images/mounting-types'):
    if f.endswith('.png'):
        slug = f.replace('mounting-', '').replace('.png', '')
        existing_images.add(slug)

print(f"Existing images: {len(existing_images)}")
print(f"Images: {sorted(existing_images)}\n")

all_mounting_types = set()
missing_images = set()

for collection_slug in collections:
    try:
        response = requests.get(f"{backend_url}/api/product-collections/{collection_slug}")
        if response.ok:
            data = response.json()
            mounting_types = data.get('mounting_types', [])
            
            if mounting_types:
                print(f"\n{collection_slug.upper()}: {len(mounting_types)} mounting types")
                for mt in mounting_types:
                    slug = mt['slug']
                    all_mounting_types.add(slug)
                    if slug not in existing_images:
                        missing_images.add(slug)
                        print(f"  ✗ MISSING: {slug} ({mt['name']})")
                    else:
                        print(f"  ✓ {slug}")
    except Exception as e:
        print(f"Error checking {collection_slug}: {e}")

print(f"\n\nSUMMARY:")
print(f"Total unique mounting types across all collections: {len(all_mounting_types)}")
print(f"Existing images: {len(existing_images)}")
print(f"Missing images: {len(missing_images)}")
if missing_images:
    print(f"\nMissing: {sorted(missing_images)}")
