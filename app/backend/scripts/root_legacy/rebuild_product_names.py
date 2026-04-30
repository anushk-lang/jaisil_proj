#!/usr/bin/env python3
"""
Rebuild product name fields to match standardized categories
Format: "{FAMILY} {SKU} - {CATEGORY}"
"""
import os
from pymongo import MongoClient
import re

mongo_url = "mongodb://localhost:27017"
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("="*90)
print("REBUILDING PRODUCT NAME FIELDS TO MATCH STANDARDIZED CATEGORIES")
print("="*90)

# Get all products that had their categories standardized
categories_to_fix = [
    "TRACK SPOT LIGHT",
    "MAGNETIC TRACK LIGHT",
    "RECESSED DOWNLIGHT",
    "LINEAR SYSTEM",
    "LED STRIP / TAPE"
]

total_updated = 0

for category in categories_to_fix:
    print(f"\nProcessing category: {category}")
    print("-"*90)
    
    # Find all products with this category
    products = db.products.find({"category": category})
    
    count = 0
    for product in products:
        old_name = product.get('name', '')
        
        # Extract the part before the dash (family + SKU)
        match = re.match(r'^(.+?)\s*-\s*(.+)$', old_name)
        if match:
            prefix = match.group(1).strip()  # e.g., "COCO LB2801"
            old_category_in_name = match.group(2).strip()  # e.g., "SPOT LIGHT"
            
            # Build new name with updated category
            new_name = f"{prefix} - {category}"
            
            # Only update if the name actually changed
            if new_name != old_name:
                db.products.update_one(
                    {"_id": product["_id"]},
                    {"$set": {"name": new_name}}
                )
                count += 1
                
                if count <= 3:  # Show first 3 examples
                    print(f"  ✓ '{old_name}' → '{new_name}'")
    
    print(f"  Updated {count} products")
    total_updated += count

print(f"\n{'='*90}")
print(f"✅ Total products updated: {total_updated}")

# Verify
print("\n" + "="*90)
print("VERIFICATION: Sample products after name rebuild")
print("="*90)

samples = {
    "COCO": "COCO LB2801",
    "CRANE": "CRANE LB1022"
}

for family, search in samples.items():
    product = db.products.find_one({"name": {"$regex": f"^{search}"}})
    if product:
        print(f"{family:15} | Name: {product['name']:60} | Category: {product['category']}")

client.close()
