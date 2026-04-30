#!/usr/bin/env python3
"""
Fix linear systems incorrectly categorized as track-mounted
Move them to appropriate mounting type
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("SEPARATING LINEAR SYSTEMS FROM TRACK-MOUNTED")
print("=" * 100)

# Find all products with category='LINEAR SYSTEM' in track-mounted
linear_in_track = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "LINEAR", "$options": "i"}
})

print(f"\n🔧 Found {linear_in_track} LINEAR SYSTEM products in track-mounted")

# Show samples before updating
print("\n📏 SAMPLE LINEAR SYSTEMS TO BE MOVED:")
samples = list(db.products.find(
    {
        "mounting_type_slug": "track-mounted",
        "category": {"$regex": "LINEAR", "$options": "i"}
    },
    {"base_code": 1, "name": 1, "category": 1, "mounting_type": 1, "_id": 0}
).limit(10))

for prod in samples:
    print(f"  - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:60]}")
    print(f"    Current mounting: {prod.get('mounting_type')}")

# Update to 'Linear System' mounting type
print(f"\n{'='*100}")
print("UPDATING LINEAR SYSTEMS")
print(f"{'='*100}")

result = db.products.update_many(
    {
        "mounting_type_slug": "track-mounted",
        "category": {"$regex": "LINEAR", "$options": "i"}
    },
    {
        "$set": {
            "mounting_type": "Linear System",
            "mounting_type_slug": "linear-system",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"✓ Updated {result.modified_count} products to mounting_type='Linear System'")

# Also check for products with LINEAR in name but not in category
linear_by_name = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "name": {"$regex": "LINEAR|LINE |BATTEN|DILKON|QUEBEC|GLENORA", "$options": "i"}
})

if linear_by_name > 0:
    print(f"\n🔧 Found {linear_by_name} additional products with LINEAR keywords in name")
    
    samples = list(db.products.find(
        {
            "mounting_type_slug": "track-mounted",
            "name": {"$regex": "LINEAR|LINE |BATTEN|DILKON|QUEBEC|GLENORA", "$options": "i"}
        },
        {"base_code": 1, "name": 1, "category": 1, "_id": 0}
    ).limit(10))
    
    print("\nSamples:")
    for prod in samples:
        print(f"  - {prod.get('base_code')}: {prod.get('name')[:60]}")
        print(f"    Category: {prod.get('category')}")
    
    # Update these as well
    result2 = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "name": {"$regex": "LINEAR|BATTEN|DILKON|QUEBEC|GLENORA|SCOTIA|IRISH", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Linear System",
                "mounting_type_slug": "linear-system",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    
    print(f"✓ Updated {result2.modified_count} additional products")

# Verification
print(f"\n{'='*100}")
print("VERIFICATION")
print(f"{'='*100}")

track_count_after = db.products.count_documents({"mounting_type_slug": "track-mounted"})
linear_count_after = db.products.count_documents({"mounting_type_slug": "linear-system"})

print(f"\n📊 AFTER CLEANUP:")
print(f"   Track Mounted: {track_count_after} products (should be ONLY spotlights)")
print(f"   Linear System: {linear_count_after} products (linear lights)")

# Check for LINEAR in track-mounted after cleanup
linear_still_in_track = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "name": {"$regex": "LINEAR|DILKON|QUEBEC|GLENORA", "$options": "i"}
})

if linear_still_in_track == 0:
    print(f"\n✅ SUCCESS: No linear systems in track-mounted")
else:
    print(f"\n⚠️ WARNING: {linear_still_in_track} linear products still in track-mounted")

# Show sample track-mounted after cleanup
print(f"\n💡 SAMPLE TRACK-MOUNTED AFTER CLEANUP (should be spotlights only):")
track_samples = db.products.find(
    {"mounting_type_slug": "track-mounted"},
    {"base_code": 1, "name": 1, "_id": 0}
).limit(15)

for prod in track_samples:
    name = prod.get('name', '')
    if any(kw in name.upper() for kw in ['LINEAR', 'DILKON', 'BATTEN']):
        print(f"  ❌ {prod.get('base_code', 'N/A')}: {name[:60]}")
    elif 'SPOT' in name.upper() or 'TRACK' in name.upper():
        print(f"  ✓ {prod.get('base_code', 'N/A')}: {name[:60]}")
    else:
        print(f"  ? {prod.get('base_code', 'N/A')}: {name[:60]}")

print(f"\n✅ LINEAR SYSTEM SEPARATION COMPLETE")
