#!/usr/bin/env python3
"""
Export LUMI-DECO products without families to Excel for team review
"""

import os
import pandas as pd
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("EXPORTING LUMI-DECO PRODUCTS WITHOUT FAMILIES")
print("=" * 100)

# Get lumi-deco products without families
products = list(db.products.find({
    'collection_slug': 'lumi-deco',
    'is_accessory': {'$ne': True},
    '$or': [{'family': None}, {'family': ''}]
}, {
    'product_id': 1,
    'name': 1,
    'base_code': 1,
    'category': 1,
    'product_type': 1,
    'power': 1,
    'cct': 1,
    'finish': 1,
    'mounting_type': 1,
    'primary_image': 1,
    'images': 1,
    '_id': 0
}).sort('name', 1))

print(f"\n📊 Found {len(products)} products without families")

# Prepare data for Excel
data = []
for p in products:
    # Get image URL for reference
    img = p.get('primary_image', '')
    if not img and p.get('images'):
        img = p.get('images', [])[0] if p.get('images') else ''
    
    data.append({
        'Item Code / Name': p.get('name', ''),
        'Product ID': p.get('product_id', ''),
        'Base Code': p.get('base_code', ''),
        'Category': p.get('category', ''),
        'Product Type': p.get('product_type', ''),
        'Power': p.get('power', ''),
        'CCT': p.get('cct', ''),
        'Finish': p.get('finish', ''),
        'Mounting Type': p.get('mounting_type', ''),
        'Image URL': img[:100] if img else '',
        'Suggested Family': '',  # Empty column for team to fill
        'Notes': ''  # Empty column for team notes
    })

# Create DataFrame
df = pd.DataFrame(data)

# Export to Excel
output_file = '/app/LUMIDECO_MISSING_FAMILIES.xlsx'
df.to_excel(output_file, index=False, sheet_name='Missing Families')

print(f"\n✅ Excel file created: {output_file}")
print(f"📋 Columns included:")
for col in df.columns:
    print(f"   - {col}")

print(f"\n📊 Statistics:")
print(f"   Total products: {len(df)}")
print(f"   Unique categories: {df['Category'].nunique()}")
print(f"   Unique product types: {df['Product Type'].nunique()}")

# Show category breakdown
print(f"\n📈 Breakdown by Category (Top 10):")
category_counts = df['Category'].value_counts().head(10)
for cat, count in category_counts.items():
    print(f"   {cat}: {count} products")

# Show samples
print(f"\n📝 Sample entries (first 10):")
for i, row in df.head(10).iterrows():
    print(f"{i+1}. {row['Item Code / Name'][:60]}")
    print(f"   Category: {row['Category']} | Type: {row['Product Type']}")

print("\n" + "=" * 100)
print(f"EXPORT COMPLETE - File ready for team review")
print(f"Location: {output_file}")
print("=" * 100)

print(f"\n💡 INSTRUCTIONS FOR YOUR TEAM:")
print(f"   1. Open {output_file}")
print(f"   2. Review the 'Item Code / Name' and product details")
print(f"   3. Fill in the 'Suggested Family' column with the correct series/family name")
print(f"   4. Add any notes in the 'Notes' column")
print(f"   5. Return the completed file")
print(f"   6. I'll import the families back into the database")
