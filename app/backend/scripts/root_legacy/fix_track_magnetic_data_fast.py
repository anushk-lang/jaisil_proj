#!/usr/bin/env python3
"""
Fast migration: Fix Track Light and Magnetic Light categories and mounting types
"""

import pandas as pd
import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import UpdateOne

load_dotenv('/app/backend/.env')
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

EXCEL_FILE = '/app/lumibright_items_erp_file.xlsx'


async def migrate_data():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("FAST MIGRATION: TRACK LIGHT & MAGNETIC LIGHT")
    print("=" * 80)
    
    # Read Excel
    print("\n[1/4] Reading Excel...")
    df = pd.read_excel(EXCEL_FILE)
    print(f"  ✓ Loaded {len(df)} rows")
    
    # Build updates for bulk operation
    print("\n[2/4] Preparing bulk updates...")
    bulk_operations = []
    
    track_light_items = set()
    magnetic_light_items = set()
    
    for _, row in df.iterrows():
        item_code = row.get('Item Code')
        if pd.isna(item_code):
            continue
        
        item_code = str(item_code).strip()
        category_list = row.get('Category List')
        
        if pd.isna(category_list):
            continue
        
        category_upper = str(category_list).strip().upper()
        
        # TRACK LIGHT products
        if 'TRACK LIGHT' in category_upper and 'MAGNETIC' not in category_upper:
            track_light_items.add(item_code)
            bulk_operations.append(
                UpdateOne(
                    {'sku': item_code},
                    {'$set': {
                        'category': 'TRACK LIGHT',
                        'mounting_type_slug': 'track-mounted'
                    }},
                    upsert=False
                )
            )
        
        # MAGNETIC LIGHT products
        elif 'MAGNETIC' in category_upper:
            magnetic_light_items.add(item_code)
            bulk_operations.append(
                UpdateOne(
                    {'sku': item_code},
                    {'$set': {
                        'category': 'MAGNETIC LIGHT',
                        'mounting_type_slug': 'magnetic'
                    }},
                    upsert=False
                )
            )
    
    print(f"  ✓ Prepared {len(bulk_operations)} updates")
    print(f"    - TRACK LIGHT: {len(track_light_items)} items")
    print(f"    - MAGNETIC LIGHT: {len(magnetic_light_items)} items")
    
    # Execute bulk update
    print("\n[3/4] Executing bulk update...")
    if bulk_operations:
        result = await db.products.bulk_write(bulk_operations, ordered=False)
        print(f"  ✓ Matched: {result.matched_count}")
        print(f"  ✓ Modified: {result.modified_count}")
    
    # Rebuild mounting_types collection
    print("\n[4/4] Rebuilding mounting_types collection...")
    
    # Get counts by mounting type (parent products only)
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
    
    # Define display info
    mounting_display = {
        'track-mounted': {'name': 'Track Mounted', 'order': 1},
        'magnetic': {'name': 'Magnetic', 'order': 2},
        'recessed': {'name': 'Recessed', 'order': 3},
        'wall-mounted': {'name': 'Wall Mounted', 'order': 4},
        'surface-mounted': {'name': 'Surface Mounted', 'order': 5},
        'ceiling-mounted': {'name': 'Ceiling Mounted', 'order': 6},
        'suspended-pendant': {'name': 'Suspended / Pendant', 'order': 7},
        'pole-mounted': {'name': 'Pole Mounted', 'order': 8},
        'floor-mounted': {'name': 'Floor Mounted', 'order': 9},
        'floor-recessed': {'name': 'Floor Recessed', 'order': 10},
        'ground-mounted': {'name': 'Ground Mounted', 'order': 11},
        'ground-in-ground': {'name': 'Ground / In-Ground', 'order': 12},
        'desk-mounted': {'name': 'Desk Mounted', 'order': 13},
        'facade-mounted': {'name': 'Facade Mounted', 'order': 14},
    }
    
    # Clear and rebuild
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
    
    # Sort by display order
    mounting_docs.sort(key=lambda x: x['display_order'])
    
    if mounting_docs:
        await db.mounting_types.insert_many(mounting_docs)
    
    print(f"  ✓ Rebuilt mounting_types: {len(mounting_docs)} types")
    
    # Show key mounting types
    for mt in mounting_docs[:5]:
        print(f"    {mt['name']}: {mt['parent_product_count']} products")
    
    # Verification
    print("\n" + "=" * 80)
    print("VERIFICATION")
    print("=" * 80)
    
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
    print(f"✓ Magnetic mounting type: {magnetic_mounting_count} parent products")
    print(f"✓ Track-mounted mounting type: {track_mounted_count} parent products")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(migrate_data())
