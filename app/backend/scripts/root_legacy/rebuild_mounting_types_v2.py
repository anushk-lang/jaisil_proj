#!/usr/bin/env python3
"""
Rebuild mounting_types collection from ACTUAL product data
No mapping - use actual values
"""
import os
from pymongo import MongoClient

mongo_url = "mongodb://localhost:27017"
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("="*80)
print("REBUILDING MOUNTING_TYPES FROM ACTUAL PRODUCT DATA")
print("="*80)

# Get actual mounting types from products with parent counts
pipeline = [
    {"$match": {"is_accessory": {"$ne": True}, "mounting_type": {"$ne": None}}},
    {"$group": {
        "_id": "$mounting_type",
        "parent_count": {"$sum": {"$cond": [{"$eq": [{"$ifNull": ["$variant_of", None]}, None]}, 1, 0]}},
        "total_count": {"$sum": 1},
        "sample_categories": {"$addToSet": "$category"}
    }},
    {"$match": {"parent_count": {"$gt": 0}}},  # Only mounting types with actual parent products
    {"$sort": {"parent_count": -1}}
]

mounting_types_data = list(db.products.aggregate(pipeline))

# Define display names for known mounting types
display_names = {
    "track-spot": "Track Spot",
    "wall-mounted": "Wall Mounted",
    "linear-system": "Linear System",
    "suspended-pendant": "Suspended / Pendant",
    "surface-mounted": "Surface Mounted",
    "pole-mounted": "Pole Mounted",
    "recessed-downlight": "Recessed Downlight",
    "outdoor-flood": "Outdoor Flood",
    "ground-inground": "Ground / In-Ground",
    "magnetic-track": "Magnetic Track",
    "special-landscape": "Landscape Lighting",
    "panel-light": "Panel Light",
    "wall-washer": "Wall Washer",
    "Floor Recessed": "Floor Recessed",
    "floor-lamp": "Floor Lamp",
    "table-lamp": "Table Lamp",
    "task-light": "Task Light",
    "handrail-light": "Handrail Light",
}

# Clear existing mounting_types collection
print("\nClearing existing mounting_types collection...")
db.mounting_types.delete_many({})

# Insert new mounting types - USE ACTUAL PRODUCT VALUES AS SLUGS
print("\nInserting mounting types (using actual product values):")
print("-"*80)
for idx, mt_data in enumerate(mounting_types_data):
    slug = mt_data['_id']  # Use actual product value as slug
    display_name = display_names.get(slug, slug.replace('-', ' ').title())
    
    doc = {
        "slug": slug,  # This will match product mounting_type values EXACTLY
        "name": display_name,
        "display_order": idx + 1,
        "parent_product_count": mt_data['parent_count'],
        "total_variant_count": mt_data['total_count']
    }
    
    db.mounting_types.insert_one(doc)
    categories = [c for c in mt_data['sample_categories'][:3] if c]  # Filter out None
    categories_str = ', '.join(categories) if categories else 'N/A'
    print(f"{doc['name']:30} | Parents: {doc['parent_product_count']:4} | Slug: {slug}")
    print(f"  → Categories: {categories_str}")

print(f"\n✅ Successfully rebuilt {len(mounting_types_data)} mounting types")
print("   No mapping needed - slugs match product values exactly!")

client.close()
