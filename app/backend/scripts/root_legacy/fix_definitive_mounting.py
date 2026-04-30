#!/usr/bin/env python3
"""
DEFINITIVE FIX - Clear ALL old mounting_type data and set ONLY mounting_type_slug
This addresses the core issue: products have BOTH mounting_type (old, wrong) and mounting_type_slug (new, correct)
"""

import asyncio
import os
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / 'backend' / '.env')

# Excel Mounting → Database Slug Mapping
MOUNTING_MAP = {
    'Pole Mounted': 'pole-mounted',
    'Floor Surface': 'floor-surface',
    'Floor Recessed': 'floor-recessed',
    'Ceiling Mounted': 'ceiling-mounted',
    'Celling Mounted': 'ceiling-mounted',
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

# Category → Mounting (INTELLIGENT DEFAULTS based on product type)
CATEGORY_TO_MOUNTING = {
    'STREET LIGHT': 'pole-mounted',
    'BOLLARD LIGHT': 'floor-surface',
    'GARDEN LIGHT': 'spike-mounted',
    'UNDERWATER LIGHT': 'underwater-recessed',
    'INGROUND LIGHT': 'floor-recessed',
    'WALL LIGHT': 'wall-mounted',
    'WALL WASHER': 'wall-mounted',
    'PANEL LIGHT': 'ceiling-recessed',
    'DOWN LIGHT': 'ceiling-recessed',
    'DOWNLIGHT': 'ceiling-recessed',
    'PENDANT LIGHT': 'suspended-pendant',
    'TRACK LIGHT': 'track-mounted',
    'SPOT LIGHT': 'ceiling-recessed',
    'MAGNETIC LIGHT': 'track-mounted',
    'FLOOD LIGHT': 'bracket-mounted',
    'LINEAR LIGHT': 'suspended-pendant',
    'PROJECTOR LIGHT': 'bracket-mounted',
    'INDUSTRIAL LIGHT': 'bracket-mounted',
}


async def main():
    print("=" * 90)
    print("DEFINITIVE MOUNTING TYPE FIX")
    print("=" * 90)
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client['lumibright']
    
    # Step 1: Build SKU→Mounting map from Excel
    print("\n[STEP 1] Building SKU mapping from ALL Excel files...")
    
    excel_files = [
        ('lumibright_items_erp_file.xlsx', 'lumibright'),
        ('lumiarc_erp_items_list.xlsx', 'lumiarc'),
        ('lumibrick_erp_item_list.xlsx', 'lumibrick'),
        ('lumideco_products.xlsx', 'lumideco'),
        ('lumiflex_products.xlsx', 'lumiflex'),
        ('lumipro_erp_items_list.xlsx', 'lumipro'),
        ('lumiville_erp_items_list.xlsx', 'lumiville')
    ]
    
    sku_to_mounting = {}  # sku → mounting_slug
    sku_to_category = {}  # sku → category
    
    for file, collection in excel_files:
        try:
            df = pd.read_excel(file)
            print(f"  Reading {file}: {len(df)} rows")
            
            for idx, row in df.iterrows():
                sku = row.get('Item Code')
                category = row.get('Category List')
                mounting_excel = row.get('Mounting')
                
                if pd.notna(sku):
                    sku_clean = str(sku).strip()
                    
                    # Store category
                    if pd.notna(category):
                        sku_to_category[sku_clean] = str(category).strip()
                    
                    # Store mounting if present in Excel
                    if pd.notna(mounting_excel) and mounting_excel in MOUNTING_MAP:
                        sku_to_mounting[sku_clean] = MOUNTING_MAP[mounting_excel]
        except Exception as e:
            print(f"  Error reading {file}: {e}")
    
    print(f"  ✓ Mapped {len(sku_to_mounting)} SKUs with explicit mounting from Excel")
    print(f"  ✓ Mapped {len(sku_to_category)} SKUs with category")
    
    # Step 2: Update ALL products in database
    print("\n[STEP 2] Updating ALL products (including variants) - removing old field, setting new field...")
    
    cursor = db.products.find({}, {"_id": 1, "sku": 1, "category": 1, "skus": 1, "variant_of": 1})
    
    updated = 0
    from_excel = 0
    from_category = 0
    from_parent = 0
    skipped = 0
    
    # Build parent mapping (variant_of → mounting_slug)
    parent_mounting_map = {}
    
    async for product in cursor:
        product_id = product["_id"]
        sku = product.get("sku", "")
        category = product.get("category", "")
        skus = product.get("skus", [])
        variant_of = product.get("variant_of")
        
        # Try to determine correct mounting
        mounting_slug = None
        source = None
        
        # VARIANTS: Inherit from parent
        if variant_of:
            # Check if we already know parent's mounting
            if variant_of in parent_mounting_map:
                mounting_slug = parent_mounting_map[variant_of]
                source = "parent"
                from_parent += 1
            else:
                # Look up parent
                parent = await db.products.find_one(
                    {"product_id": variant_of},
                    {"mounting_type_slug": 1}
                )
                if parent and parent.get("mounting_type_slug"):
                    mounting_slug = parent["mounting_type_slug"]
                    parent_mounting_map[variant_of] = mounting_slug
                    source = "parent"
                    from_parent += 1
        
        # PARENT PRODUCTS: Determine from Excel or category
        if not mounting_slug:
            # Strategy 1: Check SKU in Excel
            if sku in sku_to_mounting:
                mounting_slug = sku_to_mounting[sku]
                source = "excel-parent"
                from_excel += 1
                # Cache for variants
                if not variant_of:
                    parent_mounting_map[product_id] = mounting_slug
            else:
                # Strategy 2: Check any variant SKU in Excel
                for sku_obj in skus:
                    variant_sku = sku_obj.get("sku_code", "")
                    if variant_sku in sku_to_mounting:
                        mounting_slug = sku_to_mounting[variant_sku]
                        source = "excel-variant"
                        from_excel += 1
                        if not variant_of:
                            parent_mounting_map[product_id] = mounting_slug
                        break
            
            # Strategy 3: Use category default
            if not mounting_slug and category in CATEGORY_TO_MOUNTING:
                mounting_slug = CATEGORY_TO_MOUNTING[category]
                source = "category-default"
                from_category += 1
                if not variant_of:
                    parent_mounting_map[product_id] = mounting_slug
        
        if mounting_slug:
            # CRITICAL: Remove old field AND set new field
            await db.products.update_one(
                {"_id": product_id},
                {
                    "$set": {
                        "mounting_type_slug": mounting_slug,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    },
                    "$unset": {
                        "mounting_type": ""  # REMOVE old field
                    }
                }
            )
            updated += 1
            
            if updated % 1000 == 0:
                print(f"    Updated {updated} products...")
        else:
            # Still remove old field even if we can't determine new one
            await db.products.update_one(
                {"_id": product_id},
                {"$unset": {"mounting_type": ""}}
            )
            skipped += 1
    
    print(f"\n  ✓ Updated {updated} products")
    print(f"    - {from_excel} from Excel data")
    print(f"    - {from_category} from category defaults")
    print(f"    - {from_parent} variants inherited from parent")
    print(f"  ! {skipped} products skipped (no mapping found)")
    
    # Step 3: Verify correctness
    print("\n[STEP 3] Verifying data integrity...")
    
    # Check that old field is gone
    old_field_count = await db.products.count_documents({"mounting_type": {"$exists": True}})
    print(f"  Products with old 'mounting_type' field: {old_field_count} (should be 0!)")
    
    # Check pole-mounted
    pole_total = await db.products.count_documents({'mounting_type_slug': 'pole-mounted', 'variant_of': None})
    print(f"  Pole-mounted products: {pole_total}")
    
    pole_cats = await db.products.aggregate([
        {'$match': {'mounting_type_slug': 'pole-mounted', 'variant_of': None}},
        {'$group': {'_id': '$category', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    print("  Categories in pole-mounted:")
    for pc in pole_cats:
        print(f"    {pc['_id']}: {pc['count']}")
    
    # Check bollards
    bollard_total = await db.products.count_documents({'category': 'BOLLARD LIGHT', 'variant_of': None})
    print(f"\n  Bollard lights: {bollard_total}")
    
    bollard_mounts = await db.products.aggregate([
        {'$match': {'category': 'BOLLARD LIGHT', 'variant_of': None}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    print("  Bollard mounting types:")
    for bm in bollard_mounts:
        print(f"    {bm['_id']}: {bm['count']}")
    
    # Step 4: Update mounting_types collection
    print("\n[STEP 4] Updating mounting_types collection counts...")
    
    all_slugs = await db.products.distinct('mounting_type_slug', {'variant_of': None})
    
    for slug in all_slugs:
        if slug:
            count = await db.products.count_documents({'mounting_type_slug': slug, 'variant_of': None})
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
    
    print(f"  ✓ Updated {len([s for s in all_slugs if s])} mounting types")
    
    print("\n" + "=" * 90)
    print("✓ COMPLETE - Old mounting_type field removed, mounting_type_slug corrected")
    print("=" * 90)
    
    client.close()

if __name__ == '__main__':
    asyncio.run(main())
