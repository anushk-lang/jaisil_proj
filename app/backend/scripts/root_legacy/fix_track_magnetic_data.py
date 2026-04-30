#!/usr/bin/env python3
"""
Fix Track Light and Magnetic Light data structure.

User Requirements:
1. TRACK LIGHT is a product CATEGORY (not just a mounting type)
2. MAGNETIC LIGHT is a product CATEGORY with its own MAGNETIC mounting type
3. Only TRACK LIGHT products should have mounting_type_slug: "track-mounted"
4. MAGNETIC LIGHT products should have mounting_type_slug: "magnetic"
"""

import pandas as pd
import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

load_dotenv('/app/backend/.env')
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

# Excel file path
EXCEL_FILE = '/app/lumibright_items_erp_file.xlsx'


def normalize_category(cat_str):
    """Normalize category string"""
    if pd.isna(cat_str) or not cat_str:
        return None
    return str(cat_str).strip().upper()


def normalize_mounting(mounting_str):
    """Convert Excel 'Mounting' field to mounting_type_slug"""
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


async def migrate_data():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("TRACK LIGHT & MAGNETIC LIGHT DATA MIGRATION")
    print("=" * 80)
    
    # Read Excel file
    print("\n[1/5] Reading Excel file...")
    df = pd.read_excel(EXCEL_FILE)
    print(f"  ✓ Loaded {len(df)} rows from Excel")
    
    # Create mapping: Item Code → (Category, Mounting)
    print("\n[2/5] Creating category and mounting mapping from Excel...")
    excel_data = {}
    
    for _, row in df.iterrows():
        item_code = row.get('Item Code')
        if pd.isna(item_code):
            continue
        
        item_code = str(item_code).strip()
        category = normalize_category(row.get('Category List'))
        mounting = normalize_mounting(row.get('Mounting'))
        
        # Special handling for MAGNETIC LIGHT
        if category and 'MAGNETIC' in category:
            mounting = 'magnetic'  # Override: all magnetic products get magnetic mounting
        
        excel_data[item_code] = {
            'category': category,
            'mounting_type_slug': mounting
        }
    
    print(f"  ✓ Mapped {len(excel_data)} unique item codes")
    
    # Sample check
    track_light_count = sum(1 for v in excel_data.values() if v['category'] == 'TRACK LIGHT')
    magnetic_light_count = sum(1 for v in excel_data.values() if v['category'] and 'MAGNETIC' in v['category'])
    spot_light_count = sum(1 for v in excel_data.values() if v['category'] == 'SPOT LIGHT')
    
    print(f"  ✓ TRACK LIGHT in Excel: {track_light_count}")
    print(f"  ✓ MAGNETIC LIGHT in Excel: {magnetic_light_count}")
    print(f"  ✓ SPOT LIGHT in Excel: {spot_light_count}")
    
    # Update products in database
    print("\n[3/5] Updating products in database...")
    
    updated_count = 0
    not_found_count = 0
    track_light_updated = 0
    magnetic_updated = 0
    
    # Process in batches
    batch_size = 100
    item_codes = list(excel_data.keys())
    
    for i in range(0, len(item_codes), batch_size):
        batch = item_codes[i:i+batch_size]
        
        for item_code in batch:
            excel_info = excel_data[item_code]
            
            # Find product by SKU (try exact match first, then partial)
            product = await db.products.find_one({'sku': item_code})
            
            if not product:
                # Try partial match (variant SKUs might have suffixes)
                product = await db.products.find_one({'sku': {'$regex': f'^{item_code}', '$options': 'i'}})
            
            if not product:
                not_found_count += 1
                continue
            
            # Prepare update
            update_fields = {}
            
            if excel_info['category']:
                update_fields['category'] = excel_info['category']
            
            if excel_info['mounting_type_slug']:
                update_fields['mounting_type_slug'] = excel_info['mounting_type_slug']
            
            if update_fields:
                # Update the product
                await db.products.update_one(
                    {'_id': product['_id']},
                    {'$set': update_fields}
                )
                updated_count += 1
                
                # Track specific categories
                if excel_info['category'] == 'TRACK LIGHT':
                    track_light_updated += 1
                elif excel_info['category'] and 'MAGNETIC' in excel_info['category']:
                    magnetic_updated += 1
        
        if (i + batch_size) % 1000 == 0:
            print(f"  ... processed {i + batch_size} items")
    
    print(f"  ✓ Updated {updated_count} products")
    print(f"  ✓ TRACK LIGHT category added/updated: {track_light_updated} products")
    print(f"  ✓ MAGNETIC mounting type set: {magnetic_updated} products")
    print(f"  ⚠ Not found in DB: {not_found_count} items")
    
    # Rebuild mounting_types collection to include "magnetic"
    print("\n[4/5] Rebuilding mounting_types collection...")
    
    # Get all distinct mounting type slugs from products (parent only)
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
    
    # Define display names and order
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
    
    # Clear and rebuild mounting_types collection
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
    
    if mounting_docs:
        await db.mounting_types.insert_many(mounting_docs)
    
    print(f"  ✓ Rebuilt mounting_types collection with {len(mounting_docs)} types")
    
    # Show magnetic specifically
    magnetic_doc = next((d for d in mounting_docs if d['slug'] == 'magnetic'), None)
    if magnetic_doc:
        print(f"  ✓ NEW: Magnetic mounting type added with {magnetic_doc['parent_product_count']} products")
    
    # Verify TRACK LIGHT category
    print("\n[5/5] Verification...")
    
    track_light_count = await db.products.count_documents({
        'category': 'TRACK LIGHT',
        'variant_of': None
    })
    print(f"  ✓ TRACK LIGHT category: {track_light_count} parent products")
    
    magnetic_category_count = await db.products.count_documents({
        'category': 'MAGNETIC LIGHT',
        'variant_of': None
    })
    magnetic_mounting_count = await db.products.count_documents({
        'mounting_type_slug': 'magnetic',
        'variant_of': None
    })
    print(f"  ✓ MAGNETIC LIGHT category: {magnetic_category_count} parent products")
    print(f"  ✓ Products with magnetic mounting: {magnetic_mounting_count} parent products")
    
    track_mounted_count = await db.products.count_documents({
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    print(f"  ✓ Products with track-mounted: {track_mounted_count} parent products")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(migrate_data())
