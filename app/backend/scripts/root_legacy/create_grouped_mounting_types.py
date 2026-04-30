#!/usr/bin/env python3
"""
Create GROUPED mounting types for professional lighting catalog
Groups related installation methods for better UX
"""
import os
from pymongo import MongoClient

mongo_url = "mongodb://localhost:27017"
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Define logical groups for professional catalog browsing
mounting_groups = [
    {
        "slug": "track-systems",
        "name": "Track Systems",
        "description": "Track-mounted lighting (spot, linear, magnetic)",
        "product_values": ["track-spot", "magnetic-track"],
        "display_order": 1
    },
    {
        "slug": "recessed",
        "name": "Recessed Lighting",
        "description": "In-ceiling downlights and recessed fixtures",
        "product_values": ["recessed-downlight", "Floor Recessed"],
        "display_order": 2
    },
    {
        "slug": "suspended",
        "name": "Suspended / Pendant",
        "description": "Hanging fixtures and pendants",
        "product_values": ["suspended-pendant"],
        "display_order": 3
    },
    {
        "slug": "wall-mounted",
        "name": "Wall Mounted",
        "description": "Wall-mounted luminaires and sconces",
        "product_values": ["wall-mounted", "Wall Mounted", "picture-light"],
        "display_order": 4
    },
    {
        "slug": "surface-mounted",
        "name": "Surface Mounted",
        "description": "Surface-mounted ceiling and wall fixtures",
        "product_values": ["surface-mounted"],
        "display_order": 5
    },
    {
        "slug": "linear-systems",
        "name": "Linear Systems",
        "description": "Continuous linear lighting and strips",
        "product_values": ["linear-system", "strip-tape"],
        "display_order": 6
    },
    {
        "slug": "pole-mounted",
        "name": "Pole Mounted",
        "description": "Pole and post-mounted outdoor lighting",
        "product_values": ["pole-mounted"],
        "display_order": 7
    },
    {
        "slug": "ground-inground",
        "name": "Ground / In-Ground",
        "description": "Ground-recessed and in-ground uplights",
        "product_values": ["ground-inground"],
        "display_order": 8
    },
    {
        "slug": "outdoor-flood",
        "name": "Flood / Accent",
        "description": "Outdoor floodlights and accent lighting",
        "product_values": ["outdoor-flood", "facade-projector", "tree-uplight"],
        "display_order": 9
    },
    {
        "slug": "specialty",
        "name": "Specialty Lighting",
        "description": "Handrails, landscape, and specialty fixtures",
        "product_values": ["special-landscape", "handrail-light", "facade-pixel"],
        "display_order": 10
    },
    {
        "slug": "portable",
        "name": "Portable Lamps",
        "description": "Floor and table lamps",
        "product_values": ["floor-lamp", "table-lamp", "task-light"],
        "display_order": 11
    },
]

# Clear existing mounting_types collection
print("Clearing existing mounting_types collection...")
db.mounting_types.delete_many({})

# Insert grouped mounting types
print("\nInserting grouped mounting types:")
print("-"*80)
for group in mounting_groups:
    # Calculate parent count
    count = db.products.count_documents({
        "mounting_type": {"$in": group["product_values"]},
        "is_accessory": {"$ne": True},
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ]
    })
    
    doc = {
        "slug": group["slug"],
        "name": group["name"],
        "description": group["description"],
        "product_values": group["product_values"],  # Store mapping in the document
        "display_order": group["display_order"],
        "parent_product_count": count
    }
    
    db.mounting_types.insert_one(doc)
    values_str = ', '.join(group["product_values"][:3])
    print(f"{doc['name']:30} | {count:5} parents | Covers: {values_str}")

print(f"\n✅ Successfully created {len(mounting_groups)} grouped mounting types")

client.close()
