#!/usr/bin/env python3
"""
Audit LumiFlex collection in database
- Check all products with collection_slug='lumi-flex'
- Identify accessories vs actual products
- Compare with Excel data
- Generate comprehensive gap analysis
"""

import os
from pymongo import MongoClient
from datetime import datetime

# Connect to MongoDB
mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']
products_collection = db['products']

print("=" * 80)
print("LUMIFLEX COLLECTION AUDIT")
print("=" * 80)

# Query all lumi-flex products
lumiflex_products = list(products_collection.find(
    {"collection_slug": "lumi-flex"},
    {
        "product_id": 1,
        "base_code": 1,
        "name": 1,
        "family": 1,
        "category": 1,
        "subcategory": 1,
        "is_accessory": 1,
        "_id": 0
    }
).sort("base_code", 1))

print(f"\n📊 TOTAL LUMIFLEX PRODUCTS IN DATABASE: {len(lumiflex_products)}")

# Separate products and accessories
actual_products = []
accessories = []
neon_flex_products = []
strip_light_products = []

for product in lumiflex_products:
    base_code = product.get('base_code', 'N/A')
    name = product.get('name', 'N/A')
    family = product.get('family', 'N/A')
    category = product.get('category', 'N/A')
    subcategory = product.get('subcategory', 'N/A')
    is_accessory = product.get('is_accessory', False)
    
    # Categorize
    if is_accessory or 'ACCESSORIES' in category.upper() or base_code.startswith('LFA'):
        accessories.append(product)
    else:
        actual_products.append(product)
        
        # Further categorize actual products
        if 'NEON' in name.upper() or (family and 'NEON' in family.upper()):
            neon_flex_products.append(product)
        elif 'STRIP' in name.upper() or 'STRIP' in category.upper():
            strip_light_products.append(product)

print(f"\n📦 ACTUAL PRODUCTS: {len(actual_products)}")
print(f"🔧 ACCESSORIES: {len(accessories)}")

print(f"\n  └─ Strip Lights: {len(strip_light_products)}")
print(f"  └─ Neon Flex: {len(neon_flex_products)}")

# Show accessories details
print(f"\n{'='*80}")
print("🔧 ACCESSORIES FOUND IN DATABASE")
print(f"{'='*80}")
for acc in accessories[:20]:  # Show first 20
    base_code = acc.get('base_code', 'N/A')
    name = acc.get('name', 'N/A')[:80]
    category = acc.get('category', 'N/A')
    print(f"  {base_code:15} | {category:20} | {name}")

if len(accessories) > 20:
    print(f"  ... and {len(accessories) - 20} more accessories")

# Show actual products by family
print(f"\n{'='*80}")
print("📦 ACTUAL PRODUCTS BY FAMILY")
print(f"{'='*80}")

families = {}
for prod in actual_products:
    fam = prod.get('family', 'NO FAMILY')
    if fam not in families:
        families[fam] = []
    families[fam].append(prod)

for family_name, prods in sorted(families.items(), key=lambda x: x[0] if x[0] else "ZZZZZ"):
    print(f"\n  {family_name}: {len(prods)} products")
    for p in prods[:5]:  # Show first 5 per family
        print(f"    - {p.get('base_code', 'N/A')}: {p.get('name', 'N/A')[:60]}")
    if len(prods) > 5:
        print(f"    ... and {len(prods) - 5} more")

# Check for the specific product mentioned by user
print(f"\n{'='*80}")
print("🔍 CHECKING SPECIFIC PRODUCT: LB9940")
print(f"{'='*80}")

lb9940 = products_collection.find_one({"base_code": "LB9940"})
if lb9940:
    print(f"✓ Found LB9940 in database:")
    print(f"  Product ID: {lb9940.get('product_id')}")
    print(f"  Name: {lb9940.get('name')}")
    print(f"  Family: {lb9940.get('family')}")
    print(f"  Category: {lb9940.get('category')}")
    print(f"  Is Accessory: {lb9940.get('is_accessory', False)}")
    print(f"  Collection: {lb9940.get('collection_slug')}")
else:
    print("✗ LB9940 NOT FOUND in database")
    
    # Search with case-insensitive
    lb9940_insensitive = products_collection.find_one({"base_code": {"$regex": "^lb9940$", "$options": "i"}})
    if lb9940_insensitive:
        print(f"✓ Found with case-insensitive search:")
        print(f"  Base code (actual): {lb9940_insensitive.get('base_code')}")
        print(f"  Name: {lb9940_insensitive.get('name')}")
        print(f"  Is Accessory: {lb9940_insensitive.get('is_accessory', False)}")

# Gap analysis with Excel
print(f"\n{'='*80}")
print("📊 GAP ANALYSIS: EXCEL vs DATABASE")
print(f"{'='*80}")

excel_product_codes = [
    "LB9988", "LF1181", "LF1123", "LF1121", "LF1136", "LF1138", "LF1128",
    "LF1185", "LF5044", "LF1183", "LF1139"  # Unique base codes from Excel
]

print(f"\nExcel file contains ~36 items (with duplicates)")
print(f"Unique product base codes in Excel: {len(excel_product_codes)}")

# Check which Excel products are in database
db_base_codes = [p.get('base_code', '').upper() for p in lumiflex_products]

print(f"\n✓ Products from Excel found in database:")
found_count = 0
for code in excel_product_codes:
    if code.upper() in db_base_codes or code in db_base_codes:
        found_count += 1
        print(f"  ✓ {code}")

print(f"\n✗ Products from Excel MISSING in database:")
missing_count = 0
for code in excel_product_codes:
    if code.upper() not in db_base_codes and code not in db_base_codes:
        missing_count += 1
        print(f"  ✗ {code}")

print(f"\n📈 Coverage: {found_count}/{len(excel_product_codes)} Excel products found in database ({found_count/len(excel_product_codes)*100:.1f}%)")

# Check for unique base codes in DB
unique_base_codes = set()
for prod in actual_products:
    base_code = prod.get('base_code', '')
    if base_code:
        # Extract base code (remove variant suffixes)
        base = base_code.split('.')[0]
        unique_base_codes.add(base)

print(f"\n🔢 UNIQUE BASE CODES IN DATABASE: {len(unique_base_codes)}")
print(f"   (Actual products only, excluding accessories)")

print(f"\n{'='*80}")
print("AUDIT COMPLETE")
print(f"{'='*80}")
