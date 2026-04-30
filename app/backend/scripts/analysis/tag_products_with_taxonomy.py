"""
Intelligent Product Taxonomy Tagging Script
Tags products with application_slug and category_slug based on product characteristics
"""

from pymongo import MongoClient
import os
import re

def analyze_and_tag_products():
    """Intelligently tag products with taxonomy based on existing data"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    
    print("🔍 Analyzing Products and Tagging with Taxonomy...")
    print("=" * 80)
    
    # Get all applications for mapping
    applications = {
        'office': ['office', 'workplace', 'commercial', 'task'],
        'retail': ['retail', 'store', 'shop', 'display'],
        'hospitality': ['hotel', 'hospitality', 'restaurant', 'bar'],
        'healthcare': ['healthcare', 'medical', 'hospital', 'clinic'],
        'education': ['education', 'school', 'classroom', 'university'],
        'residential': ['residential', 'home', 'living', 'bedroom'],
        'industrial': ['industrial', 'warehouse', 'factory'],
        'landscape': ['landscape', 'garden', 'outdoor', 'exterior'],
        'architecture': ['architecture', 'facade', 'building', 'exterior']
    }
    
    # Category mapping based on product name/mounting type
    category_keywords = {
        'track-light': ['track', 'spotlight', 'spot light'],
        'downlight': ['downlight', 'down light', 'recessed'],
        'spot-light': ['spot', 'spotlight', 'adjustable'],
        'panel-light': ['panel', 'flat'],
        'pendant-light': ['pendant', 'suspended', 'hanging'],
        'magnetic-light': ['magnetic'],
        'task-light': ['task', 'desk'],
        'strip-light': ['strip', 'tape', 'flex'],
        'wall-light': ['wall', 'washer', 'sconce'],
        'ceiling-light': ['ceiling', 'surface'],
        'linear-light': ['linear', 'continuous']
    }
    
    # Process all products
    products = db.products.find({})
    updated_count = 0
    
    for product in products:
        update_fields = {}
        product_name_lower = product.get('name', '').lower()
        product_description = product.get('description', '').lower()
        mounting_types = product.get('mounting_types', [])
        
        # --- TAG CATEGORY ---
        # Try to determine category from name and mounting types
        if not product.get('category_slug'):
            category_found = None
            
            # Check name for category keywords
            for category_slug, keywords in category_keywords.items():
                for keyword in keywords:
                    if keyword in product_name_lower:
                        category_found = category_slug
                        break
                if category_found:
                    break
            
            # Fallback: Use mounting type
            if not category_found and mounting_types:
                mounting_type_lower = mounting_types[0].lower()
                if 'track' in mounting_type_lower:
                    category_found = 'track-light'
                elif 'recessed' in mounting_type_lower or 'ceiling recessed' in mounting_type_lower:
                    category_found = 'downlight'
                elif 'pendant' in mounting_type_lower or 'suspended' in mounting_type_lower:
                    category_found = 'pendant-light'
                elif 'panel' in mounting_type_lower:
                    category_found = 'panel-light'
                elif 'wall' in mounting_type_lower:
                    category_found = 'wall-light'
                elif 'surface' in mounting_type_lower:
                    category_found = 'ceiling-light'
                elif 'strip' in mounting_type_lower or 'linear' in mounting_type_lower:
                    category_found = 'linear-light'
            
            if category_found:
                update_fields['category_slug'] = category_found
        
        # --- TAG APPLICATIONS ---
        # Determine suitable applications based on product characteristics
        if not product.get('application_slug'):
            suitable_apps = []
            
            # Check description and name for application keywords
            combined_text = product_name_lower + ' ' + product_description
            
            for app_slug, keywords in applications.items():
                for keyword in keywords:
                    if keyword in combined_text:
                        if app_slug not in suitable_apps:
                            suitable_apps.append(app_slug)
                        break
            
            # Default applications based on mounting type and category
            if not suitable_apps:
                # Indoor recessed/track lights → Office, Retail, Hospitality, Residential
                if any(mt in ['Track Mounted', 'Ceiling Recessed'] for mt in mounting_types):
                    suitable_apps = ['office', 'retail', 'hospitality', 'residential']
                # Outdoor → Landscape, Architecture
                elif 'outdoor' in product.get('collection_slug', ''):
                    suitable_apps = ['landscape', 'architecture']
                # Pendant/Panel → Office, Education
                elif any(word in product_name_lower for word in ['panel', 'pendant', 'suspended']):
                    suitable_apps = ['office', 'education', 'hospitality']
                # Default to most common
                else:
                    suitable_apps = ['office', 'retail', 'residential']
            
            # Store as array (products can suit multiple applications)
            if suitable_apps:
                update_fields['application_slugs'] = suitable_apps  # Note: plural for array
        
        # Update product if we have new fields
        if update_fields:
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': update_fields}
            )
            updated_count += 1
            
            if updated_count <= 5:  # Show first 5 examples
                print(f"\n✅ {product['name'][:50]}...")
                if 'category_slug' in update_fields:
                    print(f"   Category: {update_fields['category_slug']}")
                if 'application_slugs' in update_fields:
                    print(f"   Applications: {', '.join(update_fields['application_slugs'])}")
    
    print(f"\n{'=' * 80}")
    print(f"✅ Tagged {updated_count} products with taxonomy")
    
    # Verify results
    print(f"\n📊 Final Status:")
    print(f"   Total Products: {db.products.count_documents({})}")
    print(f"   With collection_slug: {db.products.count_documents({'collection_slug': {'$exists': True}})}")
    print(f"   With category_slug: {db.products.count_documents({'category_slug': {'$exists': True}})}")
    print(f"   With application_slugs: {db.products.count_documents({'application_slugs': {'$exists': True}})}")
    
    # Show breakdown by collection
    print(f"\n📊 Products by Collection:")
    collections = db.brands.find({}, {'slug': 1, 'name': 1, '_id': 0})
    for col in collections:
        count = db.products.count_documents({'collection_slug': col['slug']})
        if count > 0:
            print(f"   {col['name']}: {count} products")
    
    client.close()

if __name__ == '__main__':
    analyze_and_tag_products()
