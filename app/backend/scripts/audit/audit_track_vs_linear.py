#!/usr/bin/env python3
"""
Audit Track Mounted products - separate track spotlights from linear systems
"""

import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("TRACK MOUNTED PRODUCTS AUDIT - SPOTLIGHTS vs LINEAR SYSTEMS")
print("=" * 100)

# Get all track-mounted products
track_products = list(db.products.find(
    {"mounting_type_slug": "track-mounted"},
    {"product_id": 1, "base_code": 1, "name": 1, "category": 1, "mounting_type": 1, "_id": 0}
).limit(100))

print(f"\n📊 TOTAL TRACK-MOUNTED PRODUCTS: {len(track_products)}")

# Categorize
track_spotlights = []  # Actual track-mounted spotlights
linear_systems = []    # Linear lights (not track mounted)
other_track = []       # Need manual review

for product in track_products:
    name = product.get('name', '').upper()
    category = product.get('category', '').upper()
    base_code = product.get('base_code', '')
    
    # Identify linear systems
    if any(keyword in name for keyword in ['LINEAR', 'LINE ', 'STRIP', 'PROFILE', 'BATTEN', 'DILKON']):
        linear_systems.append(product)
    # Identify track spotlights
    elif any(keyword in name for keyword in ['SPOT', 'TRACK HEAD', 'TRACK LIGHT']) or any(keyword in category for keyword in ['SPOT', 'TRACK']):
        track_spotlights.append(product)
    # Others need review
    else:
        other_track.append(product)

print(f"\n💡 ACTUAL TRACK SPOTLIGHTS (correct): {len(track_spotlights)}")
print(f"📏 LINEAR SYSTEMS (wrong - should be Floor/Wall Mounted): {len(linear_systems)}")
print(f"❓ OTHER (need review): {len(other_track)}")

# Show linear systems that should be moved
print(f"\n{'='*100}")
print("📏 LINEAR SYSTEMS INCORRECTLY IN 'TRACK MOUNTED'")
print(f"{'='*100}")
print("These should be 'Floor Mounted', 'Wall Mounted', or have their own mounting type\n")

for item in linear_systems[:30]:
    print(f"  {item.get('base_code', 'N/A'):15} | {item.get('name', '')[:70]}")
    print(f"    Category: {item.get('category', 'N/A')}")

if len(linear_systems) > 30:
    print(f"\n  ... and {len(linear_systems) - 30} more linear systems")

# Show actual track spotlights (should remain)
print(f"\n{'='*100}")
print("💡 ACTUAL TRACK SPOTLIGHTS (CORRECT - SHOULD REMAIN)")
print(f"{'='*100}")

for item in track_spotlights[:20]:
    print(f"  {item.get('base_code', 'N/A'):15} | {item.get('name', '')[:70]}")

# Check specific product types
print(f"\n{'='*100}")
print("PRODUCT TYPE ANALYSIS")
print(f"{'='*100}")

# Count by base code prefix
dilkon_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "base_code": {"$regex": "^DILKON", "$options": "i"}
})

lb_spot_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "name": {"$regex": "SPOT", "$options": "i"}
})

linear_keyword_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "name": {"$regex": "LINEAR|LINE |BATTEN", "$options": "i"}
})

print(f"\n  DILKON (linear systems): {dilkon_count} products")
print(f"  Products with 'SPOT' in name: {lb_spot_count} products")
print(f"  Products with 'LINEAR/LINE/BATTEN': {linear_keyword_count} products")

print(f"\n{'='*100}")
print("RECOMMENDATION")
print(f"{'='*100}")

print(f"""
✅ KEEP IN 'TRACK MOUNTED': {len(track_spotlights)} track spotlight heads

🔧 MOVE TO 'FLOOR MOUNTED': {len([p for p in linear_systems if 'FLOOR' in p.get('name', '').upper()])} floor-mounted linear systems

🔧 MOVE TO 'WALL MOUNTED': {len([p for p in linear_systems if 'WALL' in p.get('name', '').upper()])} wall-mounted linear systems

🔧 MOVE TO 'LINEAR SYSTEM': {len(linear_systems)} linear lighting systems (create new category)

ESTIMATED CLEANUP: {len(linear_systems)} products need mounting type correction
""")
