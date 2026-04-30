#!/usr/bin/env python3
"""
FINAL DEFINITIVE FIX - Match by base code, not full SKU
The issue: Excel has variant SKUs (LB1642.C.860.PAB.D), database parent products have base_code (LB1642)
"""

import asyncio
import os
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / 'backend' / '.env')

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


def extract_base_code(sku):
    """Extract base code from variant SKU: LB1642.C.860.PAB.D → LB1642"""
    if not sku:
        return ""
    parts = str(sku).split('.')
    return parts[0] if parts else sku


async def main():
    print("=" * 90)
    print("FINAL DEFINITIVE MOUNTING FIX - Base Code Matching")
    print("=" * 90)
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client['lumibright']
    
    print("\n[STEP 1] Building base_code→mounting map from Excel...")
    
    excel_files = [
        'lumibright_items_erp_file.xlsx',
        'lumiarc_erp_items_list.xlsx',
        'lumibrick_erp_item_list.xlsx',
        'lumideco_products.xlsx',
        'lumiflex_products.xlsx',
        'lumipro_erp_items_list.xlsx',
        'lumiville_erp_items_list.xlsx'
    ]
    
    basecode_to_mounting = {}  # base_code → mounting_slug
    basecode_to_category = {}  # base_code → category
    
    for file in excel_files:
        try:
            df = pd.read_excel(file)
            print(f"  Reading {file}: {len(df)} rows")
            
            for idx, row in df.iterrows():
                item_code = row.get('Item Code')
                category = row.get('Category List')
                mounting_excel = row.get('Mounting')
                
                if pd.notna(item_code):
                    base_code = extract_base_code(item_code)
                    
                    # Store category (most recent wins)
                    if pd.notna(category):
                        basecode_to_category[base_code] = str(category).strip()
                    
                    # Store mounting if present (most recent wins)
                    if pd.notna(mounting_excel) and mounting_excel in MOUNTING_MAP:
                        basecode_to_mounting[base_code] = MOUNTING_MAP[mounting_excel]
        except Exception as e:
            print(f"  Error reading {file}: {e}")
    
    print(f"  ✓ Mapped {len(basecode_to_mounting)} base codes with explicit mounting")
    print(f"  ✓ Mapped {len(basecode_to_category)} base codes with category")
    
    # Step 2: Update parent products first
    print("\n[STEP 2] Updating PARENT products...")
    
    parent_cursor = db.products.find(
        {"variant_of": None},
        {"_id": 1, "product_id": 1, "base_code": 1, "sku": 1, "category": 1}
    )
    
    parent_updated = 0
    parent_from_excel = 0
    parent_from_category = 0
    parent_skipped = 0
    parent_mounting_cache = {}  # product_id → mounting_slug
    
    async for product in parent_cursor:
        product_id = product.get("product_id")
        if not product_id:
            # Skip if no product_id
            continue
            
        base_code = product.get("base_code", "") or product.get("sku", "")
        category = product.get("category", "")
        
        mounting_slug = None
        
        # Check Excel by base code
        if base_code in basecode_to_mounting:
            mounting_slug = basecode_to_mounting[base_code]
            parent_from_excel += 1
        # Fallback to category default
        elif category in CATEGORY_TO_MOUNTING:
            mounting_slug = CATEGORY_TO_MOUNTING[category]
            parent_from_category += 1
        
        if mounting_slug:
            await db.products.update_one(
                {"_id": product["_id"]},
                {
                    "$set": {
                        "mounting_type_slug": mounting_slug,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    },
                    "$unset": {"mounting_type": ""}
                }
            )
            parent_mounting_cache[product_id] = mounting_slug
            parent_updated += 1
            
            if parent_updated % 500 == 0:
                print(f"    Updated {parent_updated} parents...")
        else:
            parent_skipped += 1
    
    print(f"  ✓ Updated {parent_updated} parent products")
    print(f"    - {parent_from_excel} from Excel")
    print(f"    - {parent_from_category} from category defaults")
    print(f"  ! {parent_skipped} parents skipped")
    
    # Step 3: Update variants
    print("\n[STEP 3] Updating VARIANT products (inherit from parent)...")
    
    variant_cursor = db.products.find(
        {"variant_of": {"$ne": None, "$exists": True}},
        {"_id": 1, "variant_of": 1}
    )
    
    variant_updated = 0
    variant_skipped = 0
    
    async for variant in variant_cursor:
        parent_id = variant.get("variant_of")
        
        # Look up parent mounting (from cache or database)
        if parent_id in parent_mounting_cache:
            mounting_slug = parent_mounting_cache[parent_id]
        else:
            parent_doc = await db.products.find_one(
                {"product_id": parent_id},
                {"mounting_type_slug": 1}
            )
            if parent_doc and parent_doc.get("mounting_type_slug"):
                mounting_slug = parent_doc["mounting_type_slug"]
                parent_mounting_cache[parent_id] = mounting_slug
            else:
                mounting_slug = None
        
        if mounting_slug:
            await db.products.update_one(
                {"_id": variant["_id"]},
                {
                    "$set": {
                        "mounting_type_slug": mounting_slug,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    },
                    "$unset": {"mounting_type": ""}
                }
            )
            variant_updated += 1
            
            if variant_updated % 1000 == 0:
                print(f"    Updated {variant_updated} variants...")
        else:
            # Still remove old field
            await db.products.update_one(
                {"_id": variant["_id"]},
                {"$unset": {"mounting_type": ""}}
            )
            variant_skipped += 1
    
    print(f"  ✓ Updated {variant_updated} variants")
    print(f"  ! {variant_skipped} variants skipped")
    
    # Step 4: Verify
    print("\n[STEP 4] Final verification...")
    
    old_field = await db.products.count_documents({"mounting_type": {"$exists": True}})
    print(f"  Old 'mounting_type' field: {old_field} (should be 0)")
    
    pole_total = await db.products.count_documents({'mounting_type_slug': 'pole-mounted', 'variant_of': None})
    print(f"  Pole-mounted parents: {pole_total}")
    
    pole_cats = await db.products.aggregate([
        {'$match': {'mounting_type_slug': 'pole-mounted', 'variant_of': None}},
        {'$group': {'_id': '$category', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    print("  Pole-mounted categories:")
    for pc in pole_cats:
        print(f"    {pc['_id']}: {pc['count']}")
    
    # Check bollards
    bollard_total = await db.products.count_documents({'category': 'BOLLARD LIGHT', 'variant_of': None})
    print(f"\n  Bollard light parents: {bollard_total}")
    
    bollard_mounts = await db.products.aggregate([
        {'$match': {'category': 'BOLLARD LIGHT', 'variant_of': None}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]).to_list(100)
    
    print("  Bollard mounting types:")
    for bm in bollard_mounts:
        print(f"    {bm['_id']}: {bm['count']}")
    
    # Update mounting_types counts
    print("\n[STEP 5] Updating mounting_types collection...")
    all_slugs = await db.products.distinct('mounting_type_slug', {'variant_of': None})
    for slug in all_slugs:
        if slug:
            count = await db.products.count_documents({'mounting_type_slug': slug, 'variant_of': None})
            await db.mounting_types.update_one(
                {'slug': slug},
                {'$set': {'parent_product_count': count, 'updated_at': datetime.now(timezone.utc).isoformat()}},
                upsert=True
            )
    print(f"  ✓ Updated {len([s for s in all_slugs if s])} mounting types")
    
    print("\n" + "=" * 90)
    print("✓ FINAL FIX COMPLETE")
    print("=" * 90)
    
    client.close()

asyncio.run(main())
