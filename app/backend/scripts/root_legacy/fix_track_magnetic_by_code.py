#!/usr/bin/env python3
"""
Migration: Fix categories by matching product codes in names
Pattern: "SERIES CODE - CATEGORY" e.g., "TUBE LB1096 - SPOT LIGHT"
Extract CODE (LB1096) and match with Excel Item Code
"""

import pandas as pd
import asyncio
import os
import re
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv('/app/backend/.env')
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

EXCEL_FILE = '/app/lumibright_items_erp_file.xlsx'


def extract_product_code(name):
    """Extract product code from name like 'TUBE LB1096 - SPOT LIGHT' → 'LB1096'"""
    if not name:
        return None
    
    # Pattern: LB followed by digits, possibly with letters and dots
    match = re.search(r'LB[A-Z]*[0-9]+[A-Z0-9.]*', name, re.IGNORECASE)
    if match:
        return match.group(0).upper()
    return None


async def migrate_by_code():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("MIGRATION: TRACK LIGHT & MAGNETIC LIGHT BY CODE MATCHING")
    print("=" * 80)
    
    # Read Excel and build mapping: CODE_PREFIX → (category, mounting)
    print("\n[1/4] Building Excel mapping...")
    df = pd.read_excel(EXCEL_FILE)
    
    # Build mapping by extracting base code from Item Code
    excel_mapping = {}
    for _, row in df.iterrows():
        item_code = row.get('Item Code')
        category_list = row.get('Category List')
        
        if pd.isna(item_code) or pd.isna(category_list):
            continue
        
        # Extract base code (e.g., LB1096 from LB1096.N.840.PAB.45)
        base_code = extract_product_code(str(item_code))
        if not base_code:
            continue
        
        category_upper = str(category_list).strip().upper()
        
        # Determine correct category and mounting
        if 'TRACK LIGHT' in category_upper and 'MAGNETIC' not in category_upper:
            excel_mapping[base_code] = {
                'category': 'TRACK LIGHT',
                'mounting_type_slug': 'track-mounted'
            }
        elif 'MAGNETIC' in category_upper:
            excel_mapping[base_code] = {
                'category': 'MAGNETIC LIGHT',
                'mounting_type_slug': 'magnetic'
            }
    
    print(f"  ✓ Mapped {len(excel_mapping)} unique product codes")
    track_count = sum(1 for v in excel_mapping.values() if v['category'] == 'TRACK LIGHT')
    magnetic_count = sum(1 for v in excel_mapping.values() if v['category'] == 'MAGNETIC LIGHT')
    print(f"    - TRACK LIGHT: {track_count} codes")
    print(f"    - MAGNETIC LIGHT: {magnetic_count} codes")
    
    # Update database products
    print("\n[2/4] Updating database products...")
    
    updated = 0
    track_updated = 0
    magnetic_updated = 0
    
    # Get all parent products
    cursor = db.products.find(
        {'$or': [{'variant_of': {'$exists': False}}, {'variant_of': None}]},
        {'_id': 1, 'name': 1, 'category': 1, 'mounting_type_slug': 1}
    )
    
    products = await cursor.to_list(10000)
    print(f"  ✓ Found {len(products)} parent products to check")
    
    for product in products:
        name = product.get('name', '')
        code = extract_product_code(name)
        
        if not code or code not in excel_mapping:
            continue
        
        excel_info = excel_mapping[code]
        
        # Check if update needed
        needs_update = False
        update_fields = {}
        
        if product.get('category') != excel_info['category']:
            update_fields['category'] = excel_info['category']
            needs_update = True
        
        if product.get('mounting_type_slug') != excel_info['mounting_type_slug']:
            update_fields['mounting_type_slug'] = excel_info['mounting_type_slug']
            needs_update = True
        
        if needs_update:
            await db.products.update_one(
                {'_id': product['_id']},
                {'$set': update_fields}
            )
            updated += 1
            
            if excel_info['category'] == 'TRACK LIGHT':
                track_updated += 1
            elif excel_info['category'] == 'MAGNETIC LIGHT':
                magnetic_updated += 1
    
    print(f"  ✓ Updated {updated} products")
    print(f"    - TRACK LIGHT: {track_updated}")
    print(f"    - MAGNETIC LIGHT: {magnetic_updated}")
    
    # Rebuild mounting_types
    print("\n[3/4] Rebuilding mounting_types...")
    
    pipeline = [
        {
            '$match': {
                'is_accessory': {'$ne': True},
                '$or': [
                    {'variant_of': {'$exists': False}},
                    {'variant_of': None}
                ]
            }
        },
        {
            '$group': {
                '_id': '$mounting_type_slug',
                'parent_count': {'$sum': 1}
            }
        }
    ]
    
    mounting_counts = await db.products.aggregate(pipeline).to_list(100)
    
    mounting_display = {
        'track-mounted': {'name': 'Track Mounted', 'order': 1},
        'magnetic': {'name': 'Magnetic', 'order': 2},
        'recessed': {'name': 'Recessed', 'order': 3},
        'wall-mounted': {'name': 'Wall Mounted', 'order': 4},
        'surface-mounted': {'name': 'Surface Mounted', 'order': 5},
        'ceiling-mounted': {'name': 'Ceiling Mounted', 'order': 6},
        'suspended-pendant': {'name': 'Suspended / Pendant', 'order': 7},
        'pole-mounted': {'name': 'Pole Mounted', 'order': 8},
        'floor-recessed': {'name': 'Floor Recessed', 'order': 9},
        'ground-in-ground': {'name': 'Ground / In-Ground', 'order': 10},
        'ground-mounted': {'name': 'Ground Mounted', 'order': 11},
        'desk-mounted': {'name': 'Desk Mounted', 'order': 12},
        'facade-mounted': {'name': 'Facade Mounted', 'order': 13},
    }
    
    await db.mounting_types.delete_many({})
    
    mounting_docs = []
    for mc in mounting_counts:
        slug = mc['_id']
        if not slug or slug == 'accessory':
            continue
        
        display_info = mounting_display.get(slug, {
            'name': slug.replace('-', ' ').title(),
            'order': 99
        })
        
        mounting_docs.append({
            'slug': slug,
            'name': display_info['name'],
            'display_order': display_info['order'],
            'parent_product_count': mc['parent_count']
        })
    
    mounting_docs.sort(key=lambda x: x['display_order'])
    
    if mounting_docs:
        await db.mounting_types.insert_many(mounting_docs)
    
    print(f"  ✓ Rebuilt {len(mounting_docs)} mounting types")
    for mt in mounting_docs[:10]:
        print(f"    {mt['name']}: {mt['parent_product_count']} products")
    
    # Verification
    print("\n[4/4] Verification...")
    
    track_light_count = await db.products.count_documents({
        'category': 'TRACK LIGHT',
        'variant_of': None
    })
    
    magnetic_light_count = await db.products.count_documents({
        'category': 'MAGNETIC LIGHT',
        'variant_of': None
    })
    
    magnetic_mounting_count = await db.products.count_documents({
        'mounting_type_slug': 'magnetic',
        'variant_of': None
    })
    
    track_mounted_count = await db.products.count_documents({
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    
    print(f"\n✓ TRACK LIGHT category: {track_light_count} parent products")
    print(f"✓ MAGNETIC LIGHT category: {magnetic_light_count} parent products")
    print(f"✓ Magnetic mounting: {magnetic_mounting_count} parent products")
    print(f"✓ Track-mounted mounting: {track_mounted_count} parent products")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(migrate_by_code())
