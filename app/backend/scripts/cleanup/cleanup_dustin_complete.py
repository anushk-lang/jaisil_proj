#!/usr/bin/env python3
"""
Complete cleanup of DUSTIN family - handles both case variations
Removes ALL obsolete entries while preserving the 2 enhanced products
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def complete_dustin_cleanup():
    """Delete all obsolete DUSTIN product entries (both case variations)"""
    
    mongo_url = os.environ.get('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"COMPLETE DUSTIN FAMILY CLEANUP")
    print(f"{'='*80}\n")
    
    # IDs to KEEP (the 2 enhanced products)
    keep_ids = [
        "68813923-06c4-4b93-9eba-8e286826a488",  # LA1163 enhanced
        "f8095eb6-f4fc-42e3-8e9b-4ea54243bd0f"   # LAT1101 enhanced
    ]
    
    # Find ALL products with family matching "DUSTIN" (case-insensitive)
    all_dustin = await db.products.find(
        {"family": {"$regex": "^dustin$", "$options": "i"}},
        {"product_id": 1, "base_code": 1, "name": 1, "family": 1, "configurator": 1}
    ).to_list(length=100)
    
    print(f"📋 Total DUSTIN family entries found: {len(all_dustin)}\n")
    
    # Separate into keep vs delete
    to_keep = [p for p in all_dustin if p['product_id'] in keep_ids]
    to_delete = [p for p in all_dustin if p['product_id'] not in keep_ids]
    
    print(f"✅ Products to KEEP ({len(to_keep)}):\n")
    for product in to_keep:
        print(f"   • {product.get('base_code')} - {product.get('name')}")
        print(f"     ID: {product.get('product_id')}")
        print(f"     Family field: '{product.get('family')}'")
    
    print(f"\n{'─'*80}\n")
    print(f"❌ Products to DELETE ({len(to_delete)}):\n")
    
    for product in to_delete:
        has_conf = bool(product.get('configurator') and len(product.get('configurator')) > 0)
        print(f"   • {product.get('base_code')} - {product.get('name')[:60]}")
        print(f"     ID: {product.get('product_id')}")
        print(f"     Family field: '{product.get('family')}'")
        print(f"     Has configurator: {'✅' if has_conf else '❌'}")
    
    if len(to_delete) == 0:
        print("   (None - database is already clean)")
        client.close()
        return
    
    print(f"\n{'─'*80}\n")
    print("🗑️  Executing deletion...")
    
    delete_ids = [p['product_id'] for p in to_delete]
    
    result = await db.products.delete_many({
        "product_id": {"$in": delete_ids}
    })
    
    print(f"\n✅ Deletion complete:")
    print(f"   - Documents deleted: {result.deleted_count}")
    
    # Verify cleanup
    print(f"\n{'─'*80}")
    print(f"VERIFICATION")
    print(f"{'─'*80}\n")
    
    # Check all case variations
    final_upper = await db.products.count_documents({'family': 'DUSTIN'})
    final_cap = await db.products.count_documents({'family': 'Dustin'})
    final_lower = await db.products.count_documents({'family': 'dustin'})
    
    print(f"Products with family='DUSTIN': {final_upper}")
    print(f"Products with family='Dustin': {final_cap}")
    print(f"Products with family='dustin': {final_lower}")
    print(f"Total: {final_upper + final_cap + final_lower}")
    
    # List remaining products
    remaining = await db.products.find(
        {"family": {"$regex": "^dustin$", "$options": "i"}},
        {"base_code": 1, "name": 1, "sku_count": 1}
    ).sort("base_code", 1).to_list(length=10)
    
    print(f"\n📦 Remaining DUSTIN products:")
    for idx, product in enumerate(remaining, 1):
        print(f"   {idx}. {product.get('base_code')} - {product.get('name')}")
        print(f"      SKUs: {product.get('sku_count', 0)}")
    
    print(f"\n{'='*80}")
    print(f"✅ CLEANUP COMPLETE - DUSTIN family is clean!")
    print(f"{'='*80}\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(complete_dustin_cleanup())
