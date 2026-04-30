"""
Assign specialized TRONIX categories to LUMI-TRONIX products
Based on product names and existing categories
"""
from dotenv import load_dotenv
import os
load_dotenv('.env')

from pymongo import MongoClient, UpdateOne

client = MongoClient(os.environ['MONGO_URL'])
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

def classify_tronix_product(product):
    """Classify a LUMI-TRONIX product into specialized category"""
    name = product.get('name', '').upper()
    category = product.get('category', '').upper()
    description = product.get('description', '').upper() if product.get('description') else ''
    
    # LED DRIVERS - need to classify as CV/CC and dimmable/non-dimmable
    if 'DRIVER' in category or 'DRIVER' in name:
        # Check if Constant Voltage or Constant Current
        is_cv = any(keyword in name for keyword in ['CONSTANT VOLTAGE', 'LT030V', 'LT060V', 'LT100V', 'LT150V', 'LT200V', 'LT300V', 'V0120', 'V0240', 'LT150V', 'LT200V'])
        is_cc = any(keyword in name for keyword in ['CONSTANT CURRENT', 'LT030C', 'LT060C', 'C0350', 'C0500', 'C0700', 'C1050', 'LT004C', 'LT006C', 'LT009C'])
        
        # Check if dimmable - look in name AND description
        dimmable_keywords = ['DIMMABLE', 'DIMMING', 'DALI', 'PWM', 'TRIAC', '0-10V', '1-10V', 'DIMMER', 'DIM', 'PHASE']
        is_dimmable = any(keyword in name for keyword in dimmable_keywords) or \
                      any(keyword in description for keyword in dimmable_keywords)
        
        # Specific categorization
        if is_cv and is_dimmable:
            return ('cv-dimmable', 'CV DIMMABLE')
        elif is_cv:
            return ('cv-drivers', 'CV DRIVERS')
        elif is_cc and is_dimmable:
            return ('cc-dimmable', 'CC DIMMABLE')
        elif is_cc:
            return ('cc-drivers', 'CC DRIVERS')
        else:
            # Fallback heuristics - check SKU patterns
            # CV drivers typically have "V" in SKU: LT300V, LT200V, etc.
            # CC drivers typically have "C" in SKU: LT030C, LT060C, etc.
            if 'V0' in name or 'VOLTAGE' in name or any(x in name for x in ['LT030V', 'LT060V', 'LT100V', 'LT150V', 'LT200V', 'LT300V']):
                return ('cv-dimmable', 'CV DIMMABLE') if is_dimmable else ('cv-drivers', 'CV DRIVERS')
            else:
                return ('cc-dimmable', 'CC DIMMABLE') if is_dimmable else ('cc-drivers', 'CC DRIVERS')
    
    # CONTROLLERS
    if any(keyword in category for keyword in ['CONTROLLER', 'CONTROLER', 'TIMER']):
        return ('controller', 'CONTROLLER')
    
    # LED MODULES
    if 'MODULE' in category or 'MODULE' in name:
        return ('led-module', 'LED MODULE')
    
    # SENSORS
    if 'SENSOR' in category or 'SENSOR' in name or 'PHOTOCELL' in category:
        return ('sensors', 'SENSORS')
    
    # SMART DEVICES
    if 'WIFI' in name or 'SMART' in category:
        return ('smart-devices', 'SMART DEVICES')
    
    # LED COMPONENTS (smaller parts)
    if 'COMPONENT' in category:
        return ('led-component', 'LED COMPONENT')
    
    # Default
    return ('other', 'OTHER')


# Get all LUMI-TRONIX products
products = list(db.products.find({"collection_slug": "lumi-tronix"}))

print(f"Found {len(products)} LUMI-TRONIX products")
print("\nAnalyzing and assigning categories...")

# Statistics
category_stats = {}
updates = []

for product in products:
    slug, name = classify_tronix_product(product)
    
    # Track stats
    if slug not in category_stats:
        category_stats[slug] = 0
    category_stats[slug] += 1
    
    # Prepare update
    updates.append(
        UpdateOne(
            {"_id": product["_id"]},
            {"$set": {
                "tronix_category_slug": slug,
                "tronix_category_name": name
            }}
        )
    )

print("\n=== Category Distribution ===")
for slug, count in sorted(category_stats.items(), key=lambda x: -x[1]):
    print(f"{slug:25s} : {count:4d} products")

print(f"\nReady to update {len(updates)} products")
print("Proceeding with bulk update...")

# Execute bulk update
if updates:
    result = db.products.bulk_write(updates, ordered=False)
    print(f"\n✓ Updated {result.modified_count} products")
    print(f"  Matched: {result.matched_count}")
else:
    print("No updates needed")

print("\n=== Verification ===")
# Verify the update
verification = list(db.products.aggregate([
    {"$match": {"collection_slug": "lumi-tronix"}},
    {"$group": {
        "_id": "$tronix_category_slug",
        "name": {"$first": "$tronix_category_name"},
        "count": {"$sum": 1}
    }},
    {"$sort": {"count": -1}}
]))

print("\nUpdated TRONIX Categories:")
for v in verification:
    print(f"  {v['_id']:25s} ({v.get('name', 'N/A'):20s}): {v['count']:4d} products")

print("\n✓ TRONIX category assignment complete")
