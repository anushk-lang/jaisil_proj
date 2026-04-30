#!/usr/bin/env python3
"""
Migration script to populate top-level wattage and lumen_output fields
from SKU data for product filtering.
"""

from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

def migrate_wattage_lumen():
    client = MongoClient(os.environ['MONGO_URL'])
    db = client['lumibright_cms']
    
    print("Starting migration: populating wattage and lumen_output fields...")
    
    # Find all products with SKUs
    products = db.products.find({'skus.0': {'$exists': True}})
    
    updated_count = 0
    skipped_count = 0
    
    for product in products:
        skus = product.get('skus', [])
        
        if not skus:
            skipped_count += 1
            continue
        
        # Extract unique wattage values from SKUs
        wattages = set()
        lumens = set()
        
        for sku in skus:
            power = sku.get('power')
            lumen = sku.get('lumen_output')
            
            if power:
                # Power might be like "12W" or just "12"
                try:
                    wattage_val = float(str(power).replace('W', '').strip())
                    wattages.add(wattage_val)
                except (ValueError, AttributeError):
                    pass
            
            if lumen:
                try:
                    lumen_val = int(lumen)
                    lumens.add(lumen_val)
                except (ValueError, AttributeError, TypeError):
                    pass
        
        # Update the product with aggregated values
        update_data = {}
        
        if wattages:
            # Store as array of available wattages for this product
            update_data['wattage'] = sorted(list(wattages))
        
        if lumens:
            # Store as array of available lumen outputs
            update_data['lumen_output'] = sorted(list(lumens))
        
        if update_data:
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': update_data}
            )
            updated_count += 1
            print(f"✓ Updated {product.get('family', 'Unknown')}: wattage={update_data.get('wattage')}, lumens={update_data.get('lumen_output')}")
        else:
            skipped_count += 1
    
    print(f"\n✅ Migration complete!")
    print(f"   - Updated: {updated_count} products")
    print(f"   - Skipped: {skipped_count} products (no SKU data)")
    
    # Show sample of updated data
    print("\n📊 Sample of updated products:")
    sample = db.products.find({'wattage': {'$exists': True}}).limit(3)
    for prod in sample:
        print(f"   {prod.get('family')}: {prod.get('wattage')}W, {prod.get('lumen_output')}lm")

if __name__ == '__main__':
    migrate_wattage_lumen()
