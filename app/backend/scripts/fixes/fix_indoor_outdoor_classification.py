"""
Data Correction Script: Indoor/Outdoor Product Classification
Fixes misclassified products based on IP rating analysis
"""

import os
import sys
from pymongo import MongoClient
from datetime import datetime, timezone
import pandas as pd
from pathlib import Path

# MongoDB connection
MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "lumibright_cms"

# Classification rules based on reference site analysis
INDOOR_IP_RATINGS = ['IP20', 'IP32', 'IP40', 'IP44']
OUTDOOR_IP_RATINGS = ['IP54', 'IP65', 'IP66', 'IP67', 'IP68', 'IP69']

def classify_by_ip_rating(ip_rating):
    """Determine collection based on IP rating"""
    if not ip_rating or ip_rating == 'nan' or ip_rating == '':
        return None
    
    ip_clean = str(ip_rating).strip().upper()
    
    # Handle combo ratings like "IP65/IP20" - take the higher protection level
    if '/' in ip_clean:
        ratings = ip_clean.split('/')
        for r in ratings:
            r = r.strip()
            if r in OUTDOOR_IP_RATINGS:
                return 'lumi-outdoor'
        return 'lumi-indoor'
    
    # Handle variations like "IP64(Spray Silicone)"
    ip_base = ip_clean.split('(')[0].strip()
    
    if ip_base in INDOOR_IP_RATINGS:
        return 'lumi-indoor'
    elif ip_base in OUTDOOR_IP_RATINGS:
        return 'lumi-outdoor'
    else:
        return None

def main():
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("=" * 80)
    print("INDOOR/OUTDOOR CLASSIFICATION FIX")
    print("=" * 80)
    print(f"Started at: {datetime.now()}")
    
    # Load master Excel file to fill missing IP ratings
    print("\n[1/4] Loading master Excel file...")
    df = pd.read_excel('/tmp/lumibright_master.xlsx')
    print(f"  Loaded {len(df)} products from master file")
    
    # Create lookup dictionary: Item Code -> IP Rate
    ip_lookup = {}
    for _, row in df.iterrows():
        item_code = row.get('Item Code')
        ip_rate = row.get('IP Rate')
        if pd.notna(item_code) and pd.notna(ip_rate):
            ip_lookup[str(item_code).strip()] = str(ip_rate).strip()
    
    print(f"  Created IP rating lookup with {len(ip_lookup)} entries")
    
    # Step 1: Fill missing IP ratings from master file
    print("\n[2/4] Filling missing IP ratings from master file...")
    products_with_missing_ip = list(db.products.find({
        'collection_slug': {'$in': ['lumi-indoor', 'lumi-outdoor']},
        '$or': [
            {'ip_rating': {'$exists': False}},
            {'ip_rating': None},
            {'ip_rating': ''},
            {'ip_rating': 'nan'}
        ]
    }, {'_id': 1, 'sku': 1, 'base_code': 1, 'name': 1}))
    
    filled_count = 0
    for product in products_with_missing_ip:
        # Try to find IP rating using SKU or base_code
        sku = product.get('sku', '').strip()
        base_code = product.get('base_code', '').strip()
        
        ip_rating = None
        if sku and sku in ip_lookup:
            ip_rating = ip_lookup[sku]
        elif base_code and base_code in ip_lookup:
            ip_rating = ip_lookup[base_code]
        
        if ip_rating:
            db.products.update_one(
                {'_id': product['_id']},
                {
                    '$set': {
                        'ip_rating': ip_rating,
                        'updated_at': datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            filled_count += 1
    
    print(f"  ✓ Filled {filled_count} missing IP ratings")
    
    # Step 2: Reclassify products in lumi-indoor that should be outdoor
    print("\n[3/4] Reclassifying LUMI-INDOOR → LUMI-OUTDOOR...")
    
    indoor_to_outdoor = list(db.products.find({
        'collection_slug': 'lumi-indoor',
        'ip_rating': {'$in': OUTDOOR_IP_RATINGS}
    }, {'_id': 1, 'base_code': 1, 'name': 1, 'ip_rating': 1, 'category': 1}))
    
    print(f"  Found {len(indoor_to_outdoor)} products to reclassify")
    
    if indoor_to_outdoor:
        # Show sample
        print("\n  Sample products being moved:")
        for p in indoor_to_outdoor[:5]:
            print(f"    • {p.get('base_code', 'N/A'):<15} | {p.get('name', 'N/A')[:35]:<35} | IP {p.get('ip_rating')}")
        
        # Bulk update
        result = db.products.update_many(
            {
                'collection_slug': 'lumi-indoor',
                'ip_rating': {'$in': OUTDOOR_IP_RATINGS}
            },
            {
                '$set': {
                    'collection_slug': 'lumi-outdoor',
                    'collection_name': 'LUMI OUTDOOR',
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
        print(f"\n  ✓ Moved {result.modified_count} products to lumi-outdoor")
    
    # Step 3: Reclassify products in lumi-outdoor that should be indoor
    print("\n[4/4] Reclassifying LUMI-OUTDOOR → LUMI-INDOOR...")
    
    outdoor_to_indoor = list(db.products.find({
        'collection_slug': 'lumi-outdoor',
        'ip_rating': {'$in': INDOOR_IP_RATINGS}
    }, {'_id': 1, 'base_code': 1, 'name': 1, 'ip_rating': 1, 'category': 1}))
    
    print(f"  Found {len(outdoor_to_indoor)} products to reclassify")
    
    if outdoor_to_indoor:
        # Show sample
        print("\n  Sample products being moved:")
        for p in outdoor_to_indoor[:5]:
            print(f"    • {p.get('base_code', 'N/A'):<15} | {p.get('name', 'N/A')[:35]:<35} | IP {p.get('ip_rating')}")
        
        # Bulk update
        result = db.products.update_many(
            {
                'collection_slug': 'lumi-outdoor',
                'ip_rating': {'$in': INDOOR_IP_RATINGS}
            },
            {
                '$set': {
                    'collection_slug': 'lumi-indoor',
                    'collection_name': 'LUMI INDOOR',
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
        print(f"\n  ✓ Moved {result.modified_count} products to lumi-indoor")
    
    # Final verification
    print("\n" + "=" * 80)
    print("POST-FIX VERIFICATION")
    print("=" * 80)
    
    # Check current state
    total_indoor = db.products.count_documents({'collection_slug': 'lumi-indoor'})
    total_outdoor = db.products.count_documents({'collection_slug': 'lumi-outdoor'})
    
    print(f"\nNew totals:")
    print(f"  lumi-indoor: {total_indoor} products")
    print(f"  lumi-outdoor: {total_outdoor} products")
    
    # Verify no more misclassifications
    remaining_indoor_misclass = db.products.count_documents({
        'collection_slug': 'lumi-indoor',
        'ip_rating': {'$in': OUTDOOR_IP_RATINGS}
    })
    
    remaining_outdoor_misclass = db.products.count_documents({
        'collection_slug': 'lumi-outdoor',
        'ip_rating': {'$in': INDOOR_IP_RATINGS}
    })
    
    print(f"\nRemaining misclassifications:")
    print(f"  Indoor with outdoor IP: {remaining_indoor_misclass}")
    print(f"  Outdoor with indoor IP: {remaining_outdoor_misclass}")
    
    if remaining_indoor_misclass == 0 and remaining_outdoor_misclass == 0:
        print("\n✓ SUCCESS: All products correctly classified!")
    else:
        print("\n⚠ WARNING: Some misclassifications remain")
    
    # Show IP rating distribution after fix
    print("\n\nFinal IP Rating Distribution:")
    print("\nLUMI-INDOOR:")
    for doc in db.products.aggregate([
        {'$match': {'collection_slug': 'lumi-indoor'}},
        {'$group': {'_id': '$ip_rating', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 10}
    ]):
        ip = doc['_id'] if doc['_id'] else 'MISSING'
        print(f"  {ip:<10} {doc['count']:>5} products")
    
    print("\nLUMI-OUTDOOR:")
    for doc in db.products.aggregate([
        {'$match': {'collection_slug': 'lumi-outdoor'}},
        {'$group': {'_id': '$ip_rating', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 10}
    ]):
        ip = doc['_id'] if doc['_id'] else 'MISSING'
        print(f"  {ip:<10} {doc['count']:>5} products")
    
    print("\n" + "=" * 80)
    print(f"Completed at: {datetime.now()}")
    print("=" * 80)

if __name__ == "__main__":
    main()
