#!/usr/bin/env python3
"""
Fix SPOT LIGHT products incorrectly marked as track-mounted
"""

import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv('/app/backend/.env')
mongo_url = os.environ['MONGO_URL']
db_name = os.environ.get('DB_NAME', 'lumibright_cms')


async def fix_spot_lights():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 80)
    print("FIX SPOT LIGHT + TRACK-MOUNTED PRODUCTS")
    print("=" * 80)
    
    # Find all SPOT LIGHT + track-mounted parent products WITHOUT "track" in name
    print("\n[1] Finding misclassified SPOT LIGHT products...")
    
    cursor = db.products.find(
        {
            'category': 'SPOT LIGHT',
            'mounting_type_slug': 'track-mounted',
            'variant_of': None,
            'name': {'$not': {'$regex': 'track', '$options': 'i'}}
        },
        {'_id': 1, 'name': 1}
    )
    
    products = await cursor.to_list(500)
    
    print(f"  Found {len(products)} SPOT LIGHT products incorrectly marked as track-mounted")
    
    if len(products) == 0:
        print("  Nothing to fix!")
        client.close()
        return
    
    # Update them all to 'recessed' (most common for spot lights)
    print("\n[2] Updating to 'recessed' mounting...")
    
    product_ids = [p['_id'] for p in products]
    
    result = await db.products.update_many(
        {'_id': {'$in': product_ids}},
        {'$set': {'mounting_type_slug': 'recessed'}}
    )
    
    print(f"  ✓ Updated {result.modified_count} products to recessed mounting")
    
    # Show first 10 updated
    print("\n  Sample updated products:")
    for p in products[:10]:
        print(f"    {p['name']}")
    
    # Rebuild mounting_types
    print("\n[3] Rebuilding mounting_types collection...")
    
    pipeline = [
        {'$match': {'is_accessory': {'$ne': True}, '$or': [{'variant_of': {'$exists': False}}, {'variant_of': None}]}},
        {'$group': {'_id': '$mounting_type_slug', 'count': {'$sum': 1}}}
    ]
    
    counts = await db.products.aggregate(pipeline).to_list(100)
    
    display = {
        'track-mounted': ('Track Mounted', 1),
        'magnetic': ('Magnetic', 2),
        'recessed': ('Recessed', 3),
        'wall-mounted': ('Wall Mounted', 4),
        'surface-mounted': ('Surface Mounted', 5),
        'pole-mounted': ('Pole Mounted', 6),
        'suspended-pendant': ('Suspended / Pendant', 7),
        'floor-recessed': ('Floor Recessed', 8),
        'ground-in-ground': ('Ground / In-Ground', 9),
        'ground-mounted': ('Ground Mounted', 10),
    }
    
    await db.mounting_types.delete_many({})
    
    docs = []
    for c in counts:
        slug = c['_id']
        if not slug or slug == 'accessory':
            continue
        name, order = display.get(slug, (slug.replace('-', ' ').title(), 99))
        docs.append({
            'slug': slug,
            'name': name,
            'display_order': order,
            'parent_product_count': c['count']
        })
    
    docs.sort(key=lambda x: x['display_order'])
    
    if docs:
        await db.mounting_types.insert_many(docs)
    
    print(f"  ✓ Rebuilt {len(docs)} mounting types:")
    for d in docs[:10]:
        print(f"    {d['name']}: {d['parent_product_count']}")
    
    # Final verification
    print("\n[4] FINAL COUNTS:")
    
    spot_track = await db.products.count_documents({
        'category': 'SPOT LIGHT',
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    
    spot_recessed = await db.products.count_documents({
        'category': 'SPOT LIGHT',
        'mounting_type_slug': 'recessed',
        'variant_of': None
    })
    
    track_total = await db.products.count_documents({
        'mounting_type_slug': 'track-mounted',
        'variant_of': None
    })
    
    track_light_cat = await db.products.count_documents({
        'category': 'TRACK LIGHT',
        'variant_of': None
    })
    
    print(f"\n  SPOT LIGHT + track-mounted: {spot_track} (target: ~28)")
    print(f"  SPOT LIGHT + recessed: {spot_recessed}")
    print(f"  Total track-mounted: {track_total}")
    print(f"  TRACK LIGHT category: {track_light_cat}")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE!")
    print("=" * 80)
    
    client.close()


if __name__ == '__main__':
    asyncio.run(fix_spot_lights())
