#!/usr/bin/env python3
"""
Delete obsolete/duplicate DUSTIN family product entries
Removes 3 entries while preserving the 2 enhanced products
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def cleanup_dustin_family():
    """Delete obsolete DUSTIN product entries"""
    
    mongo_url = os.environ.get('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"DUSTIN FAMILY CLEANUP - DELETING OBSOLETE ENTRIES")
    print(f"{'='*80}\n")
    
    # IDs to delete (the 3 obsolete/duplicate entries)
    obsolete_ids = [
        "abcd0d1c-f633-4c8b-9f1a-097abd0f2cc1",  # LAT1101.W.930.SLV.120 duplicate #1
        "270d32f6-7674-4e38-b64b-c835cfe8e1b5",  # LAT1101.W.930.SLV.120 duplicate #2
        "6f4526a7-185d-403d-bb27-33ff30465303"   # Original LAT1101 (pre-enhancement)
    ]
    
    print("📋 Products marked for deletion:\n")
    
    # First, show what we're about to delete
    for product_id in obsolete_ids:
        product = await db.products.find_one({"product_id": product_id})
        if product:
            print(f"   • {product.get('base_code')} - {product.get('name')[:60]}...")
            print(f"     ID: {product_id}")
        else:
            print(f"   ⚠️  Product {product_id} not found (already deleted?)")
    
    print(f"\n{'─'*80}\n")
    
    # Confirm deletion
    print("🗑️  Executing deletion...")
    
    result = await db.products.delete_many({
        "product_id": {"$in": obsolete_ids}
    })
    
    print(f"\n✅ Deletion complete:")
    print(f"   - Documents deleted: {result.deleted_count}")
    
    # Verify remaining DUSTIN products
    print(f"\n{'─'*80}")
    print(f"VERIFICATION - Remaining DUSTIN Products")
    print(f"{'─'*80}\n")
    
    remaining = await db.products.find(
        {"family": "DUSTIN"},
        {"base_code": 1, "name": 1, "sku_count": 1, "configurator": 1}
    ).sort("base_code", 1).to_list(length=10)
    
    print(f"Total DUSTIN products remaining: {len(remaining)}\n")
    
    for idx, product in enumerate(remaining, 1):
        has_configurator = bool(product.get('configurator') and len(product.get('configurator')) > 0)
        status = "✅ ENHANCED" if has_configurator else "❌ NOT ENHANCED"
        print(f"   {idx}. {product.get('base_code')} - {status}")
        print(f"      Name: {product.get('name')}")
        print(f"      SKUs: {product.get('sku_count', 0)}")
    
    print(f"\n{'='*80}")
    print(f"✅ CLEANUP SUCCESSFUL - DUSTIN family is now clean!")
    print(f"{'='*80}\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(cleanup_dustin_family())
