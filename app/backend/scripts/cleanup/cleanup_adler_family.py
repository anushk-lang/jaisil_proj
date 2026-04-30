#!/usr/bin/env python3
"""
ADLER Family Cleanup
Strategy: For each base code, keep the cleanest entry and delete duplicates
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def cleanup_adler_family():
    """Clean up ADLER family by removing duplicates and keeping best entries"""
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"ADLER FAMILY CLEANUP EXECUTION")
    print(f"{'='*80}\n")
    
    # Strategy: For each base code, keep the entry with the cleanest name or most data
    # Delete all others
    
    cleanup_plan = {
        # LA9403: Keep enhanced version, delete 6 others
        "LA9403": {
            "keep": "f7258e47-dbc0-4752-8958-fbe246db2860",  # ADLER LA9403 - FLOOD LIGHT (has configurator)
            "delete": [
                "70c6c1a8-36f2-41be-89d5-bae2d7944295",  # LA9403.C.860.WBK.90 duplicate 1
                "adbd1506-6548-4a0b-9257-d7287c15a344",  # LA9403.C.860.WBK.90 duplicate 2
                "c35c5bba-cdf9-4193-a04d-ecedb25a747f",  # LA9403.W.830.WBK.90
                "ccaefa41-1cd7-4d28-a835-ddbc7195a907",  # LA9403.W.830.WBK.60
                "2fa9b636-0b42-4202-a82f-fc6d3b1cb3e5",  # LA9403.W.830.WBK.30
                "e7655c3a-9750-45b9-8cc0-dec34bc4ce7e"   # LUMIARC ADLER 500W...
            ]
        },
        # LA9410: Keep clean name with SKUs, delete 3 others
        "LA9410": {
            "keep": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",  # ADLER LA9410 - FLOOD LIGHT (has 2 SKUs)
            "delete": [
                "8dafdf0c-c657-4008-a439-2ed8bb33629d",  # LA9410.C.860.WBK.90 duplicate 1
                "d8ab4b93-2d89-4a6d-9019-38896f2e9e03",  # LA9410.C.860.WBK.90 duplicate 2
                "93fbfe0e-3a26-472b-bab7-b7ddc8beba33"   # ADLER 300W...
            ]
        },
        # LA9417: Keep clean name with SKUs, delete 3 others
        "LA9417": {
            "keep": "5d10b2c7-e9f1-4304-bed6-900e102e2870",  # ADLER LA9417 - FLOOD LIGHT (has 2 SKUs)
            "delete": [
                "f4e9e8b4-9804-4ce2-8439-0491860886c6",  # LA9417.W.730.WSG.15 duplicate 1
                "7d008813-4b51-4f70-b6ed-82fc5963f813",  # LA9417.W.730.WSG.15 duplicate 2
                "418d81f1-98d4-4e96-86f4-1e5f64349fa3"   # LUMIARC ADLER SERIES 50W...
            ]
        },
        # LA9419: Keep clean name with SKUs, delete 3 others
        "LA9419": {
            "keep": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",  # ADLER LA9419 - FLOOD LIGHT (has 2 SKUs)
            "delete": [
                "113d53d2-e66d-4e53-ac8e-a5f73c8e6aaa",  # LA9419.C.760.WBK.90.DDIM duplicate 1
                "aa2fcdb4-6183-4863-815a-92908feae2d0",  # LA9419.C.760.WBK.90.DDIM duplicate 2
                "b0f5bfd8-9414-4ded-a3b0-cad6d42baa40"   # LUMIARC ADLER SERIES 600W...
            ]
        },
        # LA9420: Keep clean name with SKUs, delete 3 others
        "LA9420": {
            "keep": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4",  # ADLER LA9420 - FLOOD LIGHT (has 2 SKUs)
            "delete": [
                "ee76a89a-1bb7-49f0-be95-e7c4355e089c",  # LA9420.C.750.WBK.90 duplicate 1
                "3a2679e1-5350-4ffe-9c9f-df70e8aac8e9",  # LA9420.C.750.WBK.90 duplicate 2
                "edf3d12f-9128-4fcb-8dfb-76a37d3f6276"   # LUMIARC ADLER SERIES 350W...
            ]
        }
    }
    
    # Show cleanup plan
    print("📋 CLEANUP PLAN:\n")
    total_to_delete = 0
    
    for base_code, plan in cleanup_plan.items():
        keep_product = await db.products.find_one({"product_id": plan["keep"]})
        print(f"📦 {base_code}")
        print(f"   ✅ KEEP: {keep_product.get('name')}")
        print(f"      ID: {plan['keep']}")
        print(f"   ❌ DELETE: {len(plan['delete'])} obsolete entries")
        total_to_delete += len(plan['delete'])
        print()
    
    print(f"{'─'*80}")
    print(f"Total entries to delete: {total_to_delete}\n")
    
    # Execute deletion
    print("🗑️  Executing cleanup...\n")
    
    all_delete_ids = []
    for base_code, plan in cleanup_plan.items():
        all_delete_ids.extend(plan['delete'])
    
    result = await db.products.delete_many({
        "product_id": {"$in": all_delete_ids}
    })
    
    print(f"✅ Deleted {result.deleted_count} obsolete entries\n")
    
    # Verify cleanup
    print(f"{'─'*80}")
    print(f"VERIFICATION")
    print(f"{'─'*80}\n")
    
    remaining = await db.products.find(
        {"family": {"$regex": "^adler$", "$options": "i"}},
        {"base_code": 1, "name": 1, "sku_count": 1, "configurator": 1}
    ).sort("base_code", 1).to_list(length=50)
    
    print(f"Total ADLER products remaining: {len(remaining)}\n")
    
    for idx, product in enumerate(remaining, 1):
        has_conf = bool(product.get('configurator') and len(product.get('configurator')) > 0)
        status = "✅ Has configurator" if has_conf else "❌ Needs enhancement"
        print(f"{idx}. {product.get('base_code')} - {status}")
        print(f"   Name: {product.get('name')}")
        print(f"   SKUs: {product.get('sku_count', 0)}")
        print()
    
    print(f"{'='*80}")
    print(f"✅ CLEANUP COMPLETE")
    print(f"{'='*80}")
    print(f"ADLER family cleaned: {len(remaining)} clean products ready for enhancement")
    print(f"{'='*80}\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(cleanup_adler_family())
