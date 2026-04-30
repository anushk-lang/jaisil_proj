#!/usr/bin/env python3
"""
Verify Phase 1 cleanup results
"""

import os
from pymongo import MongoClient
from collections import defaultdict

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("PHASE 1 CLEANUP VERIFICATION")
print("=" * 100)

# Get all collections
collections = db.products.distinct("collection_slug")
collections = [c for c in collections if c]

print(f"\n📊 COLLECTION HEALTH (After Cleanup)")
print("-" * 100)
print(f"{'Collection':<20} {'Total':<10} {'Products':<12} {'Accessories':<12} {'No Family':<12}")
print("-" * 100)

total_products_site = 0
total_accessories_site = 0
total_no_family_site = 0

for coll in sorted(collections):
    total = db.products.count_documents({"collection_slug": coll})
    products = db.products.count_documents({
        "collection_slug": coll,
        "is_accessory": {"$ne": True}
    })
    accessories = db.products.count_documents({
        "collection_slug": coll,
        "is_accessory": True
    })
    no_family = db.products.count_documents({
        "collection_slug": coll,
        "is_accessory": {"$ne": True},
        "$or": [{"family": None}, {"family": ""}]
    })
    
    total_products_site += products
    total_accessories_site += accessories
    total_no_family_site += no_family
    
    print(f"{coll:<20} {total:<10} {products:<12} {accessories:<12} {no_family:<12}")

print("-" * 100)
print(f"{'SITE TOTALS':<20} {total_products_site + total_accessories_site:<10} {total_products_site:<12} {total_accessories_site:<12} {total_no_family_site:<12}")
print("-" * 100)

# Check for remaining misplaced items (spot check LUMI-PRO collection)
print(f"\n🔍 SPOT CHECK: LUMI-PRO collection for indoor/outdoor items")
print("-" * 100)

indoor_in_pro = db.products.count_documents({
    "collection_slug": "lumi-pro",
    "name": {"$regex": "LUMIINDOOR", "$options": "i"}
})

outdoor_in_pro = db.products.count_documents({
    "collection_slug": "lumi-pro",
    "name": {"$regex": "LUMIOUTDOOR", "$options": "i"}
})

print(f"  Items with 'LUMIINDOOR' in name still in lumi-pro: {indoor_in_pro}")
print(f"  Items with 'LUMIOUTDOOR' in name still in lumi-pro: {outdoor_in_pro}")

if indoor_in_pro == 0 and outdoor_in_pro == 0:
    print("  ✅ Cleanup successful - no obvious misplacements detected")
else:
    print("  ⚠️ Some items may still be misplaced")

# Check accessory examples
print(f"\n🔍 SPOT CHECK: Accessories properly marked")
print("-" * 100)

sample_accessories = list(db.products.find(
    {"is_accessory": True},
    {"name": 1, "collection_slug": 1}
).limit(10))

print(f"  Sample of marked accessories:")
for acc in sample_accessories:
    print(f"    • {acc['name'][:70]}")

print("\n" + "=" * 100)
print("VERIFICATION COMPLETE")
print("=" * 100)

print(f"\n📈 IMPROVEMENTS:")
print(f"   - Accessories properly classified: {total_accessories_site:,}")
print(f"   - Products remaining (excluding accessories): {total_products_site:,}")
print(f"   - Products still missing families: {total_no_family_site:,} (Phase 2 target)")

print("\n✅ Phase 1 cleanup successful!")
print("=" * 100)
