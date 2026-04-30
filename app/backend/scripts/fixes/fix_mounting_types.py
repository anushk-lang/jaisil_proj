"""
Fix Mounting Types: Add missing names and update product counts
"""
import os
from pymongo import MongoClient
from datetime import datetime, timezone

def slug_to_name(slug):
    """Convert slug to display name"""
    # Handle special cases
    special_cases = {
        "accessory": "Accessories",
        "ceiling-recessed": "Ceiling Recessed",
        "underwater-recessed": "Underwater Recessed",
        "track-mounted": "Track Mounted",
        "magnetic": "Magnetic",
        "ceiling-surface": "Ceiling Surface",
        "wall-mounted": "Wall Mounted",
        "floor-surface": "Floor Surface",
        "suspended-pendant": "Suspended/Pendant",
        "pole-mounted": "Pole Mounted",
        "inground-recessed": "Inground Recessed"
    }
    
    if slug in special_cases:
        return special_cases[slug]
    
    # Default: capitalize words
    return slug.replace('-', ' ').replace('_', ' ').title()

def fix_mounting_types():
    mongo_url = os.environ.get('MONGO_URL')
    client = MongoClient(mongo_url)
    db = client['lumibright_cms']
    
    print("=" * 70)
    print("FIXING MOUNTING TYPES")
    print("=" * 70)
    
    # Get all mounting types
    mounting_types = list(db.mounting_types.find({}))
    
    print(f"\nFound {len(mounting_types)} mounting types")
    
    updated = 0
    for mt in mounting_types:
        slug = mt.get('slug')
        
        # Check if name is missing
        if not mt.get('name'):
            # Generate name from slug
            name = slug_to_name(slug)
            
            print(f"  Fixing '{slug}' -> '{name}'")
            
            db.mounting_types.update_one(
                {"_id": mt["_id"]},
                {
                    "$set": {
                        "name": name,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            updated += 1
    
    print(f"\n✓ Updated {updated} mounting types with missing names")
    
    # Recalculate product counts (parent products only)
    print("\nRecalculating product counts...")
    
    for mt in db.mounting_types.find({}):
        slug = mt.get('slug')
        
        # Count parent products with this mounting type
        count = db.products.count_documents({
            "mounting_type_slug": slug,
            "$or": [
                {"variant_of": {"$exists": False}},
                {"variant_of": None}
            ]
        })
        
        db.mounting_types.update_one(
            {"slug": slug},
            {"$set": {"parent_product_count": count}}
        )
    
    print("✓ Product counts updated")
    
    print("\n" + "=" * 70)
    print("COMPLETE")
    print("=" * 70)
    
    # Show results
    print("\nMounting Types:")
    for mt in db.mounting_types.find({}).sort("parent_product_count", -1).limit(10):
        print(f"  {mt.get('name', '(unnamed)')}: {mt.get('parent_product_count', 0)} products")
    
    client.close()

if __name__ == "__main__":
    fix_mounting_types()
