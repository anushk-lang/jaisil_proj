"""
Enable configurator for LUMI-FLEX collection
Sets merged_flat_products = True for all base products (products without variant_of)
"""

from pymongo import MongoClient
from datetime import datetime, timezone

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

print("="*80)
print("ENABLING CONFIGURATOR FOR LUMI-FLEX")
print("="*80)

# Find all lumi-flex products that are base products (no variant_of)
base_products = list(db.products.find({
    'collection_slug': 'lumi-flex',
    '$or': [
        {'variant_of': {'$exists': False}},
        {'variant_of': None}
    ]
}))

print(f"\nFound {len(base_products)} base products in lumi-flex")

# Group by base_code to see variants
from collections import defaultdict
by_base_code = defaultdict(list)

for p in base_products:
    base_code = p.get('base_code') or p.get('product_id')
    by_base_code[base_code].append(p)

multi_variant = {k: v for k, v in by_base_code.items() if len(v) > 1}
print(f"  • Base codes with variants: {len(multi_variant)}")
print(f"  • Single products: {len(base_products) - len(multi_variant)}")

# Show sample
print(f"\nSample base codes with variants (will get configurator):")
for base_code, products in list(multi_variant.items())[:5]:
    print(f"  • {base_code}: {len(products)} variants - {products[0].get('name', 'N/A')[:50]}")

print("\n" + "="*80)
response = input("Set merged_flat_products = True for all base products? (yes/no): ")

if response.lower() != 'yes':
    print("❌ Aborted")
    exit(0)

# Update all base products
result = db.products.update_many(
    {
        'collection_slug': 'lumi-flex',
        '$or': [
            {'variant_of': {'$exists': False}},
            {'variant_of': None}
        ]
    },
    {
        '$set': {
            'merged_flat_products': True,
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
    }
)

print(f"\n✅ Updated {result.modified_count} products")

# Verify
merged_count = db.products.count_documents({
    'collection_slug': 'lumi-flex',
    'merged_flat_products': True
})

print(f"✅ Total lumi-flex base products with merged flag: {merged_count}")

print("\n" + "="*80)
print("CONFIGURATOR ENABLED FOR LUMI-FLEX")
print("="*80)
print(f"\nProducts will now show with configurator:")
print(f"  • Base products: {merged_count}")
print(f"  • Variants: Hidden (shown in configurator)")
print("\nRefresh the frontend to see the configurator in action!")
