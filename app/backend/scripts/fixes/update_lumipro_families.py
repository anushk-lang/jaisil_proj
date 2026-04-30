#!/usr/bin/env python3
"""
Update LUMIPRO products with proper family names from Excel file
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import pandas as pd
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("UPDATING LUMIPRO FAMILIES FROM EXCEL")
    print("=" * 100)
    
    # Read Excel file
    df = pd.read_excel('/app/lumipro_erp_items_list.xlsx')
    print(f"\n✓ Loaded {len(df):,} products from Excel")
    
    # Create mapping of Item Code -> Category List
    sku_to_category = {}
    for idx, row in df.iterrows():
        item_code = row.get('Item Code')
        category = row.get('Category List')
        if pd.notna(item_code) and pd.notna(category):
            sku_to_category[str(item_code).strip()] = str(category).strip()
    
    print(f"✓ Created mapping for {len(sku_to_category):,} products")
    
    # Connect to database
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Update products
    print(f"\n🔧 Updating product families...")
    
    updated = 0
    not_found = 0
    already_has_family = 0
    
    async for product in db.products.find({"brand": "LUMIPRO"}):
        sku = product.get('sku') or product.get('base_code')
        
        if not sku:
            continue
        
        # Check if already has a family that's not None or empty
        current_family = product.get('family')
        if current_family and current_family.strip() and current_family != 'None':
            already_has_family += 1
            continue
        
        # Find category from Excel
        category = sku_to_category.get(sku)
        
        if category:
            # Update product with family
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": {"family": category}}
            )
            updated += 1
            
            if updated % 100 == 0:
                print(f"  Progress: {updated} products updated...")
        else:
            not_found += 1
    
    print(f"\n✅ Update complete:")
    print(f"  Updated: {updated:,} products")
    print(f"  Already had family: {already_has_family:,}")
    print(f"  Not found in Excel: {not_found:,}")
    
    # Verify families
    print(f"\n{'=' * 100}")
    print("VERIFICATION")
    print("=" * 100)
    
    pipeline = [
        {"$match": {"brand": "LUMIPRO"}},
        {"$group": {
            "_id": "$family",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    
    print(f"\nFamilies in LUMIPRO collection:")
    async for doc in db.products.aggregate(pipeline):
        family = doc["_id"] or "(None)"
        print(f"  {family[:40]:40}: {doc['count']:,} products")
    
    print("\n" + "=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
