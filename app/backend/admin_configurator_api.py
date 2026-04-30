"""
Backend API Endpoints for Configurator Data Management
Allows team to enhance, balance, and correct configurator data
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone
from pymongo import MongoClient
import os

# Router for admin/team configurator management
admin_router = APIRouter(prefix="/api/admin/configurator", tags=["Admin - Configurator"])

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'lumibright_cms')

def get_db():
    client = MongoClient(MONGO_URL)
    return client[DB_NAME]


class ProductMergeUpdate(BaseModel):
    """Request to update product merging configuration"""
    product_id: str
    merged_flat_products: bool
    variant_of: Optional[str] = None


class BulkMergeUpdate(BaseModel):
    """Bulk update for multiple products"""
    updates: List[ProductMergeUpdate]


@admin_router.get("/collections/{collection_slug}/stats")
async def get_collection_configurator_stats(collection_slug: str):
    """
    Get configurator statistics for a collection
    Shows how many products are merged, variants, need attention
    """
    db = get_db()
    
    total = db.products.count_documents({'collection_slug': collection_slug})
    
    base_products = db.products.count_documents({
        'collection_slug': collection_slug,
        '$or': [{'variant_of': None}, {'variant_of': {'$exists': False}}]
    })
    
    merged = db.products.count_documents({
        'collection_slug': collection_slug,
        'merged_flat_products': True
    })
    
    variants = db.products.count_documents({
        'collection_slug': collection_slug,
        'variant_of': {'$ne': None, '$exists': True}
    })
    
    # Find base codes with multiple products (need configurator)
    multi_variant_bases = list(db.products.aggregate([
        {'$match': {'collection_slug': collection_slug}},
        {'$group': {
            '_id': '$base_code',
            'count': {'$sum': 1},
            'merged_status': {'$first': '$merged_flat_products'}
        }},
        {'$match': {'count': {'$gt': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 20}
    ]))
    
    return {
        'collection_slug': collection_slug,
        'total_products': total,
        'base_products': base_products,
        'variants': variants,
        'merged_products': merged,
        'needs_attention': base_products - merged,
        'multi_variant_bases': len(multi_variant_bases),
        'sample_multi_variant': [
            {
                'base_code': item['_id'],
                'variant_count': item['count'],
                'merged_status': item.get('merged_status')
            }
            for item in multi_variant_bases[:10]
        ]
    }


@admin_router.post("/products/{product_id}/set-merged")
async def set_product_merged_status(
    product_id: str,
    merged: bool = Body(...),
    variant_of: Optional[str] = Body(None)
):
    """
    Set merged_flat_products flag for a product
    Also optionally set variant_of to link to parent
    """
    db = get_db()
    
    update_fields = {
        'merged_flat_products': merged,
        'updated_at': datetime.now(timezone.utc).isoformat()
    }
    
    if variant_of is not None:
        update_fields['variant_of'] = variant_of
    
    result = db.products.update_one(
        {'product_id': product_id},
        {'$set': update_fields}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {
        'success': True,
        'product_id': product_id,
        'merged_flat_products': merged,
        'variant_of': variant_of
    }


@admin_router.post("/collections/{collection_slug}/enable-configurator")
async def enable_configurator_for_collection(collection_slug: str):
    """
    Enable configurator for all base products in a collection
    Sets merged_flat_products = True for products without variant_of
    """
    db = get_db()
    
    result = db.products.update_many(
        {
            'collection_slug': collection_slug,
            '$or': [{'variant_of': None}, {'variant_of': {'$exists': False}}]
        },
        {
            '$set': {
                'merged_flat_products': True,
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    return {
        'success': True,
        'collection_slug': collection_slug,
        'products_updated': result.modified_count,
        'message': f'Configurator enabled for {result.modified_count} base products'
    }


@admin_router.post("/collections/{collection_slug}/bulk-update")
async def bulk_update_products(collection_slug: str, updates: BulkMergeUpdate):
    """
    Bulk update multiple products
    Useful for correcting variant relationships or merging status
    """
    db = get_db()
    
    updated = 0
    errors = []
    
    for update in updates.updates:
        try:
            update_fields = {
                'merged_flat_products': update.merged_flat_products,
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
            
            if update.variant_of is not None:
                update_fields['variant_of'] = update.variant_of
            
            result = db.products.update_one(
                {'product_id': update.product_id},
                {'$set': update_fields}
            )
            
            if result.matched_count > 0:
                updated += 1
            else:
                errors.append(f"Product {update.product_id} not found")
        
        except Exception as e:
            errors.append(f"Error updating {update.product_id}: {str(e)}")
    
    return {
        'success': True,
        'updated': updated,
        'failed': len(errors),
        'errors': errors[:10]  # Return first 10 errors
    }


@admin_router.get("/collections/{collection_slug}/base-codes")
async def get_base_codes_with_variants(collection_slug: str, min_variants: int = 2):
    """
    Get all base codes that have multiple products (potential configurator candidates)
    Useful for identifying which products need variant organization
    """
    db = get_db()
    
    pipeline = [
        {'$match': {'collection_slug': collection_slug}},
        {'$group': {
            '_id': '$base_code',
            'count': {'$sum': 1},
            'product_ids': {'$push': '$product_id'},
            'sample_name': {'$first': '$name'},
            'merged_status': {'$first': '$merged_flat_products'}
        }},
        {'$match': {'count': {'$gte': min_variants}}},
        {'$sort': {'count': -1}},
        {'$limit': 100}
    ]
    
    results = list(db.products.aggregate(pipeline))
    
    return {
        'collection_slug': collection_slug,
        'total_base_codes_with_variants': len(results),
        'base_codes': [
            {
                'base_code': r['_id'],
                'variant_count': r['count'],
                'merged_status': r.get('merged_status'),
                'sample_name': r.get('sample_name'),
                'product_ids': r['product_ids']
            }
            for r in results
        ]
    }


@admin_router.post("/collections/{collection_slug}/fix-variants")
async def auto_fix_variant_relationships(
    collection_slug: str,
    base_code: str = Body(...),
    parent_product_id: str = Body(...)
):
    """
    Automatically fix variant relationships for a base_code
    Sets one product as parent (merged=True), others as variants (merged=False, variant_of=base_code)
    """
    db = get_db()
    
    # Get all products with this base_code
    products = list(db.products.find(
        {'collection_slug': collection_slug, 'base_code': base_code},
        {'product_id': 1, 'name': 1}
    ))
    
    if len(products) < 2:
        raise HTTPException(status_code=400, detail="Base code must have at least 2 products")
    
    # Set parent
    db.products.update_one(
        {'product_id': parent_product_id},
        {'$set': {
            'merged_flat_products': True,
            'variant_of': None,
            'updated_at': datetime.now(timezone.utc).isoformat()
        }}
    )
    
    # Set all others as variants
    other_ids = [p['product_id'] for p in products if p['product_id'] != parent_product_id]
    
    db.products.update_many(
        {'product_id': {'$in': other_ids}},
        {'$set': {
            'merged_flat_products': False,
            'variant_of': base_code,
            'updated_at': datetime.now(timezone.utc).isoformat()
        }}
    )
    
    return {
        'success': True,
        'base_code': base_code,
        'parent_product_id': parent_product_id,
        'variants_set': len(other_ids),
        'message': f'Set {len(other_ids)} products as variants of {base_code}'
    }


# Export router to be included in main app
configurator_admin_router = admin_router
