#!/usr/bin/env python3
"""
Rebuild mounting_types collection from actual product data
"""
import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client.lumibright

# Get actual mounting types from products with parent counts
pipeline = [
    {"$match": {"is_accessory": {"$ne": True}}},
    {"$group": {
        "_id": "$mounting_type",
        "parent_count": {"$sum": {"$cond": [{"$eq": [{"$ifNull": ["$variant_of", None]}, None]}, 1, 0]}},
        "total_count": {"$sum": 1}
    }},
    {"$match": {"_id": {"$ne": None}}},  # Exclude null
    {"$sort": {"parent_count": -1}}
]

mounting_types_data = list(db.products.aggregate(pipeline))

# Define display names and categories for each mounting type
mounting_display_names = {
    "suspended-pendant": {"name": "Suspended / Pendant", "category": "indoor"},
    "wall-mounted": {"name": "Wall Mounted", "category": "indoor"},
    "strip-tape": {"name": "Strip / Tape", "category": "indoor"},
    "surface-mounted": {"name": "Surface Mounted", "category": "indoor"},
    "recessed-downlight": {"name": "Recessed", "category": "indoor"},
    "ground-inground": {"name": "Ground / In-Ground", "category": "outdoor"},
    "floor-lamp": {"name": "Floor Lamp", "category": "indoor"},
    "table-lamp": {"name": "Table Lamp", "category": "indoor"},
    "linear-system": {"name": "Linear System", "category": "indoor"},
    "track-spot": {"name": "Track Spot", "category": "indoor"},
    "picture-light": {"name": "Picture Light", "category": "indoor"},
    "pole-mounted": {"name": "Pole Mounted", "category": "outdoor"},
}

# Clear existing mounting_types collection
print("Clearing existing mounting_types collection...")
db.mounting_types.delete_many({})

# Insert new mounting types
print("\nInserting new mounting types with parent product counts...")
for idx, mt_data in enumerate(mounting_types_data):
    slug = mt_data['_id']
    display_info = mounting_display_names.get(slug, {"name": slug.replace('-', ' ').title(), "category": "indoor"})
    
    doc = {
        "slug": slug,
        "name": display_info["name"],
        "category": display_info.get("category", "indoor"),
        "parent_product_count": mt_data['parent_count'],
        "total_variant_count": mt_data['total_count'],
        "display_order": idx + 1
    }
    
    db.mounting_types.insert_one(doc)
    print(f"  ✓ {doc['name']:25} | Parents: {doc['parent_product_count']:4} | Variants: {doc['total_variant_count']:6}")

print(f"\n✅ Successfully rebuilt {len(mounting_types_data)} mounting types")

client.close()
