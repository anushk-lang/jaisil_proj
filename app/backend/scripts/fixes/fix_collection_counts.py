"""
Fix Collection Product Counts
Updates collection_slug for products to match collection slugs properly
"""
import os
from pymongo import MongoClient
from datetime import datetime, timezone

def fix_collection_slugs():
    mongo_url = os.environ.get('MONGO_URL')
    client = MongoClient(mongo_url)
    db = client['lumibright_cms']
    
    print("=" * 70)
    print("FIXING COLLECTION PRODUCT COUNTS")
    print("=" * 70)
    
    # Mapping of what needs to be fixed
    fixes = [
        # Products with family/series starting with these patterns
        {"pattern": "^FLEX", "collection_slug": "lumi-flex"},
        {"pattern": "^TRONIX", "collection_slug": "lumi-tronix"},
        {"pattern": "^RETRO", "collection_slug": "lumi-retro"},
        {"pattern": "^SOLAR", "collection_slug": "lumi-solar"},
    ]
    
    total_updated = 0
    
    for fix in fixes:
        # Find products by family pattern
        query = {"family": {"$regex": fix["pattern"], "$options": "i"}}
        count = db.products.count_documents(query)
        
        if count > 0:
            print(f"\nFound {count} products with family matching '{fix['pattern']}'")
            print(f"  Setting collection_slug to: {fix['collection_slug']}")
            
            result = db.products.update_many(
                query,
                {
                    "$set": {
                        "collection_slug": fix["collection_slug"],
                        "collection_fix_date": datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            
            print(f"  ✓ Updated {result.modified_count} products")
            total_updated += result.modified_count
    
    print("\n" + "=" * 70)
    print(f"TOTAL UPDATED: {total_updated} products")
    print("=" * 70)
    
    # Verify new counts
    print("\nVerifying collection counts:")
    collections_to_check = ['lumi-flex', 'lumi-tronix', 'lumi-retro', 'lumi-solar']
    
    for col_slug in collections_to_check:
        count = db.products.count_documents({
            "collection_slug": col_slug,
            "$or": [{"variant_of": {"$exists": False}}, {"variant_of": None}]
        })
        print(f"  {col_slug}: {count} parent products")
    
    client.close()

if __name__ == "__main__":
    fix_collection_slugs()
