"""
Migration script to add product_id to all products missing it.
This ensures consistent identification across the entire product catalog.
"""
import os
import uuid
from pymongo import MongoClient
from datetime import datetime, timezone

def add_product_ids():
    """Add product_id to all products that don't have it"""
    
    # Connect to MongoDB
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    client = MongoClient(mongo_url)
    db = client['lumibright_cms']
    
    # Find all products without product_id
    products_without_id = db.products.find({"product_id": {"$exists": False}})
    
    count = 0
    updated = 0
    errors = 0
    
    print("Starting migration to add product_id to products...")
    print("=" * 60)
    
    for product in products_without_id:
        count += 1
        try:
            # Generate a new UUID for this product
            new_product_id = str(uuid.uuid4())
            
            # Update the product with the new product_id
            result = db.products.update_one(
                {"_id": product["_id"]},
                {
                    "$set": {
                        "product_id": new_product_id,
                        "migration_date": datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            
            if result.modified_count > 0:
                updated += 1
                if updated % 1000 == 0:
                    print(f"Progress: {updated} products updated...")
            else:
                errors += 1
                print(f"Warning: Failed to update product {product.get('sku', product.get('_id'))}")
                
        except Exception as e:
            errors += 1
            print(f"Error updating product {product.get('sku', product.get('_id'))}: {e}")
    
    print("=" * 60)
    print(f"Migration complete!")
    print(f"  Total products processed: {count}")
    print(f"  Successfully updated: {updated}")
    print(f"  Errors: {errors}")
    
    # Verify the results
    total_products = db.products.count_documents({})
    products_with_id = db.products.count_documents({"product_id": {"$exists": True}})
    products_without_id = db.products.count_documents({"product_id": {"$exists": False}})
    
    print("\nVerification:")
    print(f"  Total products in database: {total_products}")
    print(f"  Products with product_id: {products_with_id}")
    print(f"  Products WITHOUT product_id: {products_without_id}")
    
    if products_without_id == 0:
        print("\n✓ SUCCESS: All products now have product_id!")
    else:
        print(f"\n⚠ WARNING: {products_without_id} products still missing product_id")
    
    client.close()

if __name__ == "__main__":
    add_product_ids()
