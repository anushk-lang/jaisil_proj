#!/usr/bin/env python3
"""Check the status of product images in the database"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

async def main():
    # Get env vars (already loaded by the environment)
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'lumibright_cms')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("IMAGE STATUS ANALYSIS")
    print("=" * 80)
    
    # Count products with different image types
    total = await db.products.count_documents({})
    
    with_display = await db.products.count_documents({
        "display_image": {"$exists": True, "$ne": None, "$ne": ""}
    })
    
    with_erp_urls = await db.products.count_documents({
        "display_image": {"$regex": "^https://erp.ihgind.com"}
    })
    
    with_local = await db.products.count_documents({
        "display_image": {"$regex": "^/product-images/"}
    })
    
    with_placeholder = await db.products.count_documents({
        "display_image": {"$regex": "placeholder"}
    })
    
    # Check families
    pipeline = [
        {"$match": {"family": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    family_count_result = await db.products.aggregate(pipeline).to_list(1)
    family_count = family_count_result[0]['total'] if family_count_result else 0
    
    print(f"\nPRODUCT IMAGE STATISTICS:")
    print(f"  Total products: {total:,}")
    print(f"  Products with display_image: {with_display:,} ({with_display/total*100:.1f}%)")
    print(f"  Products with ERP URLs: {with_erp_urls:,} ({with_erp_urls/total*100:.1f}%)")
    print(f"  Products with local images: {with_local:,} ({with_local/total*100:.1f}%)")
    print(f"  Products with placeholders: {with_placeholder:,} ({with_placeholder/total*100:.1f}%)")
    print(f"\nFAMILY STATISTICS:")
    print(f"  Total unique families: {family_count:,}")
    
    # Check how many families have at least one product with a real image
    families_with_images_pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "display_image": {"$exists": True, "$ne": None, "$ne": ""},
                "display_image": {"$not": {"$regex": "placeholder"}}
            }
        },
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    families_with_images_result = await db.products.aggregate(families_with_images_pipeline).to_list(1)
    families_with_images = families_with_images_result[0]['total'] if families_with_images_result else 0
    
    families_without_images = family_count - families_with_images
    
    print(f"  Families with at least one real image: {families_with_images:,} ({families_with_images/family_count*100:.1f}%)")
    print(f"  Families without any real images: {families_without_images:,} ({families_without_images/family_count*100:.1f}%)")
    
    # Sample products
    print(f"\nSAMPLE PRODUCTS WITH IMAGES:")
    async for product in db.products.find(
        {"display_image": {"$exists": True, "$ne": None, "$ne": ""}},
        {"sku": 1, "family": 1, "display_image": 1}
    ).limit(10):
        img = product.get('display_image', '')
        print(f"  {product.get('sku', 'N/A')[:20]:20} | {product.get('family', 'N/A')[:25]:25} | {img[:50]}")
    
    print("\n" + "=" * 80)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
