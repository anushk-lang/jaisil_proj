#!/usr/bin/env python3
"""
Fix mounting_type_slug for magnetic and track products
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("FIXING MOUNTING_TYPE_SLUG FOR MAGNETIC & TRACK PRODUCTS")
print("=" * 100)

# Step 1: Update all products with mounting_type='Magnetic' to have mounting_type_slug='magnetic'
print("\n🔧 STEP 1: Updating magnetic products...")

magnetic_count = db.products.count_documents({"mounting_type": "Magnetic"})
print(f"   Found {magnetic_count} products with mounting_type='Magnetic'")

result = db.products.update_many(
    {"mounting_type": "Magnetic"},
    {
        "$set": {
            "mounting_type_slug": "magnetic",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"   ✓ Updated {result.modified_count} products with mounting_type_slug='magnetic'")

# Step 2: Update all products with mounting_type='Track Mounted' to have mounting_type_slug='track-mounted'
print("\n🔧 STEP 2: Updating track mounted products...")

track_count = db.products.count_documents({"mounting_type": "Track Mounted"})
print(f"   Found {track_count} products with mounting_type='Track Mounted'")

result = db.products.update_many(
    {"mounting_type": "Track Mounted"},
    {
        "$set": {
            "mounting_type_slug": "track-mounted",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"   ✓ Updated {result.modified_count} products with mounting_type_slug='track-mounted'")

# Verification
print(f"\n{'='*100}")
print("VERIFICATION")
print(f"{'='*100}")

# Query using the filter logic (like the API does)
track_filter_results = db.products.count_documents({"mounting_type_slug": "track-mounted"})
magnetic_filter_results = db.products.count_documents({"mounting_type_slug": "magnetic"})

print(f"\n📊 FILTER RESULTS (using mounting_type_slug):")
print(f"   track-mounted: {track_filter_results} products")
print(f"   magnetic: {magnetic_filter_results} products")

# Check for magnetic products in track-mounted
magnetic_in_track = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "name": {"$regex": "magnetic", "$options": "i"}
})

if magnetic_in_track == 0:
    print(f"\n✅ SUCCESS: No magnetic products in track-mounted filter")
else:
    print(f"\n❌ ERROR: {magnetic_in_track} magnetic products still in track-mounted")
    
    # Show samples
    samples = db.products.find(
        {
            "mounting_type_slug": "track-mounted",
            "name": {"$regex": "magnetic", "$options": "i"}
        },
        {"base_code": 1, "name": 1, "mounting_type": 1, "mounting_type_slug": 1, "_id": 0}
    ).limit(5)
    
    print("\nSamples:")
    for prod in samples:
        print(f"  - {prod.get('base_code')}: {prod.get('name')[:50]}")
        print(f"    mounting_type: {prod.get('mounting_type')}, slug: {prod.get('mounting_type_slug')}")

# Show sample track-mounted products
print(f"\n💡 SAMPLE TRACK-MOUNTED PRODUCTS:")
track_samples = db.products.find(
    {"mounting_type_slug": "track-mounted"},
    {"base_code": 1, "name": 1, "_id": 0}
).limit(10)

for prod in track_samples:
    name = prod.get('name', '')
    if 'MAGNETIC' in name.upper():
        print(f"  ❌ {prod.get('base_code', 'N/A')}: {name[:60]}")
    else:
        print(f"  ✓ {prod.get('base_code', 'N/A')}: {name[:60]}")

print(f"\n✅ MOUNTING_TYPE_SLUG CLEANUP COMPLETE")
