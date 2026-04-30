#!/usr/bin/env python3
"""
Site-wide accessory audit - check all collections for similar issues
"""

import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("SITE-WIDE ACCESSORY & DATA CORRUPTION AUDIT")
print("=" * 100)

# Get all collections
collections = db.products.distinct("collection_slug")
collections = [c for c in collections if c]  # Filter None

print(f"\n📊 FOUND {len(collections)} COLLECTIONS")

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
    
    # Check for misplaced items (items with other collection names in their name)
    misplaced_count = 0
    for other_coll in collections:
        if other_coll == coll:
            continue
        
        # Simple check: if product in collection A has collection B's name in it
        search_term = other_coll.replace('-', ' ').replace('lumi ', '').upper()
        if search_term and len(search_term) > 3:
            misplaced = db.products.count_documents({
                "collection_slug": coll,
                "name": {"$regex": search_term, "$options": "i"}
            })
            if misplaced > 0:
                misplaced_count += misplaced
    
    status = ""
    if misplaced_count > 10:
        status = " 🚨 CORRUPTION DETECTED"
    elif accessories > products * 2:
        status = " ⚠️ HIGH ACCESSORY RATIO"
    
    print(f"\n  {coll}:{status}")
    print(f"    Total: {total} | Products: {products} | Accessories: {accessories}")
    if misplaced_count > 0:
        print(f"    ⚠️ Potentially misplaced: {misplaced_count} items")

# Check for duplicate base codes
print(f"\n{'='*100}")
print("DUPLICATE BASE CODE CHECK")
print(f"{'='*100}")

pipeline = [
    {"$group": {
        "_id": "$base_code",
        "count": {"$sum": 1},
        "product_ids": {"$push": "$product_id"}
    }},
    {"$match": {"count": {"$gt": 1}}},
    {"$sort": {"count": -1}},
    {"$limit": 20}
]

duplicates = list(db.products.aggregate(pipeline))
print(f"\n📊 Found {len(duplicates)} duplicate base codes (showing top 20)")

for dup in duplicates[:20]:
    base_code = dup["_id"]
    count = dup["count"]
    print(f"  - {base_code}: {count} instances")

# Check products without families
print(f"\n{'='*100}")
print("PRODUCTS WITHOUT FAMILIES")
print(f"{'='*100}")

no_family_products = db.products.count_documents({
    "is_accessory": {"$ne": True},
    "$or": [{"family": None}, {"family": ""}]
})

print(f"\n📊 Products without family: {no_family_products}")

if no_family_products > 0:
    # Show by collection
    pipeline = [
        {"$match": {
            "is_accessory": {"$ne": True},
            "$or": [{"family": None}, {"family": ""}]
        }},
        {"$group": {"_id": "$collection_slug", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    by_collection = list(db.products.aggregate(pipeline))
    for item in by_collection:
        print(f"  {item['_id']}: {item['count']} products")

print(f"\n{'='*100}")
print("AUDIT COMPLETE")
print(f"{'='*100}")
