"""
Process specific product images for testing
Usage: python3 process_specific.py <product_id_1> <product_id_2> ...
"""

import asyncio
import sys
import os
from motor.motor_asyncio import AsyncIOMotorClient
from image_processor import ProductImageProcessor
from datetime import datetime

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = 'lumibright_cms'
PROCESSED_DIR = '/app/processed_images'
os.makedirs(PROCESSED_DIR, exist_ok=True)


async def process_products_by_category(category: str, limit: int = 10):
    """Process products from a specific category"""
    
    # Initialize processor
    processor = ProductImageProcessor(
        target_size=(1200, 1200),
        product_fill_ratio=0.85,
        background_color=(255, 255, 255)
    )
    
    # Connect to DB
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Fetch products
    print(f"Fetching {limit} products from category: {category}")
    products = await db.products.find({
        'category': category,
        'images': {'$exists': True, '$ne': [], '$ne': None},
        'images.0': {'$exists': True}
    }).limit(limit).to_list(length=limit)
    
    print(f"✓ Found {len(products)} products\n")
    
    processed_count = 0
    
    for i, product in enumerate(products, 1):
        product_id = product['product_id']
        base_code = product.get('base_code', product_id[:8])
        name = product.get('name', 'Unknown')
        original_url = product['images'][0]
        
        try:
            # Use product_id for filename (unique and safe)
            output_filename = f"{product_id}.png"
            output_path = os.path.join(PROCESSED_DIR, output_filename)
            
            print(f"[{i}/{len(products)}] {base_code}")
            print(f"  Name: {name}")
            print(f"  Source: {original_url}")
            
            # Process
            processed_img, metadata = processor.process_image(
                original_url,
                output_path,
                skip_bg_removal=False
            )
            
            print(f"  ✓ {metadata['original_size']} → {metadata['final_size']}")
            
            # Update database with processed URL
            await db.products.update_one(
                {'product_id': product_id},
                {'$set': {
                    'processed_image': f"/processed_images/{output_filename}",
                    'image_processed_at': datetime.utcnow()
                }}
            )
            
            processed_count += 1
            print(f"  ✓ Database updated\n")
            
        except Exception as e:
            print(f"  ✗ ERROR: {e}\n")
    
    client.close()
    
    print(f"\n{'='*60}")
    print(f"✅ Successfully processed {processed_count}/{len(products)} products")
    print(f"{'='*60}")


if __name__ == "__main__":
    category = sys.argv[1] if len(sys.argv) > 1 else "MAGNETIC LIGHT"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    asyncio.run(process_products_by_category(category, limit))
