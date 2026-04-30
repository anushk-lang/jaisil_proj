#!/usr/bin/env python3
"""
Deep audit of remaining track-mounted products
Identify what should ACTUALLY be in track-mounted
"""

import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("DEEP AUDIT: WHAT SHOULD BE IN 'TRACK MOUNTED'?")
print("=" * 100)

# Get all track-mounted products
all_track = list(db.products.find(
    {"mounting_type_slug": "track-mounted"},
    {"product_id": 1, "base_code": 1, "name": 1, "category": 1, "mounting_type": 1, "_id": 0}
))

print(f"\n📊 TOTAL TRACK-MOUNTED PRODUCTS: {len(all_track)}")

# Analyze by category
from collections import Counter

categories = Counter()
for prod in all_track:
    cat = prod.get('category', 'NO CATEGORY').upper()
    categories[cat] += 1

print(f"\n📊 CATEGORIES IN TRACK-MOUNTED:")
print(f"{'='*100}")

for category, count in categories.most_common(20):
    # Identify if category belongs in track-mounted
    if any(kw in category for kw in ['SPOT', 'TRACK']):
        status = "✓ CORRECT"
    elif any(kw in category for kw in ['LINEAR', 'STRIP', 'PANEL', 'DOWNLIGHT', 'HIGH BAY', 'FLOOD']):
        status = "❌ WRONG"
    else:
        status = "❓ REVIEW"
    
    print(f"  {status:12} {category:40} : {count:5} products")

# Identify products that should NOT be in track-mounted
wrong_categories = [
    'DOWNLIGHT', 'HIGH BAY', 'FLOOD LIGHT', 'PANEL LIGHT', 'STRIP LIGHT',
    'WALL LIGHT', 'BOLLARD', 'PENDANT', 'CEILING LIGHT', 'BULKHEAD'
]

print(f"\n{'='*100}")
print("PRODUCTS TO REMOVE FROM TRACK-MOUNTED")
print(f"{'='*100}")

for wrong_cat in wrong_categories:
    count = db.products.count_documents({
        "mounting_type_slug": "track-mounted",
        "category": {"$regex": wrong_cat, "$options": "i"}
    })
    
    if count > 0:
        print(f"\n  {wrong_cat}: {count} products")
        
        # Show samples
        samples = list(db.products.find(
            {
                "mounting_type_slug": "track-mounted",
                "category": {"$regex": wrong_cat, "$options": "i"}
            },
            {"base_code": 1, "name": 1, "mounting_type": 1, "_id": 0}
        ).limit(3))
        
        for prod in samples:
            print(f"    - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:50]}")
            print(f"      Mounting: {prod.get('mounting_type')}")

# Count legitimate track spotlights
track_spots = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "SPOT|TRACK", "$options": "i"}
})

print(f"\n{'='*100}")
print("SUMMARY")
print(f"{'='*100}")

print(f"""
✅ LEGITIMATE TRACK SPOTLIGHTS: {track_spots} products
   (Categories: SPOT LIGHT, TRACK LIGHT)

❌ PRODUCTS THAT SHOULD BE REMOVED: {len(all_track) - track_spots} products
   (Wrong categories in track-mounted)

RECOMMENDATION:
- Keep only products with category containing 'SPOT' or 'TRACK LIGHT' in track-mounted
- Move all others to their respective mounting types based on category
""")
