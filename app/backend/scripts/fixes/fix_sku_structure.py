"""
Fix SKU Structure: Normalize all SKU entries to have sku_code field
"""
import os
from pymongo import MongoClient
from datetime import datetime, timezone

def fix_sku_structure():
    mongo_url = os.environ.get('MONGO_URL')
    client = MongoClient(mongo_url)
    db = client['lumibright_cms']
    
    print("=" * 70)
    print("SKU STRUCTURE FIX")
    print("=" * 70)
    
    # Find all parent products with SKUs
    parents = db.products.find({"skus": {"$exists": True, "$ne": []}})
    
    updated = 0
    errors = 0
    
    for parent in parents:
        try:
            skus = parent.get('skus', [])
            fixed_skus = []
            needs_fix = False
            
            for sku in skus:
                if isinstance(sku, dict):
                    # If sku_code is missing but sku exists, use that
                    if not sku.get('sku_code') and sku.get('sku'):
                        sku['sku_code'] = sku['sku']
                        needs_fix = True
                    # If both are missing, use base_code
                    elif not sku.get('sku_code') and not sku.get('sku'):
                        sku['sku_code'] = parent.get('base_code', 'UNKNOWN')
                        needs_fix = True
                    
                    fixed_skus.append(sku)
                elif isinstance(sku, str):
                    # Convert string SKU to proper structure
                    fixed_skus.append({"sku_code": sku})
                    needs_fix = True
            
            if needs_fix and fixed_skus:
                db.products.update_one(
                    {"_id": parent["_id"]},
                    {
                        "$set": {
                            "skus": fixed_skus,
                            "sku_fix_date": datetime.now(timezone.utc).isoformat()
                        }
                    }
                )
                updated += 1
                
                if updated % 100 == 0:
                    print(f"  Progress: {updated} products fixed...")
        
        except Exception as e:
            errors += 1
            print(f"  Error fixing {parent.get('base_code')}: {e}")
    
    print("\n" + "=" * 70)
    print(f"✓ Products updated: {updated}")
    print(f"✗ Errors: {errors}")
    print("=" * 70)
    
    client.close()

if __name__ == "__main__":
    fix_sku_structure()
