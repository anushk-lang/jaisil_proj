#!/usr/bin/env python3
"""
Comprehensive migration: Process ALL products in batches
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
    """Extract product code like LB1096 from name"""
    if not name:
        return None
    match = re.search(r'LB[A-Z]*[0-9]+', name, re.IGNORECASE)
    if match:
        return match.group(0).upper()
    return None


async def migrate_all():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("COMPREHENSIVE MIGRATION - ALL PRODUCTS")
    print("=" * 80)
    
    # Build Excel mapping
    print("\n[1] Building Excel mapping...")
    df = pd.read_excel(EXCEL_FILE)
    
    excel_mapping = {}
    for _, row in df.iterrows():
        item_code = row.get('Item Code')
        category_list = row.get('Category List')
        
        if pd.isna(item_code) or pd.isna(category_list):
            continue
        
        base_code = extract_product_code(str(item_code))
        if not base_code:
            continue
        
        category_upper = str(category_list).strip().upper()
        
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
    
    print(f"  Mapped {len(excel_mapping)} codes")
    print(f"    TRACK LIGHT: {sum(1 for v in excel_mapping.values() if v['category'] == 'TRACK LIGHT')}")
    print(f"    MAGNETIC LIGHT: {sum(1 for v in excel_mapping.values() if v['category'] == 'MAGNETIC LIGHT')}")
    
    # Process ALL products in streaming batches
    print("\n[2] Processing ALL products...")
    
    batch_size = 500
    skip = 0
    total_updated = 0
    track_updated = 0
    magnetic_updated = 0
    
    while True:
        # Fetch batch
        products = await db.products.find(
            {},
            {'_id': 1, 'name': 1, 'category': 1, 'mounting_type_slug': 1}
        ).skip(skip).limit(batch_size).to_list(batch_size)
        
        if not products:
            break
        
        # Process batch
        for product in products:
            name = product.get('name', '')
            code = extract_product_code(name)
            
            if not code or code not in excel_mapping:
                continue
            
            excel_info = excel_mapping[code]
            
            # Build update
            update_fields = {}
            if product.get('category') != excel_info['category']:
                update_fields['category'] = excel_info['category']
            
            if product.get('mounting_type_slug') != excel_info['mounting_type_slug']:
                update_fields['mounting_type_slug'] = excel_info['mounting_type_slug']
            
            if update_fields:
                await db.products.update_one(
                    {'_id': product['_id']},
                    {'$set': update_fields}
                )
                total_updated += 1
                
                if excel_info['category'] == 'TRACK LIGHT':
                    track_updated += 1
                elif excel_info['category'] == 'MAGNETIC LIGHT':
                    magnetic_updated += 1
        
        skip += batch_size
        if skip % 5000 == 0:
            print(f"  ... processed {skip} products")
    
    print(f"\n  UPDATED {total_updated} products")
    print(f"    TRACK LIGHT: {track_updated}")
    print(f"    MAGNETIC LIGHT: {magnetic_updated}")
    
    # Rebuild mounting_types
    print("\n[3] Rebuilding mounting_types...")
    
    pipeline = [
        {
            '$match': {
                'is_accessory': {'$ne': True},
                '$or': [{'variant_of': {'$exists': False}}, {'variant_of': None}]
            }
        },
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]
    
    counts = await db.products.aggregate(pipeline).to_list(100)
    
    display = {
        'track-mounted': ('Track Mounted', 1),
        'magnetic': ('Magnetic', 2),
        'recessed': ('Recessed', 3),
        'wall-mounted': ('Wall Mounted', 4),
        'surface-mounted': ('Surface Mounted', 5),
        'suspended-pendant': ('Suspended / Pendant', 6),
        'pole-mounted': ('Pole Mounted', 7),
        'floor-recessed': ('Floor Recessed', 8),
        'ground-in-ground': ('Ground / In-Ground', 9),
        'ground-mounted': ('Ground Mounted', 10),
    }
    
    await db.mounting_types.delete_many({})
    
    docs = []
    for c in counts:
        slug = c['_id']
        if not slug or slug == 'accessory':
            continue
        
        name, order = display.get(slug, (slug.replace('-', ' ').title(), 99))
        docs.append({
            'slug': slug,
            'name': name,
            'display_order': order,
            'parent_product_count': c['count']
        })
    
    docs.sort(key=lambda x: x['display_order'])
    
    if docs:
        await db.mounting_types.insert_many(docs)
    
    print(f"  Rebuilt {len(docs)} mounting types:")
    for d in docs[:8]:
        print(f"    {d['name']}: {d['parent_product_count']}")
    
    # Final counts
    print("\n[4] Final Verification:")
    
    track_cat = await db.products.count_documents({'category': 'TRACK LIGHT', 'variant_of': None})
    mag_cat = await db.products.count_documents({'category': 'MAGNETIC LIGHT', 'variant_of': None})
    mag_mount = await db.products.count_documents({'mounting_type_slug': 'magnetic', 'variant_of': None})
    track_mount = await db.products.count_documents({'mounting_type_slug': 'track-mounted', 'variant_of': None})
    
    print(f"  TRACK LIGHT category: {track_cat}")
    print(f"  MAGNETIC LIGHT category: {mag_cat}")
    print(f"  Magnetic mounting: {mag_mount}")
    print(f"  Track-mounted: {track_mount}")
    
    print("\n" + "=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(migrate_all())
