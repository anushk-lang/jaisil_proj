#!/usr/bin/env python3
"""
Analyze all families in the LUMI-ARC collection
Helps identify which families to enhance next
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def analyze_lumiarc_families():
    """Get breakdown of all families in lumi-arc collection"""
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"LUMI-ARC COLLECTION - FAMILY ANALYSIS")
    print(f"{'='*80}\n")
    
    # Get all unique families in lumi-arc
    pipeline = [
        {'$match': {'collection_slug': 'lumi-arc'}},
        {'$group': {
            '_id': '$family',
            'count': {'$sum': 1},
            'sample_name': {'$first': '$name'},
            'sample_base_code': {'$first': '$base_code'}
        }},
        {'$sort': {'count': -1}}
    ]
    
    families = await db.products.aggregate(pipeline).to_list(length=100)
    
    total_products = await db.products.count_documents({'collection_slug': 'lumi-arc'})
    print(f"📊 Total products in LUMI-ARC: {total_products}\n")
    print(f"📋 Families breakdown:\n")
    
    for idx, family in enumerate(families, 1):
        family_name = family.get('_id') or '(No Family)'
        count = family.get('count')
        sample_base = family.get('sample_base_code', 'N/A')
        sample_name = family.get('sample_name', '')[:70]
        
        print(f"{idx:2d}. {family_name:20s} | {count:4d} products")
        print(f"    Base: {sample_base:10s} | Sample: {sample_name}")
        print()
    
    # Now check which families have configurators
    print(f"{'─'*80}")
    print(f"CONFIGURATOR STATUS CHECK")
    print(f"{'─'*80}\n")
    
    for family in families[:10]:  # Check top 10 families
        family_name = family.get('_id')
        if not family_name:
            continue
        
        # Check if any product in this family has a configurator
        products_with_config = await db.products.count_documents({
            'family': family_name,
            'configurator': {'$exists': True, '$ne': {}}
        })
        
        total_in_family = family.get('count')
        status = '✅ ENHANCED' if products_with_config > 0 else '❌ NOT ENHANCED'
        
        print(f"{family_name:20s} | {status} | {products_with_config}/{total_in_family} with configurator")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(analyze_lumiarc_families())
