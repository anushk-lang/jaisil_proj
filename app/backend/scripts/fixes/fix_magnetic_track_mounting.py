#!/usr/bin/env python3
"""
Fix magnetic vs track mounting type confusion
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("MAGNETIC vs TRACK MOUNTING TYPE CLEANUP")
print("=" * 100)

# Step 1: Rename 'magnetic-track' to 'Magnetic'
print("\n🔧 STEP 1: Updating 'magnetic-track' to 'Magnetic'...")

magnetic_track_count = db.products.count_documents({"mounting_type": "magnetic-track"})
print(f"   Found {magnetic_track_count} products with mounting_type='magnetic-track'")

result = db.products.update_many(
    {"mounting_type": "magnetic-track"},
    {
        "$set": {
            "mounting_type": "Magnetic",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"   ✓ Updated {result.modified_count} products to mounting_type='Magnetic'")

# Step 2: Find products with track mounting types and check if they're actually magnetic
print(f"\n🔧 STEP 2: Checking for magnetic products in other track mounting types...")

# Products with "track" in mounting type but also "magnetic" in name
magnetic_in_track = list(db.products.find(
    {
        "mounting_type": {"$regex": "track", "$options": "i"},
        "name": {"$regex": "magnetic", "$options": "i"}
    },
    {"product_id": 1, "base_code": 1, "name": 1, "mounting_type": 1, "_id": 0}
))

print(f"   Found {len(magnetic_in_track)} products with 'track' mounting but 'magnetic' in name")

if magnetic_in_track:
    print("\n   Updating these to 'Magnetic'...")
    for prod in magnetic_in_track[:10]:
        print(f"     - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:50]}")
    
    result = db.products.update_many(
        {
            "mounting_type": {"$regex": "track", "$options": "i"},
            "name": {"$regex": "magnetic", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Magnetic",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Updated {result.modified_count} magnetic products")

# Step 3: Standardize 'track-spot' to 'Track Mounted'
print(f"\n🔧 STEP 3: Standardizing 'track-spot' to 'Track Mounted'...")

track_spot_count = db.products.count_documents({"mounting_type": "track-spot"})
print(f"   Found {track_spot_count} products with mounting_type='track-spot'")

result = db.products.update_many(
    {"mounting_type": "track-spot"},
    {
        "$set": {
            "mounting_type": "Track Mounted",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"   ✓ Updated {result.modified_count} products to mounting_type='Track Mounted'")

# Verification
print(f"\n{'='*100}")
print("VERIFICATION")
print(f"{'='*100}")

# Count after cleanup
magnetic_count = db.products.count_documents({"mounting_type": "Magnetic"})
track_count = db.products.count_documents({"mounting_type": "Track Mounted"})

print(f"\n📊 AFTER CLEANUP:")
print(f"   Magnetic: {magnetic_count} products")
print(f"   Track Mounted: {track_count} products")

# Verify no magnetic products in Track Mounted
magnetic_in_track_after = db.products.count_documents({
    "mounting_type": "Track Mounted",
    "name": {"$regex": "magnetic", "$options": "i"}
})

if magnetic_in_track_after == 0:
    print(f"\n✅ SUCCESS: No magnetic products in 'Track Mounted'")
else:
    print(f"\n⚠️ WARNING: Still {magnetic_in_track_after} magnetic products in 'Track Mounted'")

# Show sample Track Mounted products (should all be track lights)
print(f"\n💡 SAMPLE 'TRACK MOUNTED' PRODUCTS (should be track heads only):")
track_samples = db.products.find(
    {"mounting_type": "Track Mounted"},
    {"base_code": 1, "name": 1, "_id": 0}
).limit(10)

for prod in track_samples:
    name = prod.get('name', '')[:60]
    if 'MAGNETIC' in name.upper():
        print(f"  ❌ {prod.get('base_code', 'N/A')}: {name}")
    else:
        print(f"  ✓ {prod.get('base_code', 'N/A')}: {name}")

print(f"\n✅ MOUNTING TYPE CLEANUP COMPLETE")
