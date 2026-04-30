#!/usr/bin/env python3
"""
SMART FIX - Use product names to determine correct mounting for ambiguous categories
LINEAR LIGHT, SPOT LIGHT, etc. can have multiple mounting types
"""

import asyncio
import os
from pymongo import MongoClient
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / 'backend' / '.env')

# Name-based mounting detection
NAME_TO_MOUNTING = {
    'inground': 'floor-recessed',
    'in-ground': 'floor-recessed',
    'in ground': 'floor-recessed',
    'recessed': 'recessed',
    'surface': 'surface-mounted',
    'suspended': 'suspended-pendant',
    'pendant': 'suspended-pendant',
    'wall': 'wall-mounted',
    'ceiling': 'ceiling-mounted',
    'track': 'track-mounted',
    'magnetic': 'track-mounted',
}

# Better category mappings
CATEGORY_MOUNTING_SMART = {
    'STREET LIGHT': 'pole-mounted',
    'BOLLARD LIGHT': 'floor-surface',
    'GARDEN LIGHT': 'spike-mounted',
    'WALL LIGHT': 'wall-mounted',
    'WALL WASHER': 'wall-mounted',
    'PANEL LIGHT': 'ceiling-recessed',
    'DOWN LIGHT': 'ceiling-recessed',
    'DOWNLIGHT': 'ceiling-recessed',
    'PENDANT LIGHT': 'suspended-pendant',
    'TRACK LIGHT': 'track-mounted',
    'UNDERWATER LIGHT': 'underwater-recessed',
    'FLOOD LIGHT': 'bracket-mounted',
    'INDUSTRIAL LIGHT': 'bracket-mounted',
    'TREE LIGHT': 'spike-mounted',
    'HARDSCAPE LIGHT': 'floor-recessed',
    'BOUNDARY LIGHT': 'spike-mounted',
    'DECK LIGHT': 'floor-recessed',
    # Variable categories - determine by name
    'LINEAR LIGHT': None,
    'SPOT LIGHT': None,
    'MAGNETIC LIGHT': None,
}


def determine_mounting_from_name(name, category):
    """Intelligently determine mounting from product name"""
    name_lower = name.lower()
    
    # Check for keywords in name
    for keyword, mounting in NAME_TO_MOUNTING.items():
        if keyword in name_lower:
            return mounting
    
    # Fallback to category default
    return CATEGORY_MOUNTING_SMART.get(category)


def main():
    print("=" * 90)
    print("SMART MOUNTING FIX - Name-based detection for ambiguous categories")
    print("=" * 90)
    
    client = MongoClient(os.environ['MONGO_URL'])
    db = client[os.environ.get('DB_NAME', 'lumibright_cms')]
    
    # Step 1: Fix products with bad "ground-inground" mounting
    print("\n[STEP 1] Fixing 'ground-inground' products...")
    
    ground_products = list(db.products.find(
        {'mounting_type_slug': 'ground-inground'},
        {'_id': 1, 'name': 1, 'category': 1}
    ))
    
    print(f"  Found {len(ground_products)} products with ground-inground")
    
    fixed = 0
    for product in ground_products:
        name = product.get('name', '')
        category = product.get('category', '')
        
        # Determine correct mounting
        correct_mounting = determine_mounting_from_name(name, category)
        
        if correct_mounting and correct_mounting != 'ground-inground':
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': {
                    'mounting_type_slug': correct_mounting,
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }}
            )
            fixed += 1
    
    print(f"  ✓ Fixed {fixed} products")
    
    # Step 2: Fix LINEAR LIGHT, SPOT LIGHT, MAGNETIC LIGHT based on names
    print("\n[STEP 2] Fixing variable-mounting categories...")
    
    variable_categories = ['LINEAR LIGHT', 'SPOT LIGHT', 'MAGNETIC LIGHT']
    
    for cat in variable_categories:
        products = list(db.products.find(
            {'category': cat, 'variant_of': None},
            {'_id': 1, 'name': 1}
        ))
        
        print(f"\n  Processing {cat} ({len(products)} products)...")
        
        cat_fixed = 0
        for product in products:
            name = product.get('name', '')
            correct_mounting = determine_mounting_from_name(name, cat)
            
            if correct_mounting:
                db.products.update_one(
                    {'_id': product['_id']},
                    {'$set': {
                        'mounting_type_slug': correct_mounting,
                        'updated_at': datetime.now(timezone.utc).isoformat()
                    }}
                )
                cat_fixed += 1
        
        print(f"    ✓ Fixed {cat_fixed} {cat} products")
        
        # Propagate to variants
        parents_updated = list(db.products.find(
            {'category': cat, 'variant_of': None, 'mounting_type_slug': {'$exists': True}},
            {'_id': 1, 'product_id': 1, 'mounting_type_slug': 1}
        ))
        
        var_updated = 0
        for parent in parents_updated:
            if 'product_id' in parent:
                result = db.products.update_many(
                    {'variant_of': parent['product_id']},
                    {'$set': {'mounting_type_slug': parent['mounting_type_slug']}}
                )
                var_updated += result.modified_count
        
        print(f"    ✓ Propagated to {var_updated} variants")
    
    # Step 3: Verify
    print("\n[STEP 3] Verification...")
    
    ground_remaining = db.products.count_documents({'mounting_type_slug': 'ground-inground'})
    print(f"  'ground-inground' remaining: {ground_remaining}")
    
    floor_recessed = db.products.count_documents({'mounting_type_slug': 'floor-recessed', 'variant_of': None})
    print(f"  'floor-recessed' parent products: {floor_recessed}")
    
    # Check LINEAR LIGHT distribution
    linear_mounts = list(db.products.aggregate([
        {'$match': {'category': 'LINEAR LIGHT', 'variant_of': None}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]))
    
    print(f"\n  LINEAR LIGHT mounting distribution:")
    for lm in linear_mounts:
        print(f"    {lm['_id']}: {lm['count']}")
    
    # Update mounting_types counts
    print("\n[STEP 4] Updating mounting_types collection...")
    all_slugs = db.products.distinct('mounting_type_slug', {'variant_of': None})
    for slug in all_slugs:
        if slug:
            count = db.products.count_documents({'mounting_type_slug': slug, 'variant_of': None})
            db.mounting_types.update_one(
                {'slug': slug},
                {'$set': {'parent_product_count': count}},
                upsert=True
            )
    print(f"  ✓ Updated {len([s for s in all_slugs if s])} mounting types")
    
    print("\n" + "=" * 90)
    print("✓ SMART FIX COMPLETE")
    print("=" * 90)
    
    client.close()

if __name__ == '__main__':
    main()
