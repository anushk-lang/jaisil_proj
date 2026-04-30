#!/usr/bin/env python3
"""
Smart migration: Use Excel data + intelligent defaults for unmatched products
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
        'TRIPOD MOUNTED': 'tripod-mounted',
        'SPIKE MOUNTED': 'spike-mounted',
    }
    
    mounting_upper = str(mounting_str).strip().upper()
    return mounting_map.get(mounting_upper, mounting_upper.lower().replace(' ', '-'))


def smart_mounting_default(product_name, current_category):
    """
    Apply intelligent mounting default based on product name and category
    More aggressive defaults to fix misclassified products
    """
    name_lower = product_name.lower() if product_name else ''
    
    # SPOT LIGHT defaults - most are recessed downlights
    if current_category == 'SPOT LIGHT':
        # Explicit keywords take priority
        if 'wall' in name_lower:
            return 'wall-mounted'
        elif 'surface' in name_lower:
            return 'surface-mounted'
        elif 'track' in name_lower and ('track light' in name_lower or 'for track' in name_lower):
            return 'track-mounted'  # Only if explicitly track-related
        # Default: Most spot lights are recessed ceiling fixtures
        else:
            return 'recessed'
    
    # DOWN LIGHT defaults - nearly all are recessed
    elif current_category == 'DOWN LIGHT':
        if 'surface' in name_lower:
            return 'surface-mounted'
        else:
            return 'recessed'
    
    # WALL LIGHT defaults
    elif current_category == 'WALL LIGHT':
        return 'wall-mounted'
    
    # PANEL LIGHT defaults
    elif current_category == 'PANEL LIGHT':
        if 'recess' in name_lower or 'ceiling' in name_lower:
            return 'recessed'
        else:
            return 'surface-mounted'
    
    # FLOOD LIGHT defaults
    elif current_category and 'FLOOD' in current_category:
        if 'pole' in name_lower:
            return 'pole-mounted'
        elif 'ground' in name_lower or 'spike' in name_lower or 'in-ground' in name_lower:
            return 'ground-in-ground'
        else:
            return 'wall-mounted'
    
    # BOLLARD defaults
    elif current_category and 'BOLLARD' in current_category:
        return 'ground-mounted'
    
    # PENDANT/CHANDELIER defaults
    elif current_category and ('PENDANT' in current_category or 'CHANDELIER' in current_category):
        return 'suspended-pendant'
    
    # LINEAR SYSTEM - usually suspended or surface
    elif current_category and 'LINEAR' in current_category:
        if 'suspend' in name_lower or 'pendant' in name_lower:
            return 'suspended-pendant'
        else:
            return 'surface-mounted'
    
    # Keep current if no smart default
    return None


async def smart_migration():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("SMART MIGRATION: Excel Data + Intelligent Defaults")
    print("=" * 80)
    
    # Build Excel mapping
    print("\n[1] Building Excel mapping from all files...")
    
    excel_files = [f for f in glob('/app/*.xlsx') if 'node_modules' not in f]
    excel_mapping = {}
    
    for excel_file in excel_files:
        try:
            df = pd.read_excel(excel_file)
            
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
                
                # MAGNETIC special case
                if 'MAGNETIC' in cat_upper:
                    excel_mapping[code] = {'category': 'MAGNETIC LIGHT', 'mounting': 'magnetic'}
                else:
                    mounting_slug = normalize_mounting(mounting) if mounting else None
                    excel_mapping[code] = {'category': cat_upper, 'mounting': mounting_slug}
        
        except Exception as e:
            print(f"  Error in {os.path.basename(excel_file)}: {e}")
    
    print(f"  Excel mapping: {len(excel_mapping)} codes")
    
    # Process ALL products with smart defaults
    print("\n[2] Applying Excel data + smart defaults to ALL products...")
    
    batch_size = 1000
    skip = 0
    total_updated = 0
    excel_matched = 0
    smart_defaulted = 0
    
    while True:
        products = await db.products.find(
            {},
            {'_id': 1, 'name': 1, 'category': 1, 'mounting_type_slug': 1}
        ).skip(skip).limit(batch_size).to_list(batch_size)
        
        if not products:
            break
        
        for p in products:
            name = p.get('name', '')
            code = extract_code(name)
            current_category = p.get('category')
            current_mounting = p.get('mounting_type_slug')
            
            update_fields = {}
            
            # Strategy 1: Use Excel data if available
            if code and code in excel_mapping:
                info = excel_mapping[code]
                if info['category'] and info['category'] != current_category:
                    update_fields['category'] = info['category']
                if info['mounting'] and info['mounting'] != current_mounting:
                    update_fields['mounting_type_slug'] = info['mounting']
                
                if update_fields:
                    excel_matched += 1
            
            # Strategy 2: Smart defaults for problematic cases
            else:
                name_lower = name.lower() if name else ''
                
                # Fix SPOT LIGHT products incorrectly marked as track-mounted
                # Only keep track-mounted if name explicitly mentions "track"
                if current_category == 'SPOT LIGHT' and current_mounting == 'track-mounted':
                    # Keep track-mounted ONLY if name explicitly says "track"
                    if 'track' not in name_lower:
                        # Apply smart default based on name keywords
                        smart_mounting = smart_mounting_default(name, current_category)
                        if smart_mounting:
                            update_fields['mounting_type_slug'] = smart_mounting
                            smart_defaulted += 1
                
                # Fix DOWN LIGHT products incorrectly marked as track-mounted
                elif current_category == 'DOWN LIGHT' and current_mounting == 'track-mounted':
                    smart_mounting = smart_mounting_default(name, current_category)
                    if smart_mounting:
                        update_fields['mounting_type_slug'] = smart_mounting
                        smart_defaulted += 1
                
                # Fix PANEL LIGHT products incorrectly marked as track-mounted
                elif current_category == 'PANEL LIGHT' and current_mounting == 'track-mounted':
                    smart_mounting = smart_mounting_default(name, current_category)
                    if smart_mounting:
                        update_fields['mounting_type_slug'] = smart_mounting
                        smart_defaulted += 1
            
            # Apply update
            if update_fields:
                await db.products.update_one({'_id': p['_id']}, {'$set': update_fields})
                total_updated += 1
        
        skip += batch_size
        if skip % 10000 == 0:
            print(f"  ... {skip} products processed, {total_updated} updated")
    
    print(f"\n  TOTAL UPDATED: {total_updated}")
    print(f"    Excel matched: {excel_matched}")
    print(f"    Smart defaults: {smart_defaulted}")
    
    # Rebuild mounting_types
    print("\n[3] Rebuilding mounting_types...")
    
    pipeline = [
        {'$match': {'is_accessory': {'$ne': True}, '$or': [{'variant_of': {'$exists': False}}, {'variant_of': None}]}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]
    
    counts = await db.products.aggregate(pipeline).to_list(100)
    
    display = {
        'track-mounted': ('Track Mounted', 1),
        'magnetic': ('Magnetic', 2),
        'recessed': ('Recessed', 3),
        'wall-mounted': ('Wall Mounted', 4),
        'surface-mounted': ('Surface Mounted', 5),
        'pole-mounted': ('Pole Mounted', 6),
        'suspended-pendant': ('Suspended / Pendant', 7),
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
    for d in docs[:10]:
        print(f"    {d['name']}: {d['parent_product_count']}")
    
    # Final verification
    print("\n[4] FINAL VERIFICATION:")
    
    track_cat = await db.products.count_documents({'category': 'TRACK LIGHT', 'variant_of': None})
    mag_cat = await db.products.count_documents({'category': 'MAGNETIC LIGHT', 'variant_of': None})
    spot_cat = await db.products.count_documents({'category': 'SPOT LIGHT', 'variant_of': None})
    
    mag_mount = await db.products.count_documents({'mounting_type_slug': 'magnetic', 'variant_of': None})
    track_mount = await db.products.count_documents({'mounting_type_slug': 'track-mounted', 'variant_of': None})
    recessed_mount = await db.products.count_documents({'mounting_type_slug': 'recessed', 'variant_of': None})
    surface_mount = await db.products.count_documents({'mounting_type_slug': 'surface-mounted', 'variant_of': None})
    
    spot_track = await db.products.count_documents({
        'category': 'SPOT LIGHT',
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    
    print(f"\n  Categories:")
    print(f"    TRACK LIGHT: {track_cat}")
    print(f"    MAGNETIC LIGHT: {mag_cat}")
    print(f"    SPOT LIGHT: {spot_cat}")
    
    print(f"\n  Mounting Types:")
    print(f"    track-mounted: {track_mount}")
    print(f"    magnetic: {mag_mount}")
    print(f"    recessed: {recessed_mount}")
    print(f"    surface-mounted: {surface_mount}")
    
    print(f"\n  Cross-check:")
    print(f"    SPOT LIGHT + track-mounted: {spot_track}")
    
    print("\n" + "=" * 80)
    print("SMART MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(smart_migration())
