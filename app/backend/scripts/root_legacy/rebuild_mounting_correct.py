#!/usr/bin/env python3
"""
CORRECT mounting_types collection using mounting_type_slug (PURE installation methods)
"""
import os
from pymongo import MongoClient

mongo_url = "mongodb://localhost:27017"
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("="*90)
print("REBUILDING MOUNTING TYPES - CORRECT APPROACH")
print("Using mounting_type_slug (PURE installation method)")
print("="*90)

# Get actual mounting_type_slug values with parent counts
pipeline = [
    {"$match": {
        "is_accessory": {"$ne": True},
        "mounting_type_slug": {"$ne": None, "$ne": "accessory"}
    }},
    {"$group": {
        "_id": "$mounting_type_slug",
        "parent_count": {"$sum": {"$cond": [{"$eq": [{"$ifNull": ["$variant_of", None]}, None]}, 1, 0]}},
        "total_count": {"$sum": 1},
        "sample_categories": {"$addToSet": "$category"}
    }},
    {"$match": {"parent_count": {"$gt": 0}}},
    {"$sort": {"parent_count": -1}}
]

mounting_data = list(db.products.aggregate(pipeline))

# Define professional display names
display_names = {
    "track-mounted": "Track Mounted",
    "recessed": "Recessed",
    "surface-mounted": "Surface Mounted",
    "wall-mounted": "Wall Mounted",
    "suspended": "Suspended / Pendant",
    "pole-mounted": "Pole Mounted",
    "ground-inground": "Ground / In-Ground",
    "ground-mounted": "Ground Mounted",
    "floor-recessed": "Floor Recessed",
    "floor-mounted": "Floor Mounted",
    "magnetic-track-mounted": "Magnetic Track",
    "facade-mounted": "Façade Mounted",
    "desk-mounted": "Desk Mounted",
    "table-mounted": "Table Mounted",
}

# Clear and rebuild
print("\nClearing mounting_types collection...")
db.mounting_types.delete_many({})

print("\nInserting PURE installation methods:")
print("-"*90)
for idx, mt_data in enumerate(mounting_data):
    slug = mt_data['_id']
    display_name = display_names.get(slug, slug.replace('-', ' ').title())
    
    # Show sample categories this mounting type can have
    cats = [c for c in mt_data['sample_categories'][:5] if c]
    
    doc = {
        "slug": slug,
        "name": display_name,
        "display_order": idx + 1,
        "parent_product_count": mt_data['parent_count']
    }
    
    db.mounting_types.insert_one(doc)
    print(f"{display_name:30} | {mt_data['parent_count']:5} parents | Can be: {', '.join(cats[:3])}")

print(f"\n✅ Created {len(mounting_data)} PURE mounting types")
print("\nNow Track Mounted will show ALL track products (spot, linear, wall wash, etc.)!")

client.close()
