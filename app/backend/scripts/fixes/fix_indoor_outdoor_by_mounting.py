"""
Data Correction Script: Indoor/Outdoor Classification by Mounting Type & Category
Reclassifies products based on their intended installation location
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'lumibright_cms')

# Classification rules based on mounting type and category
# These define WHERE the product is INSTALLED, not just its IP protection level

OUTDOOR_MOUNTING_TYPES = [
    'wall-exterior',
    'bollard',
    'inground',
    'underwater',
    'pole',
    'ground',
    'facade',
    'landscape',
    'garden',
    'street'
]

INDOOR_MOUNTING_TYPES = [
    'ceiling-recessed',
    'track',
    'suspended',
    'pendant',
    'surface-ceiling',
    'ceiling-surface',
    'recessed',
    'magnetic',
    'surface-wall-interior',
    'gimbal'
]

OUTDOOR_CATEGORIES = [
    'bollard light',
    'flood light',
    'inground light',
    'underwater light',
    'street light',
    'garden light',
    'facade light',
    'landscape light',
    'pole light'
]

INDOOR_CATEGORIES = [
    'spot light',  # Ceiling-mounted spots are indoor
    'down light',  # Ceiling recessed downlights are indoor
    'pendant light',
    'track light',
    'ceiling light',
    'magnetic light',
    'suspended light'
]

def classify_product(product):
    """
    Determine if product should be indoor or outdoor based on mounting type and category
    Priority: mounting_type_slug > category > ip_rating (as tiebreaker)
    """
    mounting_slug = (product.get('mounting_type_slug') or '').lower()
    category = (product.get('category') or '').lower()
    ip_rating = (product.get('ip_rating') or '').upper()
    
    # Priority 1: Check mounting type slug
    for outdoor_mount in OUTDOOR_MOUNTING_TYPES:
        if outdoor_mount in mounting_slug:
            return 'lumi-outdoor'
    
    for indoor_mount in INDOOR_MOUNTING_TYPES:
        if indoor_mount in mounting_slug:
            return 'lumi-indoor'
    
    # Priority 2: Check category
    for outdoor_cat in OUTDOOR_CATEGORIES:
        if outdoor_cat in category:
            return 'lumi-outdoor'
    
    for indoor_cat in INDOOR_CATEGORIES:
        if indoor_cat in category:
            return 'lumi-indoor'
    
    # Priority 3: Fallback to IP rating (for products without clear mounting/category)
    outdoor_ips = ['IP54', 'IP65', 'IP66', 'IP67', 'IP68', 'IP69']
    indoor_ips = ['IP20', 'IP32', 'IP40', 'IP44']
    
    # Handle combo ratings like "IP65/IP20"
    if '/' in ip_rating:
        ratings = ip_rating.split('/')
        for r in ratings:
            r = r.strip()
            if r in outdoor_ips:
                return 'lumi-outdoor'
        return 'lumi-indoor'
    
    # Handle variations like "IP64(Spray Silicone)"
    ip_base = ip_rating.split('(')[0].strip()
    
    if ip_base in outdoor_ips:
        return 'lumi-outdoor'
    elif ip_base in indoor_ips:
        return 'lumi-indoor'
    
    # No clear classification
    return None


def main():
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("=" * 80)
    print("INDOOR/OUTDOOR RECLASSIFICATION BY MOUNTING TYPE & CATEGORY")
    print("=" * 80)
    print(f"Started at: {datetime.now()}")
    
    # Get all products in indoor/outdoor collections that are base products
    products = list(db.products.find({
        'collection_slug': {'$in': ['lumi-indoor', 'lumi-outdoor']},
        'merged_flat_products': True
    }))
    
    print(f"\nAnalyzing {len(products)} base products...")
    
    # Analyze each product
    reclassifications = {
        'outdoor_to_indoor': [],
        'indoor_to_outdoor': [],
        'no_change': []
    }
    
    for product in products:
        current_collection = product.get('collection_slug')
        correct_collection = classify_product(product)
        
        if correct_collection is None:
            # Can't determine - keep as is
            reclassifications['no_change'].append(product)
            continue
        
        if current_collection != correct_collection:
            if current_collection == 'lumi-outdoor' and correct_collection == 'lumi-indoor':
                reclassifications['outdoor_to_indoor'].append(product)
            else:
                reclassifications['indoor_to_outdoor'].append(product)
        else:
            reclassifications['no_change'].append(product)
    
    print("\n" + "=" * 80)
    print("ANALYSIS RESULTS")
    print("=" * 80)
    print(f"Products needing reclassification:")
    print(f"  lumi-outdoor → lumi-indoor: {len(reclassifications['outdoor_to_indoor'])}")
    print(f"  lumi-indoor → lumi-outdoor: {len(reclassifications['indoor_to_outdoor'])}")
    print(f"  Already correct: {len(reclassifications['no_change'])}")
    
    # Show samples
    print("\n" + "=" * 80)
    print("SAMPLE: OUTDOOR → INDOOR (first 10)")
    print("=" * 80)
    for p in reclassifications['outdoor_to_indoor'][:10]:
        mounting = p.get('mounting_type_slug', 'N/A')
        category = p.get('category', 'N/A')
        ip = p.get('ip_rating', 'N/A')
        print(f"  • {p.get('base_code', 'N/A'):<12} | {p.get('name', 'N/A')[:40]:<40} | Mount: {mounting:<20} | IP: {ip}")
    
    print("\n" + "=" * 80)
    print("SAMPLE: INDOOR → OUTDOOR (first 10)")
    print("=" * 80)
    for p in reclassifications['indoor_to_outdoor'][:10]:
        mounting = p.get('mounting_type_slug', 'N/A')
        category = p.get('category', 'N/A')
        ip = p.get('ip_rating', 'N/A')
        print(f"  • {p.get('base_code', 'N/A'):<12} | {p.get('name', 'N/A')[:40]:<40} | Mount: {mounting:<20} | IP: {ip}")
    
    # Ask for confirmation
    print("\n" + "=" * 80)
    print("READY TO EXECUTE RECLASSIFICATION")
    print("=" * 80)
    
    response = input("\nProceed with reclassification? (yes/no): ").strip().lower()
    
    if response != 'yes':
        print("\n❌ Aborted by user")
        return
    
    # Execute reclassification
    print("\n[1/2] Moving outdoor → indoor...")
    outdoor_to_indoor_ids = [p['_id'] for p in reclassifications['outdoor_to_indoor']]
    if outdoor_to_indoor_ids:
        result = db.products.update_many(
            {'_id': {'$in': outdoor_to_indoor_ids}},
            {
                '$set': {
                    'collection_slug': 'lumi-indoor',
                    'collection_name': 'LUMI INDOOR',
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
        print(f"  ✓ Moved {result.modified_count} products to lumi-indoor")
    
    print("\n[2/2] Moving indoor → outdoor...")
    indoor_to_outdoor_ids = [p['_id'] for p in reclassifications['indoor_to_outdoor']]
    if indoor_to_outdoor_ids:
        result = db.products.update_many(
            {'_id': {'$in': indoor_to_outdoor_ids}},
            {
                '$set': {
                    'collection_slug': 'lumi-outdoor',
                    'collection_name': 'LUMI OUTDOOR',
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
        print(f"  ✓ Moved {result.modified_count} products to lumi-outdoor")
    
    # Final verification
    print("\n" + "=" * 80)
    print("POST-FIX VERIFICATION")
    print("=" * 80)
    
    total_indoor = db.products.count_documents({
        'collection_slug': 'lumi-indoor',
        'merged_flat_products': True
    })
    total_outdoor = db.products.count_documents({
        'collection_slug': 'lumi-outdoor',
        'merged_flat_products': True
    })
    
    print(f"\nNew totals (base products):")
    print(f"  lumi-indoor: {total_indoor} products")
    print(f"  lumi-outdoor: {total_outdoor} products")
    
    # Check for remaining ceiling/track in outdoor
    remaining_indoor_types_in_outdoor = db.products.count_documents({
        'collection_slug': 'lumi-outdoor',
        'merged_flat_products': True,
        'mounting_type_slug': {'$regex': 'ceiling|track|recessed|pendant|suspended', '$options': 'i'}
    })
    
    print(f"\nRemaining ceiling/track/recessed in outdoor: {remaining_indoor_types_in_outdoor}")
    
    if remaining_indoor_types_in_outdoor == 0:
        print("\n✅ SUCCESS: All products correctly classified by mounting type!")
    else:
        print("\n⚠️  WARNING: Some ceiling/track products remain in outdoor")
    
    print("\n" + "=" * 80)
    print(f"Completed at: {datetime.now()}")
    print("=" * 80)


if __name__ == "__main__":
    main()
