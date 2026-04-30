"""
Fix Collection Names Script
Updates the brands collection to have correct spacing in names.
Converts: LUMIINDOOR → LUMI INDOOR, LUMIPRO → LUMI PRO, etc.
"""

from pymongo import MongoClient
import os

# Mapping of incorrect names to correct names from lumibright.co.uk reference
NAME_CORRECTIONS = {
    'LUMIINDOOR': 'LUMI INDOOR',
    'LUMIOUTDOOR': 'LUMI OUTDOOR',
    'LUMIPRO': 'LUMI PRO',
    'LUMIRETRO': 'LUMI RETRO',
    'LUMIFLEX': 'LUMI FLEX',
    'LUMITRONIX': 'LUMI TRONIX',
    'LUMIDECO': 'LUMI DECO',
    'LUMIARC': 'LUMI ARC',
    'LUMISYS': 'LUMI SYS',
    'LUMIVILLE': 'LUMI VILLE',
    'LUMIBRICK': 'LUMI BRICK',
    'LUMISOLAR': 'LUMI SOLAR',
    'LB PRO': 'LB PRO'  # Already correct
}

def fix_collection_names():
    """Update all collection names in the brands collection"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    brands_collection = db.brands
    
    print("🔧 Fixing collection names...")
    print("-" * 50)
    
    updated_count = 0
    
    for old_name, new_name in NAME_CORRECTIONS.items():
        result = brands_collection.update_one(
            {'name': old_name},
            {'$set': {'name': new_name}}
        )
        
        if result.matched_count > 0:
            print(f"✅ Updated: {old_name:20} → {new_name}")
            updated_count += 1
        else:
            # Check if it's already correct
            existing = brands_collection.find_one({'name': new_name})
            if existing:
                print(f"✓  Already correct: {new_name}")
            else:
                print(f"⚠️  Not found: {old_name}")
    
    print("-" * 50)
    print(f"✅ Updated {updated_count} collection names")
    
    # Verify changes
    print("\n📋 Current collection names:")
    for brand in brands_collection.find({}, {'name': 1, 'slug': 1, '_id': 0}).sort('name', 1):
        print(f"   • {brand['name']} ({brand['slug']})")
    
    client.close()

if __name__ == '__main__':
    fix_collection_names()
