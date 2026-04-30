#!/usr/bin/env python3
"""
Step 1: Fetch all unique categories and applications across all collections
"""

import os
import requests
import json

backend_url = os.popen("grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d '=' -f2").read().strip()

collections = [
    'lumi-indoor', 'lumi-outdoor', 'lumi-deco', 'lumi-arc', 
    'lumi-ville', 'lumi-brick', 'lumi-pro', 'lumi-sys',
    'lumi-tronix', 'lumi-flex', 'lumi-retro', 'lumi-solar'
]

all_categories = {}
all_applications = {}

print("=" * 60)
print("FETCHING ALL CATEGORIES & APPLICATIONS")
print("=" * 60)

for collection in collections:
    print(f"\n📦 Fetching: {collection}")
    try:
        response = requests.get(f"{backend_url}/api/product-collections/{collection}", timeout=10)
        data = response.json()
        
        # Categories
        if 'categories' in data:
            for cat in data['categories']:
                slug = cat.get('slug')
                name = cat.get('name')
                if slug and slug not in all_categories:
                    all_categories[slug] = name
                    print(f"   + Category: {name} ({slug})")
        
        # Applications
        if 'applications' in data:
            for app in data['applications']:
                slug = app.get('slug')
                name = app.get('name')
                if slug and slug not in all_applications:
                    all_applications[slug] = name
                    print(f"   + Application: {name} ({slug})")
                    
    except Exception as e:
        print(f"   ⚠️ Error: {e}")

print("\n" + "=" * 60)
print(f"UNIQUE CATEGORIES: {len(all_categories)}")
print(f"UNIQUE APPLICATIONS: {len(all_applications)}")
print("=" * 60)

# Save to JSON
output = {
    'categories': all_categories,
    'applications': all_applications
}

with open('/tmp/all_categories_applications.json', 'w') as f:
    json.dump(output, f, indent=2)

print("\n✅ Saved to: /tmp/all_categories_applications.json")
print(f"\n📊 SUMMARY:")
print(f"   Categories: {len(all_categories)}")
print(f"   Applications: {len(all_applications)}")
print(f"   Total images needed: {len(all_categories) + len(all_applications)}")
