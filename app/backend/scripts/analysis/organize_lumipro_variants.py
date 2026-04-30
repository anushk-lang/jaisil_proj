"""
Organize Lumi-Pro Variants Properly
For each base_code with multiple products:
- First product → parent (merged=True, variant_of=None)
- Others → variants (merged=False, variant_of=base_code)
"""

from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

print("="*80)
print("ORGANIZING LUMI-PRO VARIANTS")
print("="*80)

# Get ALL lumi-pro products
products = list(db.products.find(
    {'collection_slug': 'lumi-pro'},
    {'product_id': 1, 'base_code': 1, 'name': 1, 'sku': 1, 'created_at': 1}
).sort('created_at', 1))  # Sort by creation date to pick oldest as parent

print(f"Total products: {len(products)}")

# Group by base_code
by_base_code = defaultdict(list)
for p in products:
    base = p.get('base_code')
    if base:
        by_base_code[base].append(p)

# Find groups with multiple products
multi_product_bases = {k: v for k, v in by_base_code.items() if len(v) > 1}
single_product_bases = {k: v for k, v in by_base_code.items() if len(v) == 1}

print(f"\nBase codes analysis:")
print(f"  Single product (standalone): {len(single_product_bases)}")
print(f"  Multiple products (need merging): {len(multi_product_bases)}")

# Calculate updates
parent_updates = []  # Products to set as parents
variant_updates = []  # Products to set as variants

# Process single-product base codes
for base, products_list in single_product_bases.items():
    parent_updates.append(products_list[0]['product_id'])

# Process multi-product base codes
for base, products_list in multi_product_bases.items():
    # First product = parent
    parent_updates.append(products_list[0]['product_id'])
    
    # Others = variants
    for variant_product in products_list[1:]:
        variant_updates.append({
            'product_id': variant_product['product_id'],
            'variant_of': base
        })

print(f"\nProposed changes:")
print(f"  Parents (show in catalog): {len(parent_updates)}")
print(f"  Variants (show in configurator): {len(variant_updates)}")

# Show samples
print(f"\n{'='*80}")
print("SAMPLE: Base codes that will be merged:")
print("="*80)

for base, prods in list(multi_product_bases.items())[:10]:
    print(f"\n{base} ({len(prods)} variants):")
    print(f"  PARENT: {prods[0].get('name', 'N/A')[:60]}")
    for v in prods[1:3]:
        print(f"  variant: {v.get('name', 'N/A')[:60]}")
    if len(prods) > 3:
        print(f"  ... and {len(prods) - 3} more variants")

print(f"\n{'='*80}")
response = input(f"\nProceed with variant organization? (yes/no): ").strip().lower()

if response != 'yes':
    print("❌ Aborted")
    exit(0)

# Execute updates
print("\n[1/2] Setting parents (merged=True)...")
result1 = db.products.update_many(
    {'product_id': {'$in': parent_updates}},
    {
        '$set': {
            'merged_flat_products': True,
            'variant_of': None,
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
    }
)
print(f"  ✓ Updated {result1.modified_count} parent products")

print("\n[2/2] Setting variants (merged=False, variant_of=base_code)...")
variant_count = 0
for update in variant_updates:
    db.products.update_one(
        {'product_id': update['product_id']},
        {
            '$set': {
                'merged_flat_products': False,
                'variant_of': update['variant_of'],
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
        }
    )
    variant_count += 1
    
    if variant_count % 1000 == 0:
        print(f"  Progress: {variant_count}/{len(variant_updates)}")

print(f"  ✓ Updated {variant_count} variant products")

# Verification
print(f"\n{'='*80}")
print("POST-ORGANIZATION VERIFICATION:")
print("="*80)

final_merged = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'merged_flat_products': True
})

final_variants = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'variant_of': {'$ne': None, '$exists': True}
})

final_unique_base_codes = len(db.products.distinct('base_code', {
    'collection_slug': 'lumi-pro',
    'merged_flat_products': True
}))

print(f"Products shown in catalog: {final_merged:,}")
print(f"Variants (in configurator): {final_variants:,}")
print(f"Unique base products: {final_unique_base_codes:,}")

print(f"\n✅ Variant organization complete!")
print(f"   Each base_code now shows as ONE product with variant selector")
