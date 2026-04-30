#!/usr/bin/env python3
"""
Fix lumi-deco families using master Excel file
"""

import os
import pandas as pd
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

DRY_RUN = False

print("=" * 100)
print(f"LUMI-DECO FAMILY ASSIGNMENT FROM EXCEL - {'DRY RUN' if DRY_RUN else 'EXECUTION'}")
print("=" * 100)

# Read master file
df = pd.read_excel('/app/lumideco_products.xlsx')

print(f"\n📊 Loaded {len(df)} items from lumideco_products.xlsx")

# Create mapping: Item Code -> Series Name (family)
code_to_family = {}
for _, row in df.iterrows():
    item_code = row.get('Item Code')
    series_name = row.get('Series Name')
    
    if pd.notna(item_code) and pd.notna(series_name):
        # Clean up series name
        series = str(series_name).strip().upper()
        if series and series != 'NAN':
            code_to_family[str(item_code).strip()] = series

print(f"✅ Created mapping for {len(code_to_family)} items with family info")

# Get lumi-deco products without families
deco_products = list(db.products.find({
    'collection_slug': 'lumi-deco',
    'is_accessory': {'$ne': True},
    '$or': [{'family': None}, {'family': ''}]
}, {
    'product_id': 1,
    'name': 1,
    'base_code': 1
}))

print(f"\n📋 Found {len(deco_products)} lumi-deco products without families")

# Try to match and assign families
matched = 0
unmatched = 0
family_stats = {}

for product in deco_products:
    name = product.get('name', '')
    base_code = product.get('base_code')
    
    # Try to extract item code from name (it's usually the entire name for these products)
    # Pattern: LD124710F.10.002
    item_code = name.strip()
    
    # Check if we have family info for this code
    family = code_to_family.get(item_code)
    
    if family:
        if DRY_RUN:
            if matched < 10:
                print(f"  [MATCH] {item_code[:30]} → Family: {family}")
        else:
            db.products.update_one(
                {'product_id': product['product_id']},
                {
                    '$set': {
                        'family': family,
                        'updated_at': datetime.now(timezone.utc)
                    }
                }
            )
        
        matched += 1
        family_stats[family] = family_stats.get(family, 0) + 1
    else:
        unmatched += 1

print(f"\n✅ Matched: {matched} products")
print(f"⚠️  Unmatched: {unmatched} products")

# Show family distribution
print(f"\n📊 Top 15 Families (from matched products):")
sorted_families = sorted(family_stats.items(), key=lambda x: x[1], reverse=True)
for family, count in sorted_families[:15]:
    print(f"  {family}: {count} products")

# Summary
print("\n" + "=" * 100)
print("SUMMARY")
print("=" * 100)

print(f"\n🎯 LUMI-DECO Family Assignment:")
print(f"   - Matched from Excel: {matched} {'(would be assigned)' if DRY_RUN else '(assigned)'}")
print(f"   - Unique families: {len(family_stats)}")
print(f"   - Still unmatched: {unmatched}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE")
else:
    print("\n✅ EXECUTED")

print("=" * 100)
