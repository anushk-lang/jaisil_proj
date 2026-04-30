#!/usr/bin/env python3
"""
COMPREHENSIVE DATA STANDARDIZATION
Fix category naming inconsistencies for track-mounted and other products
"""
import os
from pymongo import MongoClient

mongo_url = "mongodb://localhost:27017"
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("="*90)
print("COMPREHENSIVE DATA STANDARDIZATION - Category Naming")
print("="*90)

# Define standardized category names based on mounting_type
# This creates a logical, consistent taxonomy
category_standardization = {
    # Track-mounted products
    "track-spot": {
        "from_categories": ["SPOT LIGHT", "TRACK LIGHT"],
        "to_category": "TRACK SPOT LIGHT",
        "description": "Spot lights mounted on track systems"
    },
    
    # Magnetic track products
    "magnetic-track": {
        "from_categories": ["MAGNETIC LIGHT", "SPOT LIGHT"],
        "to_category": "MAGNETIC TRACK LIGHT",
        "description": "Magnetic track-mounted lighting"
    },
    
    # Recessed products
    "recessed-downlight": {
        "from_categories": ["DOWN LIGHT", "DOWNLIGHT", "SPOT LIGHT", "RECESSED LIGHT"],
        "to_category": "RECESSED DOWNLIGHT",
        "description": "In-ceiling recessed downlights"
    },
    
    # Linear systems
    "linear-system": {
        "from_categories": ["LINEAR LIGHT", "STRIP LIGHT", "LINEAR SYSTEM"],
        "to_category": "LINEAR SYSTEM",
        "description": "Continuous linear lighting systems"
    },
    
    "strip-tape": {
        "from_categories": ["STRIP LIGHT", "TAPE LIGHT", "LED STRIP"],
        "to_category": "LED STRIP / TAPE",
        "description": "Flexible LED strips and tapes"
    },
}

print("\nStandardizing categories for consistency...")
print("-"*90)

total_updated = 0

for mounting_type, std_info in category_standardization.items():
    # Update all products with this mounting_type and any of the from_categories
    for old_category in std_info["from_categories"]:
        result = db.products.update_many(
            {
                "mounting_type": mounting_type,
                "category": old_category
            },
            {
                "$set": {"category": std_info["to_category"]}
            }
        )
        
        if result.modified_count > 0:
            print(f"✓ {mounting_type:25} | '{old_category}' → '{std_info['to_category']}' | {result.modified_count} products")
            total_updated += result.modified_count

print(f"\n✅ Standardized {total_updated} product categories")

# Verify the fix
print("\n" + "="*90)
print("VERIFICATION: Track-spot products after standardization")
print("="*90)

track_spot_cats = db.products.aggregate([
    {"$match": {"mounting_type": "track-spot", "variant_of": None}},
    {"$group": {
        "_id": "$category",
        "count": {"$sum": 1}
    }},
    {"$sort": {"count": -1}}
])

for cat in track_spot_cats:
    print(f"  {cat['_id']:40} | {cat['count']:4} products")

client.close()
EOF
