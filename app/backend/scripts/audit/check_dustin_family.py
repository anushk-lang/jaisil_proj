#!/usr/bin/env python3
"""
Check all DUSTIN family products and their configurator status
Fixed version: properly checks for non-empty configurator object
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def check_dustin_products():
    """Query all DUSTIN family products and analyze their status"""
    
    mongo_url = os.environ.get('MONGO_URL')
    if not mongo_url:
        print("❌ ERROR: MONGO_URL not found in environment")
        return
    
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"DUSTIN FAMILY PRODUCT ANALYSIS")
    print(f"{'='*80}\n")
    
    # Find all DUSTIN products
    cursor = db.products.find(
        {"family": "DUSTIN"},
        {
            "product_id": 1,
            "base_code": 1,
            "name": 1,
            "family": 1,
            "collection_slug": 1,
            "configurator": 1,
            "application_images": 1,
            "sku_count": 1,
            "skus": 1
        }
    ).sort("base_code", 1)
    
    products = await cursor.to_list(length=100)
    
    print(f"Found {len(products)} products in DUSTIN family\n")
    print(f"{'='*80}\n")
    
    for idx, product in enumerate(products, 1):
        print(f"{idx}. Product Analysis:")
        print(f"   {'─'*76}")
        print(f"   📦 Base Code: {product.get('base_code', 'N/A')}")
        print(f"   🆔 Product ID: {product.get('product_id', 'N/A')}")
        print(f"   📝 Name: {product.get('name', 'N/A')}")
        print(f"   🏷️  Collection: {product.get('collection_slug', 'N/A')}")
        
        # Check configurator status (FIXED LOGIC)
        configurator = product.get('configurator', {})
        has_configurator = bool(configurator and isinstance(configurator, dict) and len(configurator) > 0)
        
        if has_configurator:
            print(f"   ✅ Configurator: PRESENT")
            options = configurator.get('options', {})
            if options:
                print(f"      - Options: {list(options.keys())}")
                # Count potential SKUs
                option_counts = [len(v) if isinstance(v, list) else 0 for v in options.values()]
                if all(c > 0 for c in option_counts):
                    total_combinations = 1
                    for count in option_counts:
                        total_combinations *= count
                    print(f"      - Theoretical SKUs: {total_combinations}")
        else:
            print(f"   ❌ Configurator: NOT PRESENT or EMPTY")
        
        # Check SKUs
        sku_count = product.get('sku_count', 0)
        actual_skus = len(product.get('skus', []))
        print(f"   📊 SKU Count (reported): {sku_count}")
        print(f"   📊 SKUs (actual array): {actual_skus}")
        
        # Check application images
        app_images = product.get('application_images', [])
        if isinstance(app_images, list):
            print(f"   🖼️  Application Images: {len(app_images)}")
        else:
            print(f"   🖼️  Application Images: Invalid format")
        
        print(f"\n")
    
    print(f"{'='*80}")
    print(f"SUMMARY")
    print(f"{'='*80}")
    print(f"Total DUSTIN products found: {len(products)}")
    
    # Count enhanced vs not enhanced
    enhanced = sum(1 for p in products if p.get('configurator') and isinstance(p.get('configurator'), dict) and len(p.get('configurator')) > 0)
    not_enhanced = len(products) - enhanced
    
    print(f"✅ Enhanced (with configurator): {enhanced}")
    print(f"❌ Not enhanced: {not_enhanced}")
    
    # List unique base codes
    unique_base_codes = list(set(p.get('base_code') for p in products if p.get('base_code')))
    unique_base_codes.sort()
    print(f"\n📋 Unique base codes: {', '.join(unique_base_codes)}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_dustin_products())
