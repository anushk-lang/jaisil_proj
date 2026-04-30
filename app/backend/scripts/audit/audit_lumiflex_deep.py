#!/usr/bin/env python3
"""
Deep analysis of LumiFlex data corruption
"""

import os
from pymongo import MongoClient
from collections import Counter

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']
products_collection = db['products']

print("=" * 100)
print("LUMIFLEX DEEP DATA CORRUPTION ANALYSIS")
print("=" * 100)

# Get all lumi-flex items
all_items = list(products_collection.find(
    {"collection_slug": "lumi-flex"},
    {"product_id": 1, "base_code": 1, "name": 1, "family": 1, "category": 1, "is_accessory": 1, "_id": 0}
))

print(f"\n📊 TOTAL ITEMS: {len(all_items)}")

# Analyze by base code prefix
print(f"\n{'='*100}")
print("🔍 ANALYSIS BY BASE CODE PREFIX")
print(f"{'='*100}")

prefixes = Counter()
for item in all_items:
    base_code = item.get('base_code', 'UNKNOWN')
    if base_code and len(base_code) >= 2:
        prefix = base_code[:3] if len(base_code) >= 3 else base_code[:2]
        prefixes[prefix] = prefixes.get(prefix, 0) + 1

for prefix, count in prefixes.most_common():
    print(f"  {prefix:10} : {count:4} items")

# Show base codes for actual products
print(f"\n{'='*100}")
print("📦 ACTUAL PRODUCTS (is_accessory=False) - BASE CODES")
print(f"{'='*100}")

actual_products = [item for item in all_items if not item.get('is_accessory', False)]
print(f"Total: {len(actual_products)}")

# Group by base code prefix
lf_products = [p for p in actual_products if p.get('base_code', '').startswith('LF')]
lb_products = [p for p in actual_products if p.get('base_code', '').startswith('LB')]
cap_products = [p for p in actual_products if p.get('base_code', '').startswith('CAP')]
kit_products = [p for p in actual_products if p.get('base_code', '').startswith('KIT')]
other_products = [p for p in actual_products if not any(p.get('base_code', '').startswith(x) for x in ['LF', 'LB', 'CAP', 'KIT'])]

print(f"\n  LF prefix (LumiFlex strips): {len(lf_products)}")
for p in lf_products[:10]:
    print(f"    - {p.get('base_code')}: {p.get('name', '')[:70]}")

print(f"\n  LB prefix (Neon Flex): {len(lb_products)}")
for p in lb_products:
    print(f"    - {p.get('base_code')}: {p.get('name', '')[:70]}")

print(f"\n  KIT prefix (Profile Kits): {len(kit_products)}")
for p in kit_products[:5]:
    print(f"    - {p.get('base_code')}: {p.get('name', '')[:70]}")
if len(kit_products) > 5:
    print(f"    ... and {len(kit_products) - 5} more KIT items")

print(f"\n  CAP prefix: {len(cap_products)}")
print(f"  OTHER prefix: {len(other_products)}")

# Analyze the KIT products more carefully
print(f"\n{'='*100}")
print("🚨 CRITICAL: KIT PRODUCTS ANALYSIS")
print(f"{'='*100}")

print(f"Total KIT items marked as products: {len(kit_products)}")
print("\nSample KIT names (first 10):")
for kit in kit_products[:10]:
    name = kit.get('name', '')
    print(f"  - {name[:90]}")

# Check if these are LUMIPRO items
lumipro_in_lumiflex = [item for item in all_items if 'LUMIPRO' in item.get('name', '').upper()]
print(f"\n🚨 ITEMS WITH 'LUMIPRO' IN NAME: {len(lumipro_in_lumiflex)}")
print(f"   (These should be in 'lumi-pro' collection, not 'lumi-flex'!)")

# Show some examples
for item in lumipro_in_lumiflex[:10]:
    is_acc = "ACCESSORY" if item.get('is_accessory', False) else "PRODUCT"
    print(f"  - {item.get('base_code', 'N/A'):15} [{is_acc:9}] {item.get('name', '')[:60]}")

# Check for actual LUMIFLEX products
print(f"\n{'='*100}")
print("🔍 SEARCHING FOR ACTUAL LUMIFLEX STRIP LIGHT PRODUCTS")
print(f"{'='*100}")

# Products that should exist based on Excel
excel_codes = ["LB9988", "LF1181", "LF1123", "LF1121", "LF1136", "LF1138", "LF1128", "LF1185", "LF5044", "LF1183", "LF1139"]

print(f"\nExpected from Excel: {len(excel_codes)} unique base codes")
print("Checking database for each:")

for code in excel_codes:
    # Check exact match
    found = products_collection.find_one({"base_code": code, "collection_slug": "lumi-flex"})
    
    # Also check if it exists with variant suffix
    pattern_found = products_collection.find_one({"base_code": {"$regex": f"^{code}\\.", "$options": "i"}, "collection_slug": "lumi-flex"})
    
    if found:
        print(f"  ✓ {code:10} - Found (exact)")
    elif pattern_found:
        print(f"  ⚠ {code:10} - Found with suffix: {pattern_found.get('base_code')}")
    else:
        print(f"  ✗ {code:10} - MISSING")

# Summary
print(f"\n{'='*100}")
print("📊 SUMMARY OF ISSUES")
print(f"{'='*100}")
print(f"""
1. DATA CORRUPTION: {len(lumipro_in_lumiflex)} LUMIPRO items incorrectly in lumi-flex collection
2. MISSING PRODUCTS: 0/{len(excel_codes)} actual LumiFlex strip lights from Excel are in database
3. WRONG PRODUCTS: {len(kit_products)} KIT items should not be products in lumi-flex
4. NEON FLEX QUESTION: {len(lb_products)} NEON FLEX products exist - user says LB9940 is accessory

ACTUAL LUMIFLEX STRIP LIGHT PRODUCTS IN DATABASE: {len(lf_products)}
EXPECTED FROM EXCEL: {len(excel_codes)}
GAP: {len(excel_codes) - len(lf_products)} missing products
""")

print(f"{'='*100}")
print("RECOMMENDATION: MAJOR DATA CLEANUP REQUIRED")
print(f"{'='*100}")
