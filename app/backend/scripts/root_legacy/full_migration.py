#!/usr/bin/env python3
"""
COMPREHENSIVE MIGRATION: Update ALL products with correct category AND mounting from Excel
"""

import pandas as pd
import asyncio
import os
import re
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from glob import glob

load_dotenv('/app/backend/.env')
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'lumibright_cms')


def extract_code(name):
    if not name:
        return None
    match = re.search(r'LB[A-Z]*[0-9]+', str(name), re.IGNORECASE)
    return match.group(0).upper() if match else None


def normalize_mounting(mounting_str):
    if pd.isna(mounting_str) or not mounting_str:
        return None
    
    mounting_map = {
        'TRACK MOUNTED': 'track-mounted',
        'WALL MOUNTED': 'wall-mounted',
        'CEILING MOUNTED': 'ceiling-mounted',
        'SURFACE MOUNTED': 'surface-mounted',
        'FLOOR MOUNTED': 'floor-mounted',
        'RECESSED': 'recessed',
        'CEILING RECESSED': 'recessed',
        'FLOOR RECESSED': 'floor-recessed',
        'GROUND MOUNTED': 'ground-mounted',
        'GROUND / IN-GROUND': 'ground-in-ground',
        'POLE MOUNTED': 'pole-mounted',
        'SUSPENDED': 'suspended-pendant',
        'PENDANT': 'suspended-pendant',
        'SUSPENDED / PENDANT': 'suspended-pendant',
        'DESK MOUNTED': 'desk-mounted',
        'FACADE MOUNTED': 'facade-mounted',
    }
    
    mounting_upper = str(mounting_str).strip().upper()
    return mounting_map.get(mounting_upper, mounting_upper.lower().replace(' ', '-'))


async def full_migration():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("FULL MIGRATION: ALL PRODUCTS, ALL CATEGORIES, ALL MOUNTING TYPES")
    print("=" * 80)
    
    # Process all Excel files
    excel_files = [f for f in glob('/app/*.xlsx') if 'node_modules' not in f]
    
    print(f"\n[1] Processing {len(excel_files)} Excel files...")
    
    mapping = {}
    
    for excel_file in excel_files:
        fname = os.path.basename(excel_file)
        print(f"  Reading: {fname}...")
        
        try:
            df = pd.read_excel(excel_file)
            
            # Find columns
            cat_col = next((c for c in df.columns if 'category' in str(c).lower()), None)
            mount_col = next((c for c in df.columns if 'mounting' in str(c).lower()), None)
            code_col = next((c for c in df.columns if 'item' in str(c).lower() and 'code' in str(c).lower()), None)
            
            if not cat_col or not code_col:
                continue
            
            for _, row in df.iterrows():
                item_code = row.get(code_col)
                category = row.get(cat_col)
                mounting = row.get(mount_col) if mount_col else None
                
                if pd.isna(item_code) or pd.isna(category):
                    continue
                
                code = extract_code(str(item_code))
                if not code:
                    continue
                
                cat_upper = str(category).strip().upper()
                
                # Handle MAGNETIC special case
                if 'MAGNETIC' in cat_upper:
                    mapping[code] = {
                        'category': 'MAGNETIC LIGHT',
                        'mounting_type_slug': 'magnetic'
                    }
                else:
                    # For all other products, use Excel category and mounting
                    mounting_slug = normalize_mounting(mounting) if mounting else None
                    mapping[code] = {
                        'category': cat_upper,
                        'mounting_type_slug': mounting_slug
                    }
            
            print(f"    Processed {len(df)} rows")
        
        except Exception as e:
            print(f"    Error: {e}")
    
    print(f"\n  TOTAL MAPPED: {len(mapping)} unique codes")
    
    # Stats
    track_light = sum(1 for v in mapping.values() if v['category'] == 'TRACK LIGHT')
    magnetic_light = sum(1 for v in mapping.values() if v['category'] == 'MAGNETIC LIGHT')
    spot_light = sum(1 for v in mapping.values() if v['category'] == 'SPOT LIGHT')
    
    print(f"    TRACK LIGHT: {track_light}")
    print(f"    MAGNETIC LIGHT: {magnetic_light}")
    print(f"    SPOT LIGHT: {spot_light}")
    
    # Apply to ALL products
    print("\n[2] Updating ALL products in database...")
    
    batch_size = 1000
    skip = 0
    total_updated = 0
    
    while True:
        products = await db.products.find({}, {'_id': 1, 'name': 1}).skip(skip).limit(batch_size).to_list(batch_size)
        
        if not products:
            break
        
        for p in products:
            code = extract_code(p.get('name', ''))
            if code and code in mapping:
                info = mapping[code]
                update_fields = {}
                
                if info['category']:
                    update_fields['category'] = info['category']
                if info['mounting_type_slug']:
                    update_fields['mounting_type_slug'] = info['mounting_type_slug']
                
                if update_fields:
                    await db.products.update_one({'_id': p['_id']}, {'$set': update_fields})
                    total_updated += 1
        
        skip += batch_size
        if skip % 10000 == 0:
            print(f"  ... {skip} products processed, {total_updated} updated so far")
    
    print(f"\n  TOTAL UPDATED: {total_updated} products")
    
    # Rebuild mounting_types
    print("\n[3] Rebuilding mounting_types collection...")
    
    pipeline = [
        {'$match': {'is_accessory': {'$ne': True}, '$or': [{'variant_of': {'$exists': False}}, {'variant_of': None}]}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]
    
    counts = await db.products.aggregate(pipeline).to_list(100)
    
    display = {
        'track-mounted': ('Track Mounted', 1), 'magnetic': ('Magnetic', 2),
        'recessed': ('Recessed', 3), 'wall-mounted': ('Wall Mounted', 4),
        'surface-mounted': ('Surface Mounted', 5), 'pole-mounted': ('Pole Mounted', 6),
        'suspended-pendant': ('Suspended / Pendant', 7), 'floor-recessed': ('Floor Recessed', 8),
        'ground-in-ground': ('Ground / In-Ground', 9), 'ground-mounted': ('Ground Mounted', 10),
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
    
    # Final verification
    print("\n[4] FINAL VERIFICATION:")
    
    track_cat = await db.products.count_documents({'category': 'TRACK LIGHT', 'variant_of': None})
    mag_cat = await db.products.count_documents({'category': 'MAGNETIC LIGHT', 'variant_of': None})
    spot_cat = await db.products.count_documents({'category': 'SPOT LIGHT', 'variant_of': None})
    
    mag_mount = await db.products.count_documents({'mounting_type_slug': 'magnetic', 'variant_of': None})
    track_mount = await db.products.count_documents({'mounting_type_slug': 'track-mounted', 'variant_of': None})
    surface_mount = await db.products.count_documents({'mounting_type_slug': 'surface-mounted', 'variant_of': None})
    
    print(f"\n  Categories:")
    print(f"    TRACK LIGHT: {track_cat}")
    print(f"    MAGNETIC LIGHT: {mag_cat}")
    print(f"    SPOT LIGHT: {spot_cat}")
    
    print(f"\n  Mounting Types:")
    print(f"    track-mounted: {track_mount}")
    print(f"    magnetic: {mag_mount}")
    print(f"    surface-mounted: {surface_mount}")
    
    # Check SPOT LIGHT with track-mounted
    spot_track = await db.products.count_documents({
        'category': 'SPOT LIGHT',
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    print(f"\n  SPOT LIGHT + track-mounted: {spot_track} (should be ~28)")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(full_migration())
