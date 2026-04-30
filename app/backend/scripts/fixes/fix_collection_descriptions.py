"""
Fix Collection Descriptions Script
Updates the descriptions in brands collection to use properly spaced names.
Converts: LUMIINDOOR → LUMI INDOOR in all description text.
"""

from pymongo import MongoClient
import os
import re

# Mapping of incorrect names to correct names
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
    'LUMISOLAR': 'LUMI SOLAR'
}

def fix_descriptions():
    """Update collection names in description text"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    brands_collection = db.brands
    
    print("🔧 Fixing collection descriptions...")
    print("-" * 60)
    
    updated_count = 0
    
    # Get all brands
    brands = list(brands_collection.find({}))
    
    for brand in brands:
        desc = brand.get('description', '')
        updated_desc = desc
        
        # Replace all old names with new names in the description
        for old_name, new_name in NAME_CORRECTIONS.items():
            if old_name in updated_desc:
                updated_desc = updated_desc.replace(old_name, new_name)
        
        # Update if description changed
        if updated_desc != desc:
            brands_collection.update_one(
                {'_id': brand['_id']},
                {'$set': {'description': updated_desc}}
            )
            print(f"✅ Updated description for: {brand['name']}")
            print(f"   Before: {desc[:60]}...")
            print(f"   After:  {updated_desc[:60]}...")
            updated_count += 1
    
    print("-" * 60)
    print(f"✅ Updated {updated_count} collection descriptions")
    
    client.close()

if __name__ == '__main__':
    fix_descriptions()
