#!/usr/bin/env python3
"""
Phase 2: Assign missing families by parsing product names
Strategy: Extract family name from product name patterns
"""

import os
import re
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

DRY_RUN = False  # Executing cleanup

print("=" * 100)
print(f"PHASE 2: FAMILY ASSIGNMENT - {'DRY RUN MODE' if DRY_RUN else 'EXECUTION MODE'}")
print("=" * 100)

def extract_family_from_name(product_name, collection_slug):
    """
    Extract family name from product name.
    
    Common patterns:
    - "LUMIBRIGHT ADLER LA9403..." → family: "ADLER"
    - "LUMIBRIGHT DUSTIN LA1163..." → family: "DUSTIN"  
    - "ILUME LBTMGA27..." → family: "ILUME"
    - "SLIMPSY LBMGA138..." → family: "SLIMPSY"
    - "LUMIBRIGHT [FAMILY] [REST]..." → family: [FAMILY]
    """
    
    if not product_name:
        return None
    
    # Clean up the name
    name = product_name.strip()
    
    # Remove common prefixes
    name = re.sub(r'^LUMIBRIGHT\s+', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^LUMI\s+', '', name, flags=re.IGNORECASE)
    
    # Pattern 1: First word (if it's all caps or title case and not a common word)
    words = name.split()
    if not words:
        return None
    
    first_word = words[0].strip()
    
    # Skip common descriptive words that aren't families
    skip_words = {
        'LED', 'THE', 'A', 'AN', 'WITH', 'FOR', 'AND', 'OR', 'IN', 'ON', 'AT',
        'BLACK', 'WHITE', 'SILVER', 'GOLD', 'GREY', 'GRAY',
        'ROUND', 'SQUARE', 'RECTANGULAR', 'LINEAR', 'CURVED',
        'WALL', 'CEILING', 'FLOOR', 'PENDANT', 'TRACK', 'RECESSED',
        'LIGHT', 'LIGHTING', 'LUMINAIRE', 'FIXTURE', 'LAMP'
    }
    
    if first_word.upper() not in skip_words and len(first_word) >= 3:
        # Check if it looks like a family name (mostly alphabetic)
        if re.match(r'^[A-Z][A-Za-z]{2,}$', first_word):
            return first_word.upper()
    
    return None

# Get all products without families
products_without_family = list(db.products.find({
    "is_accessory": {"$ne": True},
    "$or": [{"family": None}, {"family": ""}]
}, {
    'product_id': 1,
    'name': 1,
    'collection_slug': 1,
    'family': 1
}))

print(f"\n📊 Found {len(products_without_family)} products without families")

# Try to extract families
family_assignments = defaultdict(list)
successful_extractions = 0
failed_extractions = 0

for product in products_without_family:
    product_name = product.get('name', '')
    collection_slug = product.get('collection_slug', '')
    
    extracted_family = extract_family_from_name(product_name, collection_slug)
    
    if extracted_family:
        family_assignments[extracted_family].append({
            'product_id': product['product_id'],
            'name': product_name,
            'collection': collection_slug
        })
        successful_extractions += 1
    else:
        failed_extractions += 1

print(f"\n✅ Can automatically assign families to: {successful_extractions} products")
print(f"⚠️  Cannot extract family from: {failed_extractions} products (will need manual review)")

# Show family distribution
print(f"\n📋 Top 20 Extracted Families:")
sorted_families = sorted(family_assignments.items(), key=lambda x: len(x[1]), reverse=True)
for family, products in sorted_families[:20]:
    print(f"  {family}: {len(products)} products")

# Show examples
print(f"\n📝 Sample Assignments (first 15):")
count = 0
for family, products in sorted_families[:5]:
    for prod in products[:3]:
        if count >= 15:
            break
        print(f"  • {prod['name'][:65]}")
        print(f"    → Family: {family} | Collection: {prod['collection']}")
        count += 1
    if count >= 15:
        break

# Execute cleanup if not dry run
if not DRY_RUN:
    print(f"\n🔧 Executing family assignments...")
    updated_count = 0
    
    for family, products in family_assignments.items():
        for prod in products:
            db.products.update_one(
                {'product_id': prod['product_id']},
                {
                    '$set': {
                        'family': family,
                        'updated_at': datetime.now(timezone.utc)
                    }
                }
            )
            updated_count += 1
    
    print(f"✅ Updated {updated_count} products with family assignments")

# Summary
print("\n" + "=" * 100)
print("PHASE 2 SUMMARY")
print("=" * 100)

print(f"\n🎯 Family Assignment Results:")
print(f"   - Successful automatic assignments: {successful_extractions} {'(would be assigned)' if DRY_RUN else '(assigned)'}")
print(f"   - Unique families detected: {len(family_assignments)}")
print(f"   - Products still needing manual review: {failed_extractions}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE - No changes committed")
    print("   Set DRY_RUN = False to execute")
else:
    print("\n✅ PHASE 2 EXECUTED - Family assignments committed")

print("=" * 100)
