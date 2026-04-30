"""
Batch Process Catalog Images
- Fetches all products from MongoDB
- Processes each product's primary image
- Saves processed images to /app/processed_images/
- Updates database with new image URLs (optional)
"""

import os
import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pathlib import Path
from datetime import datetime, timezone
import json
from image_processor import ProductImageProcessor

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = 'lumibright_cms'

# Output directory
PROCESSED_DIR = '/app/processed_images'
os.makedirs(PROCESSED_DIR, exist_ok=True)


async def get_all_products_with_images():
    """Fetch all products that have images"""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Find products with at least one image
    products = await db.products.find({
        'images': {'$exists': True, '$ne': [], '$ne': None},
        'images.0': {'$exists': True}
    }).to_list(length=None)
    
    client.close()
    return products


async def update_product_image_url(product_id: str, processed_url: str):
    """Update product with processed image URL"""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    result = await db.products.update_one(
        {'product_id': product_id},
        {
            '$set': {
                'processed_image_url': processed_url,
                'image_processed_at': datetime.now(timezone.utc)
            }
        }
    )
    
    client.close()
    return result.modified_count


async def process_catalog_images(
    limit: int = None,
    update_database: bool = False,
    skip_existing: bool = True
):
    """
    Batch process all catalog images
    
    Args:
        limit: Process only first N products (for testing)
        update_database: Whether to update product records with processed URLs
        skip_existing: Skip products that already have processed images
    """
    print("=" * 80)
    print("LUMIBRIGHT CATALOG IMAGE PROCESSING PIPELINE")
    print("=" * 80)
    
    # Initialize processor
    processor = ProductImageProcessor(
        target_size=(1200, 1200),
        product_fill_ratio=0.85,
        background_color=(255, 255, 255)
    )
    
    # Fetch products
    print(f"\n[1/4] Fetching products from database...")
    products = await get_all_products_with_images()
    
    if limit:
        products = products[:limit]
    
    print(f"✓ Found {len(products)} products with images")
    
    # Processing stats
    stats = {
        'total': len(products),
        'processed': 0,
        'skipped': 0,
        'failed': 0,
        'errors': []
    }
    
    print(f"\n[2/4] Processing images...")
    print("-" * 80)
    
    for i, product in enumerate(products, 1):
        product_id = product.get('product_id')
        product_name = product.get('name', 'Unknown')
        sku = product.get('sku', 'Unknown')
        original_url = product['images'][0]
        
        # Check if already processed
        if skip_existing and product.get('processed_image_url'):
            print(f"[{i}/{len(products)}] SKIP: {sku} (already processed)")
            stats['skipped'] += 1
            continue
        
        try:
            # Generate output filename
            safe_sku = "".join(c if c.isalnum() else "_" for c in sku)
            output_filename = f"{safe_sku}.png"
            output_path = os.path.join(PROCESSED_DIR, output_filename)
            
            print(f"[{i}/{len(products)}] Processing: {sku} - {product_name[:50]}")
            print(f"  → Source: {original_url[:80]}...")
            
            # Process image
            processed_img, metadata = processor.process_image(
                original_url,
                output_path,
                skip_bg_removal=False
            )
            
            print(f"  ✓ Processed: {metadata['original_size']} → {metadata['final_size']}")
            print(f"  ✓ Saved to: {output_path}")
            
            # Update database if requested
            if update_database:
                # In production, upload to CDN and use that URL
                # For now, store local path
                processed_url = f"/processed_images/{output_filename}"
                await update_product_image_url(product_id, processed_url)
                print(f"  ✓ Database updated")
            
            stats['processed'] += 1
            
        except Exception as e:
            print(f"  ✗ FAILED: {str(e)}")
            stats['failed'] += 1
            stats['errors'].append({
                'sku': sku,
                'product_id': product_id,
                'error': str(e)
            })
        
        print()
    
    # Final report
    print("-" * 80)
    print(f"[3/4] Processing complete!")
    print(f"\n📊 STATISTICS:")
    print(f"  Total products: {stats['total']}")
    print(f"  ✅ Successfully processed: {stats['processed']}")
    print(f"  ⏭️  Skipped (already done): {stats['skipped']}")
    print(f"  ❌ Failed: {stats['failed']}")
    
    if stats['errors']:
        print(f"\n⚠️  ERRORS:")
        for error in stats['errors'][:10]:  # Show first 10
            print(f"  - {error['sku']}: {error['error']}")
    
    # Save report
    report_path = os.path.join(PROCESSED_DIR, f"processing_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    with open(report_path, 'w') as f:
        json.dump(stats, f, indent=2)
    
    print(f"\n[4/4] Report saved to: {report_path}")
    print("=" * 80)
    
    return stats


if __name__ == "__main__":
    # Parse command line args
    import argparse
    
    parser = argparse.ArgumentParser(description='Process catalog images')
    parser.add_argument('--limit', type=int, help='Process only first N products (for testing)')
    parser.add_argument('--update-db', action='store_true', help='Update database with processed URLs')
    parser.add_argument('--reprocess', action='store_true', help='Reprocess images that were already done')
    
    args = parser.parse_args()
    
    # Run async function
    asyncio.run(process_catalog_images(
        limit=args.limit,
        update_database=args.update_db,
        skip_existing=not args.reprocess
    ))
