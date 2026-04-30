#!/usr/bin/env python3
"""
Comprehensive ADLER family audit
Identifies duplicates, case variations, and enhancement status
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def audit_adler_family():
    """Audit all ADLER family products"""
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"ADLER FAMILY COMPREHENSIVE AUDIT")
    print(f"{'='*80}\n")
    
    # Find ALL products with family matching "ADLER" (case-insensitive)
    all_adler = await db.products.find(
        {"family": {"$regex": "^adler$", "$options": "i"}},
        {
            "product_id": 1,
            "base_code": 1,
            "name": 1,
            "family": 1,
            "collection_slug": 1,
            "configurator": 1,
            "application_images": 1,
            "sku_count": 1,
            "skus": 1,
            "category": 1
        }
    ).sort("base_code", 1).to_list(length=100)
    
    print(f"📊 Total ADLER entries found: {len(all_adler)}\n")
    print(f"{'='*80}\n")
    
    # Analyze each product
    enhanced = []
    not_enhanced = []
    
    for idx, product in enumerate(all_adler, 1):
        print(f"{idx}. Product Analysis:")
        print(f"   {'─'*76}")
        print(f"   📦 Base Code: {product.get('base_code', 'N/A')}")
        print(f"   🆔 Product ID: {product.get('product_id', 'N/A')}")
        print(f"   📝 Name: {product.get('name', 'N/A')[:70]}")
        print(f"   🏷️  Family Field: '{product.get('family', 'N/A')}'")
        print(f"   📂 Collection: {product.get('collection_slug', 'N/A')}")
        print(f"   🏭 Category: {product.get('category', 'N/A')}")
        
        # Check configurator
        configurator = product.get('configurator', {})
        has_configurator = bool(configurator and isinstance(configurator, dict) and len(configurator) > 0)
        
        if has_configurator:
            print(f"   ✅ Configurator: PRESENT")
            options = configurator.get('options', {})
            if options:
                print(f"      Options: {list(options.keys())}")
            enhanced.append(product)
        else:
            print(f"   ❌ Configurator: NOT PRESENT")
            not_enhanced.append(product)
        
        # Check SKUs
        sku_count = product.get('sku_count', 0)
        actual_skus = len(product.get('skus', []))
        print(f"   📊 SKU Count: {sku_count} (actual: {actual_skus})")
        
        # Check images
        app_images = product.get('application_images', [])
        image_count = len(app_images) if isinstance(app_images, list) else 0
        print(f"   🖼️  Application Images: {image_count}")
        
        print()
    
    # Summary
    print(f"{'='*80}")
    print(f"SUMMARY")
    print(f"{'='*80}\n")
    
    print(f"Total ADLER products: {len(all_adler)}")
    print(f"✅ Enhanced (with configurator): {len(enhanced)}")
    print(f"❌ Not enhanced: {len(not_enhanced)}\n")
    
    # Group by base_code to identify unique products
    base_code_groups = {}
    for product in all_adler:
        base = product.get('base_code', 'UNKNOWN')
        if base not in base_code_groups:
            base_code_groups[base] = []
        base_code_groups[base].append(product)
    
    print(f"{'─'*80}")
    print(f"BASE CODE GROUPING")
    print(f"{'─'*80}\n")
    
    for base_code, products in sorted(base_code_groups.items()):
        print(f"📦 {base_code} → {len(products)} database entries")
        for p in products:
            has_conf = bool(p.get('configurator') and len(p.get('configurator')) > 0)
            status = "✅ Enhanced" if has_conf else "❌ Not enhanced"
            name_short = p.get('name', '')[:50]
            print(f"   • {status} | {name_short}")
            print(f"     ID: {p.get('product_id')}")
        print()
    
    # Detect potential duplicates
    print(f"{'─'*80}")
    print(f"DUPLICATE DETECTION")
    print(f"{'─'*80}\n")
    
    duplicates_found = False
    for base_code, products in base_code_groups.items():
        if len(products) > 1:
            duplicates_found = True
            # Check if there's one enhanced and others not
            enhanced_in_group = [p for p in products if p.get('configurator') and len(p.get('configurator')) > 0]
            not_enhanced_in_group = [p for p in products if not (p.get('configurator') and len(p.get('configurator')) > 0)]
            
            print(f"⚠️  {base_code} has {len(products)} entries:")
            print(f"   Enhanced: {len(enhanced_in_group)}")
            print(f"   Not enhanced: {len(not_enhanced_in_group)}")
            
            if len(enhanced_in_group) == 1 and len(not_enhanced_in_group) > 0:
                print(f"   💡 RECOMMENDATION: Keep enhanced version, delete {len(not_enhanced_in_group)} obsolete")
            elif len(enhanced_in_group) == 0:
                print(f"   💡 RECOMMENDATION: Manual review needed - all entries lack configurators")
            print()
    
    if not duplicates_found:
        print("✅ No duplicate base codes detected - data is clean!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(audit_adler_family())
