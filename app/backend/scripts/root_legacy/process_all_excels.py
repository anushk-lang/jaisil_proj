#!/usr/bin/env python3
"""
Process ALL Excel files to build complete product mapping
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


async def process_all_excels():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("PROCESS ALL EXCEL FILES")
    print("=" * 80)
    
    # Find all Excel files
    excel_files = glob('/app/*.xlsx')
    excel_files = [f for f in excel_files if 'node_modules' not in f]
    
    print(f"\nFound {len(excel_files)} Excel files")
    
    # Build comprehensive mapping
    mapping = {}
    
    for excel_file in excel_files:
        print(f"\nProcessing: {os.path.basename(excel_file)}")
        
        try:
            df = pd.read_excel(excel_file)
            
            # Look for category and mounting columns (they might have different names)
            category_col = None
            mounting_col = None
            item_code_col = None
            
            for col in df.columns:
                col_lower = str(col).lower()
                if 'category' in col_lower and not category_col:
                    category_col = col
                if 'mounting' in col_lower and not mounting_col:
                    mounting_col = col
                if 'item' in col_lower and 'code' in col_lower:
                    item_code_col = col
            
            if not category_col:
                print(f"  ⚠ No category column found, skipping")
                continue
            
            print(f"  Columns: category={category_col}, mounting={mounting_col}, item_code={item_code_col}")
            print(f"  Rows: {len(df)}")
            
            # Process rows
            for _, row in df.iterrows():
                item_code = row.get(item_code_col) if item_code_col else None
                category = row.get(category_col)
                mounting = row.get(mounting_col) if mounting_col else None
                
                if pd.isna(item_code) or pd.isna(category):
                    continue
                
                code = extract_code(str(item_code))
                if not code:
                    continue
                
                cat_upper = str(category).strip().upper()
                
                # TRACK LIGHT
                if 'TRACK LIGHT' in cat_upper and 'MAGNETIC' not in cat_upper:
                    mapping[code] = {'category': 'TRACK LIGHT', 'mounting': 'track-mounted'}
                
                # MAGNETIC LIGHT
                elif 'MAGNETIC' in cat_upper:
                    mapping[code] = {'category': 'MAGNETIC LIGHT', 'mounting': 'magnetic'}
        
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    print(f"\n" + "=" * 80)
    print(f"TOTAL MAPPED: {len(mapping)} unique codes")
    track_cnt = sum(1 for v in mapping.values() if v['category'] == 'TRACK LIGHT')
    mag_cnt = sum(1 for v in mapping.values() if v['category'] == 'MAGNETIC LIGHT')
    print(f"  TRACK LIGHT: {track_cnt}")
    print(f"  MAGNETIC LIGHT: {mag_cnt}")
    print("=" * 80)
    
    # Apply to database
    print("\n[UPDATING DATABASE]")
    
    batch = 1000
    skip = 0
    updated = 0
    track_upd = 0
    mag_upd = 0
    
    while True:
        products = await db.products.find({}, {'_id': 1, 'name': 1}).skip(skip).limit(batch).to_list(batch)
        if not products:
            break
        
        for p in products:
            code = extract_code(p.get('name', ''))
            if code and code in mapping:
                info = mapping[code]
                await db.products.update_one(
                    {'_id': p['_id']},
                    {'$set': {'category': info['category'], 'mounting_type_slug': info['mounting']}}
                )
                updated += 1
                if info['category'] == 'TRACK LIGHT':
                    track_upd += 1
                elif info['category'] == 'MAGNETIC LIGHT':
                    mag_upd += 1
        
        skip += batch
        if skip % 5000 == 0:
            print(f"  ... {skip} products processed")
    
    print(f"\nUpdated {updated} products (TRACK: {track_upd}, MAGNETIC: {mag_upd})")
    
    # Rebuild mounting types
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
    }
    
    await db.mounting_types.delete_many({})
    docs = [{'slug': c['_id'], 'name': display.get(c['_id'], (c['_id'].replace('-',' ').title(),99))[0], 
             'display_order': display.get(c['_id'],(c['_id'],99))[1], 'parent_product_count': c['count']} 
            for c in counts if c['_id'] and c['_id'] != 'accessory']
    docs.sort(key=lambda x: x['display_order'])
    
    if docs:
        await db.mounting_types.insert_many(docs)
        print(f"\nRebuilt mounting_types: {len(docs)} types")
        for d in docs[:6]:
            print(f"  {d['name']}: {d['parent_product_count']}")
    
    # Final verification
    track_cat = await db.products.count_documents({'category': 'TRACK LIGHT', 'variant_of': None})
    mag_cat = await db.products.count_documents({'category': 'MAGNETIC LIGHT', 'variant_of': None})
    mag_mount = await db.products.count_documents({'mounting_type_slug': 'magnetic', 'variant_of': None})
    track_mount = await db.products.count_documents({'mounting_type_slug': 'track-mounted', 'variant_of': None})
    
    print(f"\nFINAL COUNTS:")
    print(f"  TRACK LIGHT category: {track_cat} parent products")
    print(f"  MAGNETIC LIGHT category: {mag_cat} parent products")
    print(f"  Magnetic mounting: {mag_mount} parent products")
    print(f"  Track-mounted: {track_mount} parent products")
    
    print("\n" + "=" * 80)
    print("DONE!")
    print("=" * 80)
    
    client.close()

asyncio.run(process_all_excels())
