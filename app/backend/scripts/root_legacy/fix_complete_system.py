#!/usr/bin/env python3
"""
LUMIBRIGHT COMPLETE SYSTEM FIX
This script fixes the entire product catalog filtering system end-to-end.

ROOT CAUSES ADDRESSED:
1. Products have mounting_type (old) but not mounting_type_slug (new)
2. Excel "Mounting" values need to be mapped to correct slugs
3. STREET LIGHT products need pole-mounted mapping
4. BOLLARD LIGHT products need floor-surface mapping
"""

import asyncio
import os
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

# Excel Mounting → Database Slug Mapping (SOURCE OF TRUTH)
MOUNTING_MAP = {
    'Pole Mounted': 'pole-mounted',
    'Floor Surface': 'floor-surface',
    'Floor Recessed': 'floor-recessed',
    'Ceiling Mounted': 'ceiling-mounted',
    'Celling Mounted': 'ceiling-mounted',  # Typo in Excel
    'Ceiling Recessed': 'ceiling-recessed',
    'Wall Mounted': 'wall-mounted',
    'Wall Recessed': 'wall-recessed',
    'Track Mounted': 'track-mounted',
    'Pendant': 'suspended-pendant',
    'Bracket Mounted': 'bracket-mounted',
    'Spike Mounted': 'spike-mounted',
    'Surface Mounted': 'surface-mounted',
    'Recessed': 'recessed',
    'Table Mounted': 'table-mounted',
    'Shelf Mounted': 'shelf-mounted',
    'Tripod Mounted': 'tripod-mounted',
    'Under Water Recessed': 'underwater-recessed',
    'INGROUND': 'floor-recessed'
}

# Category → Default Mounting Type (for products missing Mounting in Excel)
CATEGORY_DEFAULT_MOUNTING = {
    'STREET LIGHT': 'pole-mounted',
    'BOLLARD LIGHT': 'floor-surface',
    'GARDEN LIGHT': 'floor-surface',
    'UNDERWATER LIGHT': 'underwater-recessed',
    'INGROUND LIGHT': 'floor-recessed',
    'WALL LIGHT': 'wall-mounted',
    'WALL WASHER': 'wall-mounted',
    'PANEL LIGHT': 'ceiling-recessed',
    'DOWN LIGHT': 'ceiling-recessed',
    'PENDANT LIGHT': 'suspended-pendant',
    'TRACK LIGHT': 'track-mounted',
    'SPOT LIGHT': 'ceiling-recessed',  # Default, many variations
    'MAGNETIC LIGHT': 'track-mounted',
    'FLOOD LIGHT': 'bracket-mounted',
    'LINEAR LIGHT': 'suspended-pendant',
    'PROJECTOR LIGHT': 'bracket-mounted',
}


async def main():
    print("=" * 80)
    print("LUMIBRIGHT COMPLETE SYSTEM FIX")
    print("=" * 80)
    
    # Load .env from backend
    from dotenv import load_dotenv
    from pathlib import Path
    load_dotenv(Path(__file__).parent / 'backend' / '.env')
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client['lumibright']
    
    # Step 1: Build mapping from Excel files
    print("\n[STEP 1] Building product mapping from Excel files...")
    
    excel_files = [
        'lumibright_items_erp_file.xlsx',
        'lumiarc_erp_items_list.xlsx',
        'lumibrick_erp_item_list.xlsx',
        'lumideco_products.xlsx',
        'lumiflex_products.xlsx',
        'lumipro_erp_items_list.xlsx',
        'lumiville_erp_items_list.xlsx'
    ]
    
    product_mapping = {}  # item_code → {category, mounting_slug, collection}
    
    for file in excel_files:
        try:
            df = pd.read_excel(file)
            print(f"  Reading {file}: {len(df)} rows")
            
            # Extract collection from filename
            collection_slug = file.replace('_items_erp_file.xlsx', '').replace('_erp_items_list.xlsx', '').replace('_products.xlsx', '').replace('_erp_item_list.xlsx', '')
            
            for idx, row in df.iterrows():
                item_code = row.get('Item Code')
                category = row.get('Category List')
                mounting_excel = row.get('Mounting')
                
                if pd.notna(item_code) and pd.notna(category):
                    mounting_slug = None
                    
                    # Map Excel mounting to slug
                    if pd.notna(mounting_excel) and mounting_excel in MOUNTING_MAP:
                        mounting_slug = MOUNTING_MAP[mounting_excel]
                    # Use category default if no mounting
                    elif category in CATEGORY_DEFAULT_MOUNTING:
                        mounting_slug = CATEGORY_DEFAULT_MOUNTING[category]
                    
                    product_mapping[str(item_code).strip()] = {
                        'category': category.strip(),
                        'mounting_slug': mounting_slug,
                        'collection_slug': collection_slug
                    }
        except Exception as e:
            print(f"  Error reading {file}: {e}")
    
    print(f"\n  ✓ Mapped {len(product_mapping)} products from Excel")
    
    # Step 2: Update database products
    print("\n[STEP 2] Updating database products with correct mounting_type_slug...")
    
    updated_count = 0
    not_found_count = 0
    
    # Get all parent products from database
    cursor = db.products.find(
        {"variant_of": None},
        {"_id": 1, "sku": 1, "name": 1, "mounting_type": 1, "category": 1}
    )
    
    async for product in cursor:
        sku = product.get('sku', '')
        category = product.get('category', '')
        old_mounting = product.get('mounting_type', '')
        
        # Try to find mapping by SKU
        mapping = product_mapping.get(sku)
        
        if mapping:
            # Use Excel mapping
            new_mounting_slug = mapping['mounting_slug']
        elif category in CATEGORY_DEFAULT_MOUNTING:
            # Use category default
            new_mounting_slug = CATEGORY_DEFAULT_MOUNTING[category]
        elif old_mounting:
            # Try to convert old mounting_type to slug
            new_mounting_slug = old_mounting  # Already in slug format hopefully
        else:
            not_found_count += 1
            continue
        
        # Update the product
        if new_mounting_slug:
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": {
                    "mounting_type_slug": new_mounting_slug,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }}
            )
            updated_count += 1
            
            if updated_count % 500 == 0:
                print(f"    Updated {updated_count} products...")
    
    print(f"\n  ✓ Updated {updated_count} products")
    print(f"  ! {not_found_count} products couldn't be mapped")
    
    # Step 3: Verify the fix
    print("\n[STEP 3] Verifying data corrections...")
    
    # Check pole-mounted
    pole_count = await db.products.count_documents({
        'mounting_type_slug': 'pole-mounted',
        'variant_of': None
    })
    print(f"  Pole-mounted products: {pole_count}")
    
    # Check pole-mounted categories
    pole_cats = await db.products.aggregate([
        {'$match': {'mounting_type_slug': 'pole-mounted', 'variant_of': None}},
        {'$group': {'_id': '$category', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    if pole_cats:
        print("  Categories in pole-mounted:")
        for pc in pole_cats:
            print(f"    {pc['_id']}: {pc['count']} products")
    
    # Check bollards
    bollard_count = await db.products.count_documents({
        'category': 'BOLLARD LIGHT',
        'variant_of': None
    })
    print(f"\n  Total BOLLARD LIGHT products: {bollard_count}")
    
    bollard_mountings = await db.products.aggregate([
        {'$match': {'category': 'BOLLARD LIGHT', 'variant_of': None}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    if bollard_mountings:
        print("  BOLLARD mounting types:")
        for bm in bollard_mountings:
            print(f"    {bm['_id']}: {bm['count']} products")
    
    print("\n[STEP 4] Updating mounting_types collection counts...")
    
    # Recalculate all mounting type counts
    all_mounting_slugs = await db.products.distinct('mounting_type_slug', {'variant_of': None})
    
    for slug in all_mounting_slugs:
        if slug:
            count = await db.products.count_documents({
                'mounting_type_slug': slug,
                'variant_of': None
            })
            
            await db.mounting_types.update_one(
                {'slug': slug},
                {
                    '$set': {
                        'parent_product_count': count,
                        'updated_at': datetime.now(timezone.utc).isoformat()
                    }
                },
                upsert=True
            )
    
    print(f"  ✓ Updated counts for {len([s for s in all_mounting_slugs if s])} mounting types")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE ✓")
    print("=" * 80)
    
    client.close()

if __name__ == '__main__':
    asyncio.run(main())
