#!/usr/bin/env python3
"""
Audit track-mounted products to identify magnetic lights
"""

import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("TRACK MOUNTED vs MAGNETIC MOUNTING TYPE AUDIT")
print("=" * 100)

# Get all track-mounted products
track_mounted = list(db.products.find(
    {"mounting_type": {"$regex": "track", "$options": "i"}},
    {"product_id": 1, "base_code": 1, "name": 1, "mounting_type": 1, "category": 1, "_id": 0}
).limit(50))

print(f"\n📊 PRODUCTS WITH 'TRACK' IN MOUNTING TYPE: {len(track_mounted)}")

# Separate magnetic from actual track lights
magnetic_items = []
track_heads = []
other_track = []

for product in track_mounted:
    name = product.get('name', '').upper()
    mounting = product.get('mounting_type', '').upper()
    
    if 'MAGNETIC' in name or 'MAGNET' in mounting:
        magnetic_items.append(product)
    elif 'TRACK HEAD' in name or 'TRACK LIGHT' in name or 'TRACK SPOT' in name:
        track_heads.append(product)
    else:
        other_track.append(product)

print(f"\n🧲 MAGNETIC ITEMS (should be separate): {len(magnetic_items)}")
print(f"💡 TRACK HEADS/LIGHTS (correct): {len(track_heads)}")
print(f"❓ OTHER TRACK ITEMS: {len(other_track)}")

# Show magnetic items
print(f"\n{'='*100}")
print("🧲 MAGNETIC ITEMS INCORRECTLY IN 'TRACK MOUNTED'")
print(f"{'='*100}")

for item in magnetic_items[:20]:
    print(f"  {item.get('base_code', 'N/A'):15} | {item.get('name', '')[:70]}")
    print(f"    Mounting: {item.get('mounting_type', 'N/A')}")

if len(magnetic_items) > 20:
    print(f"  ... and {len(magnetic_items) - 20} more magnetic items")

# Count total magnetic items in database (any mounting type)
total_magnetic = db.products.count_documents({
    "$or": [
        {"name": {"$regex": "magnetic", "$options": "i"}},
        {"mounting_type": {"$regex": "magnetic", "$options": "i"}},
        {"base_code": {"$regex": "^(LBTMGA|LBMGA|MG)", "$options": "i"}}
    ]
})

print(f"\n📊 TOTAL MAGNETIC ITEMS IN DATABASE: {total_magnetic}")

# Show track heads (should remain in track-mounted)
print(f"\n{'='*100}")
print("💡 ACTUAL TRACK LIGHT HEADS (CORRECT)")
print(f"{'='*100}")

for item in track_heads[:10]:
    print(f"  {item.get('base_code', 'N/A'):15} | {item.get('name', '')[:70]}")

print(f"\n✅ {len(track_heads)} items should remain in 'Track Mounted'")
print(f"🔧 {len(magnetic_items)} items should be moved to 'Magnetic' mounting type")
