#!/usr/bin/env python3
"""
Import family assignments from completed Excel file back to database
Usage: After your team fills in the "Suggested Family" column, run this script
"""

import os
import pandas as pd
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

EXCEL_FILE = '/app/LUMIDECO_MISSING_FAMILIES.xlsx'
DRY_RUN = True  # Set to False after reviewing preview

print("=" * 100)
print(f"IMPORT LUMIDECO FAMILIES FROM EXCEL - {'DRY RUN' if DRY_RUN else 'EXECUTION'}")
print("=" * 100)

# Read completed Excel
try:
    df = pd.read_excel(EXCEL_FILE)
    print(f"\n✅ Loaded {len(df)} rows from Excel")
except Exception as e:
    print(f"❌ Error reading Excel: {e}")
    exit(1)

# Filter rows that have family assignments
df_with_families = df[df['Suggested Family'].notna() & (df['Suggested Family'] != '')]
print(f"📊 Found {len(df_with_families)} products with family assignments")

if len(df_with_families) == 0:
    print("\n⚠️  No families to import - 'Suggested Family' column is empty")
    print("   Please have your team fill in the 'Suggested Family' column")
    exit(0)

# Prepare bulk updates
bulk_ops = []
for _, row in df_with_families.iterrows():
    product_id = row['Product ID']
    suggested_family = str(row['Suggested Family']).strip().upper()
    
    if suggested_family and suggested_family not in ['NAN', 'N/A', 'NONE']:
        bulk_ops.append(UpdateOne(
            {'product_id': product_id},
            {
                '$set': {
                    'family': suggested_family,
                    'updated_at': datetime.now(timezone.utc)
                }
            }
        ))

print(f"✅ Prepared {len(bulk_ops)} updates")

# Show preview
print(f"\n📝 Preview (first 10 assignments):")
for i, row in df_with_families.head(10).iterrows():
    family = str(row['Suggested Family']).strip().upper()
    print(f"  {row['Item Code / Name'][:50]} → {family}")

# Show family distribution
family_counts = df_with_families['Suggested Family'].value_counts()
print(f"\n📊 Family Distribution (Top 15):")
for family, count in family_counts.head(15).items():
    print(f"  {family}: {count} products")

# Execute if not dry run
if not DRY_RUN:
    if bulk_ops:
        print(f"\n🔧 Executing bulk update...")
        result = db.products.bulk_write(bulk_ops, ordered=False)
        print(f"✅ Updated {result.modified_count} products in database")
        
        # Verify
        lumi_deco_total = db.products.count_documents({
            'collection_slug': 'lumi-deco',
            'is_accessory': {'$ne': True}
        })
        
        lumi_deco_with_family = db.products.count_documents({
            'collection_slug': 'lumi-deco',
            'is_accessory': {'$ne': True},
            'family': {'$exists': True, '$ne': None, '$ne': ''}
        })
        
        print(f"\n📊 LUMI-DECO Family Coverage After Import:")
        print(f"   With family: {lumi_deco_with_family} / {lumi_deco_total} ({lumi_deco_with_family/lumi_deco_total*100:.1f}%)")

# Summary
print("\n" + "=" * 100)
print("SUMMARY")
print("=" * 100)

print(f"\n🎯 Family Import:")
print(f"   - Products to update: {len(bulk_ops)} {'(would be updated)' if DRY_RUN else '(updated)'}")
print(f"   - Unique families: {family_counts.nunique()}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE - No changes committed")
    print("   Review the preview above, then set DRY_RUN = False to execute")
else:
    print("\n✅ IMPORT COMPLETE")

print("=" * 100)
