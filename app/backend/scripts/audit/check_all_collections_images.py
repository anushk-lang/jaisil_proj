#!/usr/bin/env python3
"""
Check image coverage across ALL collections
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("IMAGE COVERAGE ANALYSIS - ALL COLLECTIONS")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Get all collections
    collections = await db.product_collections.find({}, {"slug": 1, "name": 1, "_id": 0}).to_list(100)
    
    print(f"\nFound {len(collections)} collections\n")
    
    overall_stats = []
    
    for collection_doc in collections:
        collection_slug = collection_doc.get("slug")
        collection_name = collection_doc.get("name")
        
        if not collection_slug:
            continue
        
        # Count products in this collection
        total_products = await db.products.count_documents({"collection_slug": collection_slug})
        
        if total_products == 0:
            continue
        
        # Count products with real images
        with_images = await db.products.count_documents({
            "collection_slug": collection_slug,
            "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
        })
        
        # Count families in this collection
        families_pipeline = [
            {"$match": {"collection_slug": collection_slug, "family": {"$exists": True, "$ne": None, "$ne": ""}}},
            {"$group": {"_id": "$family"}},
            {"$count": "total"}
        ]
        families_result = await db.products.aggregate(families_pipeline).to_list(1)
        total_families = families_result[0]['total'] if families_result else 0
        
        # Count families with images
        families_with_images_pipeline = [
            {
                "$match": {
                    "collection_slug": collection_slug,
                    "family": {"$exists": True, "$ne": None, "$ne": ""},
                    "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
                }
            },
            {"$group": {"_id": "$family"}},
            {"$count": "total"}
        ]
        families_with_images_result = await db.products.aggregate(families_with_images_pipeline).to_list(1)
        families_with_images = families_with_images_result[0]['total'] if families_with_images_result else 0
        
        coverage_pct = (with_images / total_products * 100) if total_products > 0 else 0
        family_coverage_pct = (families_with_images / total_families * 100) if total_families > 0 else 0
        
        status = "✅" if coverage_pct >= 95 else "⚠️" if coverage_pct >= 80 else "❌"
        
        print(f"{status} {collection_name} ({collection_slug})")
        print(f"   Products: {with_images:,} / {total_products:,} ({coverage_pct:.1f}%)")
        print(f"   Families: {families_with_images} / {total_families} ({family_coverage_pct:.1f}%)")
        print()
        
        overall_stats.append({
            'slug': collection_slug,
            'name': collection_name,
            'total_products': total_products,
            'with_images': with_images,
            'coverage_pct': coverage_pct,
            'total_families': total_families,
            'families_with_images': families_with_images,
            'family_coverage_pct': family_coverage_pct
        })
    
    # Overall summary
    print("=" * 100)
    print("OVERALL SUMMARY")
    print("=" * 100)
    
    total_all = sum(s['total_products'] for s in overall_stats)
    with_images_all = sum(s['with_images'] for s in overall_stats)
    total_families_all = sum(s['total_families'] for s in overall_stats)
    families_with_images_all = sum(s['families_with_images'] for s in overall_stats)
    
    print(f"\nProducts: {with_images_all:,} / {total_all:,} ({with_images_all/total_all*100:.1f}%)")
    print(f"Families: {families_with_images_all} / {total_families_all} ({families_with_images_all/total_families_all*100:.1f}%)")
    
    # Collections needing attention
    needs_attention = [s for s in overall_stats if s['coverage_pct'] < 95]
    
    if needs_attention:
        print(f"\n⚠️  Collections needing attention ({len(needs_attention)}):")
        for stat in needs_attention:
            print(f"   - {stat['name']}: {stat['coverage_pct']:.1f}% product coverage")
    else:
        print(f"\n🎉 All collections have 95%+ image coverage!")
    
    print("\n" + "=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
