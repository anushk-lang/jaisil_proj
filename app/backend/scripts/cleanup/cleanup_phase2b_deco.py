#!/usr/bin/env python3
"""
Phase 2B: Fix remaining lumi-deco products without families
Use more aggressive parsing for decorative lighting
"""

import os
import re
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

DRY_RUN = True

print("=" * 100)
print(f"PHASE 2B: LUMI-DECO FAMILY ASSIGNMENT - {'DRY RUN' if DRY_RUN else 'EXECUTION'}")
print("=" * 100)

def extract_deco_family(product_name):
    """
    More aggressive family extraction for lumi-deco products.
    
    Patterns:
    - "SERENA SERIES..." → SERENA
    - "LUNE 20W..." → LUNE
    - "PENDANT LB1234..." → Extract from base code pattern
    - "CHANDELIER LB5678..." → Extract from pattern
    """
    if not product_name:
        return None
    
    name = product_name.strip()
    
    # Remove common prefixes
    name = re.sub(r'^LUMIBRIGHT\s+', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^LUMIDECO\s+', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^LUMI\s+DECO\s+', '', name, flags=re.IGNORECASE)
    
    # Remove "SERIES" suffix if present
    name = re.sub(r'\s+SERIES\s*', ' ', name, flags=re.IGNORECASE)
    
    words = name.split()
    if not words:
        return None
    
    first_word = words[0].strip()
    
    # Skip obvious descriptive words
    skip_words = {
        'LED', 'THE', 'A', 'AN', 'WITH', 'FOR', 'AND', 'OR', 'IN', 'ON', 'AT',
        'BLACK', 'WHITE', 'SILVER', 'GOLD', 'GREY', 'GRAY', 'BRASS', 'COPPER',
        'ROUND', 'SQUARE', 'RECTANGULAR', 'LINEAR', 'CURVED', 'CIRCULAR',
        'WALL', 'CEILING', 'FLOOR', 'PENDANT', 'CHANDELIER', 'HANGING',
        'LIGHT', 'LIGHTING', 'LUMINAIRE', 'FIXTURE', 'LAMP', 'LANTERN',
        'MODERN', 'VINTAGE', 'CLASSIC', 'CONTEMPORARY', 'INDUSTRIAL'
    }
    
    if first_word.upper() not in skip_words and len(first_word) >= 3:
        # Check if it's mostly alphabetic (family names are usually words, not codes)
        alpha_ratio = sum(c.isalpha() for c in first_word) / len(first_word)
        if alpha_ratio >= 0.7:
            return first_word.upper()
    
    # If first word was skipped, try second word
    if len(words) > 1:
        second_word = words[1].strip()
        if second_word.upper() not in skip_words and len(second_word) >= 3:
            alpha_ratio = sum(c.isalpha() for c in second_word) / len(second_word)
            if alpha_ratio >= 0.7:
                return second_word.upper()
    
    return None

# Get lumi-deco products without families
deco_without_family = list(db.products.find({
    "collection_slug": "lumi-deco",
    "is_accessory": {"$ne": True},
    "$or": [{"family": None}, {"family": ""}]
}, {
    'product_id': 1,
    'name': 1,
    'base_code': 1
}))

print(f"\n📊 Found {len(deco_without_family)} lumi-deco products without families")

# Try to extract families
family_assignments = defaultdict(list)
successful = 0
failed = 0

for product in deco_without_family:
    product_name = product.get('name', '')
    extracted_family = extract_deco_family(product_name)
    
    if extracted_family:
        family_assignments[extracted_family].append({
            'product_id': product['product_id'],
            'name': product_name,
            'base_code': product.get('base_code')
        })
        successful += 1
    else:
        failed += 1

print(f"\n✅ Can assign families to: {successful} products")
print(f"⚠️  Cannot extract: {failed} products")

# Show top families
print(f"\n📋 Top 15 Extracted Families:")
sorted_families = sorted(family_assignments.items(), key=lambda x: len(x[1]), reverse=True)
for family, products in sorted_families[:15]:
    print(f"  {family}: {len(products)} products")

# Show examples
print(f"\n📝 Sample Assignments (first 10):")
count = 0
for family, products in sorted_families[:5]:
    for prod in products[:2]:
        if count >= 10:
            break
        print(f"  • {prod['name'][:70]}")
        print(f"    → Family: {family}")
        count += 1

# Execute if not dry run
if not DRY_RUN:
    print(f"\n🔧 Executing family assignments...")
    updated = 0
    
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
            updated += 1
    
    print(f"✅ Updated {updated} lumi-deco products")

# Summary
print("\n" + "=" * 100)
print("PHASE 2B SUMMARY")
print("=" * 100)

print(f"\n🎯 LUMI-DECO Family Assignment:")
print(f"   - Successful: {successful} {'(would be assigned)' if DRY_RUN else '(assigned)'}")
print(f"   - Failed: {failed} (would need manual review or source data)")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE - No changes committed")
else:
    print("\n✅ PHASE 2B EXECUTED")

print("=" * 100)
