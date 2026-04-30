#!/usr/bin/env python3
"""
Rebuild product_families collection for LumiFlex
Creates family records based on actual products in the collection
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone
import uuid

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("REBUILDING LUMIFLEX PRODUCT FAMILIES")
print("=" * 100)

# Get all actual LumiFlex products (not accessories)
lumiflex_products = list(db.products.find(
    {
        "collection_slug": "lumi-flex",
        "is_accessory": {"$ne": True}
    },
    {"product_id": 1, "base_code": 1, "name": 1, "family": 1, "image_url": 1, "_id": 0}
))

print(f"\n📦 Found {len(lumiflex_products)} actual LumiFlex products")

# Group by family
families = {}
for product in lumiflex_products:
    family_name = product.get('family')
    if not family_name:
        print(f"  ⚠ Product {product.get('base_code')} has no family - skipping")
        continue
    
    if family_name not in families:
        families[family_name] = {
            "products": [],
            "product_ids": []
        }
    
    families[family_name]["products"].append(product)
    families[family_name]["product_ids"].append(product.get('product_id'))

print(f"\n📊 Found {len(families)} unique families:")
for fam_name, fam_data in families.items():
    print(f"  - {fam_name}: {len(fam_data['products'])} products")

# Create/update family records
print(f"\n{'='*100}")
print("CREATING FAMILY RECORDS")
print(f"{'='*100}")

for family_name, family_data in families.items():
    # Generate family slug
    family_slug = family_name.lower().replace(' ', '-')
    
    # Get hero image from first product
    hero_image = None
    for prod in family_data['products']:
        if prod.get('image_url'):
            hero_image = prod['image_url']
            break
    
    # Check if family already exists
    existing_family = db.product_families.find_one({"slug": family_slug})
    
    family_doc = {
        "family_id": existing_family.get('family_id') if existing_family else f"family-{family_slug}",
        "series_name": family_name,
        "display_name": family_name,
        "slug": family_slug,
        "primary_collection": "lumi-flex",
        "product_ids": family_data['product_ids'],
        "parent_products": len(family_data['products']),
        "total_products": len(family_data['products']),
        "unique_base_codes": len(set(p.get('base_code') for p in family_data['products'])),
        "image_url": hero_image,
        "description": f"Professional {family_name} LED strip lighting solutions",
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    if existing_family:
        # Update existing
        db.product_families.update_one(
            {"slug": family_slug},
            {"$set": family_doc}
        )
        print(f"  ✓ Updated {family_name} ({len(family_data['products'])} products)")
    else:
        # Insert new
        family_doc["created_at"] = datetime.now(timezone.utc).isoformat()
        db.product_families.insert_one(family_doc)
        print(f"  ✓ Created {family_name} ({len(family_data['products'])} products)")

# Verify
print(f"\n{'='*100}")
print("VERIFICATION")
print(f"{'='*100}")

lumiflex_families = list(db.product_families.find(
    {"primary_collection": "lumi-flex"},
    {"display_name": 1, "parent_products": 1, "slug": 1, "_id": 0}
).sort("parent_products", -1))

print(f"\n📊 LUMIFLEX FAMILIES IN DATABASE: {len(lumiflex_families)}")
for fam in lumiflex_families:
    print(f"  - {fam.get('display_name')}: {fam.get('parent_products')} products (slug: {fam.get('slug')})")

print(f"\n✅ FAMILY RECORDS REBUILT SUCCESSFULLY")
