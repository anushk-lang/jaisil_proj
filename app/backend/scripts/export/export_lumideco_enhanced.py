#!/usr/bin/env python3
"""
Create a summary sheet with category groupings to help team review
"""

import os
import pandas as pd
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("CREATING ENHANCED EXCEL WITH MULTIPLE SHEETS")
print("=" * 70)

# Get products without families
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

# Prepare main data
data = []
for p in products:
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
        'Suggested Family': '',
        'Notes': ''
    })

df_main = pd.DataFrame(data)

# Create summary by category
summary_data = []
for category in df_main['Category'].unique():
    if pd.notna(category):
        count = len(df_main[df_main['Category'] == category])
        summary_data.append({
            'Category': category,
            'Product Count': count,
            'Percentage': f"{count/len(df_main)*100:.1f}%"
        })

df_summary = pd.DataFrame(summary_data).sort_values('Product Count', ascending=False)

# Export to Excel with multiple sheets
output_file = '/app/LUMIDECO_MISSING_FAMILIES.xlsx'
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    # Sheet 1: Main list (all products)
    df_main.to_excel(writer, sheet_name='All Products', index=False)
    
    # Sheet 2: Summary by category
    df_summary.to_excel(writer, sheet_name='Summary', index=False)
    
    # Sheet 3-N: Products grouped by category
    for category in df_main['Category'].unique():
        if pd.notna(category) and category:
            df_category = df_main[df_main['Category'] == category]
            # Clean sheet name (Excel has 31 char limit)
            sheet_name = str(category)[:31]
            df_category.to_excel(writer, sheet_name=sheet_name, index=False)

print(f"\n✅ Enhanced Excel created: {output_file}")
print(f"📋 Contains {len(df_main)} products across multiple sheets:")
print(f"   - 'All Products': Complete list")
print(f"   - 'Summary': Category breakdown")
print(f"   - Individual category sheets for easier review")

print("\n" + "=" * 70)
