#!/usr/bin/env python3
"""
Post-cleanup verification and fix for NO FAMILY items
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']
products_collection = db['products']

print("=" * 100)
print("POST-CLEANUP VERIFICATION")
print("=" * 100)

# Find products with no family
no_family_products = list(products_collection.find(
    {
        "collection_slug": "lumi-flex",
        "is_accessory": {"$ne": True},
        "$or": [{"family": None}, {"family": ""}]
    },
    {"product_id": 1, "base_code": 1, "name": 1, "category": 1, "_id": 0}
))

print(f"\n🔍 PRODUCTS WITH NO FAMILY: {len(no_family_products)}")
for prod in no_family_products:
    print(f"  - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:70]}")
    print(f"    Category: {prod.get('category', 'N/A')}")

# If they exist, assign them to appropriate families based on their names
if no_family_products:
    print(f"\n🔧 Auto-assigning families based on product names...")
    
    for prod in no_family_products:
        name = prod.get('name', '').upper()
        base_code = prod.get('base_code', '')
        
        # Determine family from name/code
        family = None
        if 'KIT' in base_code.upper():
            # These are profile kits - mark as accessories
            print(f"  ⚠ {base_code}: Marking as accessory (profile kit)")
            products_collection.update_one(
                {"product_id": prod['product_id']},
                {"$set": {"is_accessory": True, "category": "PROFILE KITS"}}
            )
        elif '3528' in name:
            family = "3528 SERIES"
        elif '5050' in name:
            family = "5050 SERIES"
        elif '2835' in name:
            family = "2835 SERIES"
        elif 'COB' in name:
            family = "COB SERIES"
        elif 'NEON' in name:
            family = "NEON FLEX"
        
        if family:
            print(f"  ✓ {base_code}: Assigned to {family}")
            products_collection.update_one(
                {"product_id": prod['product_id']},
                {"$set": {"family": family, "updated_at": datetime.now(timezone.utc)}}
            )

# Final count
print(f"\n" + "=" * 100)
print("FINAL STATE")
print(f"=" * 100)

total = products_collection.count_documents({"collection_slug": "lumi-flex"})
products = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": {"$ne": True}
})
accessories = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": True
})

print(f"\n📊 LUMI-FLEX COLLECTION:")
print(f"   Total: {total}")
print(f"   └─ Products: {products}")
print(f"   └─ Accessories: {accessories}")

# Products by family
print(f"\n📦 PRODUCTS BY FAMILY:")
pipeline = [
    {"$match": {"collection_slug": "lumi-flex", "is_accessory": {"$ne": True}}},
    {"$group": {"_id": "$family", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]

for fam in products_collection.aggregate(pipeline):
    family_name = fam["_id"] or "NO FAMILY"
    count = fam["count"]
    print(f"   {family_name}: {count} products")
    
    # Show product codes for each family
    if count <= 5:
        family_products = products_collection.find(
            {"collection_slug": "lumi-flex", "family": fam["_id"], "is_accessory": {"$ne": True}},
            {"base_code": 1, "name": 1, "_id": 0}
        )
        for p in family_products:
            print(f"     - {p.get('base_code', 'N/A')}: {p.get('name', '')[:50]}")

print(f"\n✅ VERIFICATION COMPLETE")
