#!/usr/bin/env python3
"""
Final cleanup - fix remaining LP profile items
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']
products_collection = db['products']

print("=" * 80)
print("FINAL LUMIFLEX CLEANUP - LP PROFILE ITEMS")
print("=" * 80)

# Find LP prefix items in lumi-flex (these are LUMIPRO profiles)
lp_items = list(products_collection.find(
    {
        "collection_slug": "lumi-flex",
        "base_code": {"$regex": "^LP", "$options": "i"}
    },
    {"product_id": 1, "base_code": 1, "name": 1, "_id": 0}
))

print(f"\n📦 Found {len(lp_items)} LP items in lumi-flex:")
for item in lp_items:
    print(f"  - {item.get('base_code')}: {item.get('name', '')[:60]}")

# Move to lumi-pro (they're profiles for LUMIPRO strip lights)
if lp_items:
    print(f"\n🔧 Moving to lumi-pro collection...")
    result = products_collection.update_many(
        {
            "collection_slug": "lumi-flex",
            "base_code": {"$regex": "^LP", "$options": "i"}
        },
        {
            "$set": {
                "collection_slug": "lumi-pro",
                "is_accessory": True,  # Profiles are accessories
                "category": "ALUMINUM PROFILES",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"✓ Moved {result.modified_count} items to lumi-pro")

# Final verification
print(f"\n" + "=" * 80)
print("FINAL VERIFICATION")
print(f"=" * 80)

total = products_collection.count_documents({"collection_slug": "lumi-flex"})
products = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": {"$ne": True}
})
accessories = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": True
})

print(f"\n📊 LUMI-FLEX FINAL STATE:")
print(f"   Total: {total}")
print(f"   └─ Products: {products}")
print(f"   └─ Accessories: {accessories}")

# Show all products
print(f"\n📦 ALL LUMIFLEX PRODUCTS:")
all_products = list(products_collection.find(
    {
        "collection_slug": "lumi-flex",
        "is_accessory": {"$ne": True}
    },
    {"base_code": 1, "name": 1, "family": 1, "_id": 0}
).sort("family", 1))

current_family = None
for prod in all_products:
    family = prod.get('family', 'NO FAMILY')
    if family != current_family:
        print(f"\n  {family}:")
        current_family = family
    print(f"    - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:60]}")

print(f"\n✅ CLEANUP COMPLETE - LUMIFLEX IS NOW CLEAN")
