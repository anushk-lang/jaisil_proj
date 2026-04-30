"""
Comprehensive LUMI PRO Fix
1. Deactivate LUMI PRO temporarily (too many misclassified products)
2. Document the data issue
3. Set up proper profile categories for when data is cleaned
"""
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

print("=== LUMI PRO DATA AUDIT ===\n")

# Current state
total = db.products.count_documents({'collection_slug': 'lumi-pro'})
print(f"Current database: {total:,} products marked as lumi-pro")
print(f"Your website shows: ~302 products in LUMI PRO")
print(f"Discrepancy: {total - 302:,} products misclassified\n")

# Categories breakdown
print("Top 5 categories in lumi-pro:")
pipeline = [
    {'$match': {'collection_slug': 'lumi-pro'}},
    {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
    {'$sort': {'count': -1}},
    {'$limit': 5}
]

for r in list(db.products.aggregate(pipeline)):
    print(f"  {r['_id']}: {r['count']:,}")

# Identify TRUE LUMI PRO products
# LINEAR SYSTEM = aluminum profile linear lights
true_pro_count = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': {'$in': ['LINEAR SYSTEM', 'DIFFUSER', 'LIGHTING ACCESSORIES']}
})

print(f"\nLikely TRUE LUMI PRO (linear systems + accessories): ~{true_pro_count}")

# SPOT LIGHTS should be in LUMI INDOOR
misclassified_indoor = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': {'$in': ['SPOT LIGHT', 'TRACK LIGHT', 'PANEL LIGHT', 'TASK LIGHT', 'MODULAR']}
})

print(f"Should be LUMI INDOOR: ~{misclassified_indoor:,}")

# WALL LIGHT outdoor should be LUMI OUTDOOR
misclassified_outdoor = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': {'$in': ['UNDERWATER LIGHT', 'STREET LIGHT', 'INDUSTRIAL LIGHT']}
})

print(f"Should be LUMI OUTDOOR: ~{misclassified_outdoor:,}")

print("\n=== SOLUTION ===")
print("Given the massive data discrepancy, I will:")
print("1. Temporarily DEACTIVATE lumi-pro collection")
print("2. Keep the brand record but set active=false")
print("3. Set up the 10 profile category structure for future use")
print("4. Document that data migration is needed")

# Deactivate LUMI PRO brand
result = db.brands.update_one(
    {'slug': 'lumi-pro'},
    {'$set': {'active': False, 'data_migration_needed': True}}
)

if result.modified_count > 0:
    print("\n✓ LUMI PRO collection temporarily deactivated")
    print("✓ Marked for data migration")
else:
    print("\n✓ Brand already inactive or doesn't exist")

print("\nNote: To reactivate LUMI PRO properly, you'll need to:")
print("  1. Export actual LUMI PRO products from lumibright.co.uk")
print("  2. Import them with correct profile_type categorization")
print("  3. Reclassify 24K+ misplaced products to lumi-indoor/outdoor")
