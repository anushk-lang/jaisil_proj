"""
Fix Brand Slug Mismatch
Updates brand slugs to match product collection_slug format (with dashes)
"""

from pymongo import MongoClient
import os

SLUG_MAPPING = {
    'lumiindoor': 'lumi-indoor',
    'lumioutdoor': 'lumi-outdoor',
    'lumipro': 'lumi-pro',
    'lumiretro': 'lumi-retro',
    'lumiflex': 'lumi-flex',
    'lumitronix': 'lumi-tronix',
    'lumideco': 'lumi-deco',
    'lumiarc': 'lumi-arc',
    'lumisys': 'lumi-sys',
    'lumiville': 'lumi-ville',
    'lumibrick': 'lumi-brick',
    'lumisolar': 'lumi-solar',
    'lbpro': 'lb-pro'
}

def fix_brand_slugs():
    """Update brand slugs to match product collection_slug format"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    
    print("🔧 Fixing Brand Slugs...")
    print("=" * 80)
    
    for old_slug, new_slug in SLUG_MAPPING.items():
        result = db.brands.update_one(
            {'slug': old_slug},
            {'$set': {'slug': new_slug}}
        )
        
        if result.matched_count > 0:
            print(f"✅ Updated: {old_slug} → {new_slug}")
        else:
            print(f"⚠️  Not found: {old_slug}")
    
    print("=" * 80)
    print("✅ Brand slugs updated!")
    
    # Verify
    print("\n📊 Verification:")
    for new_slug in SLUG_MAPPING.values():
        brand = db.brands.find_one({'slug': new_slug})
        if brand:
            product_count = db.products.count_documents({'collection_slug': new_slug})
            print(f"  {brand['name']}: {product_count} products")
    
    client.close()

if __name__ == '__main__':
    fix_brand_slugs()
