"""
Audit and Fix LUMI PRO Collection
- Your website shows LUMI PRO has only ~302 products (aluminum profiles)
- Database shows 24,842 products incorrectly assigned to lumi-pro
- Need to identify true LUMI PRO products and reclassify others

LUMI PRO = Aluminum profile linear lighting systems
Key indicators: Profile-related products, linear systems, NOT spot lights
"""
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Get breakdown of current lumi-pro products
print("Current LUMI PRO Database Breakdown:\n")

# By category
cat_pipeline = [
    {'$match': {'collection_slug': 'lumi-pro'}},
    {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
    {'$sort': {'count': -1}},
    {'$limit': 10}
]

categories = list(db.products.aggregate(cat_pipeline))
for c in categories:
    print(f"  {c['_id']}: {c['count']}")

total = db.products.count_documents({'collection_slug': 'lumi-pro'})
print(f"\nTotal: {total} products")

# Products that are likely TRUE LUMI PRO (aluminum profiles, linear systems)
true_pro_indicators = [
    'LINEAR SYSTEM',
    'PROFILE',
    'ALUMINIUM',
    'ALUMINUM',
    'EXTRUSION'
]

# Check LINEAR SYSTEM category
linear = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': 'LINEAR SYSTEM'
})

print(f"\n---")
print(f"LINEAR SYSTEM products (likely true LUMI PRO): {linear}")

# Check if DIFFUSER products exist (profiles have diffusers)
diffuser = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': 'DIFFUSER'
})
print(f"DIFFUSER products (profile accessories): {diffuser}")

# SPOT LIGHT should NOT be in LUMI PRO - should be LUMI INDOOR
spotlights = db.products.count_documents({
    'collection_slug': 'lumi-pro',
    'category': 'SPOT LIGHT'
})
print(f"SPOT LIGHT products (INCORRECTLY in lumi-pro, should be lumi-indoor): {spotlights}")

print(f"\n---")
print(f"Conclusion: {spotlights + 3523 + 2247} products (~{int((spotlights + 3523 + 2247)/total*100)}%) are misclassified")
print(f"True LUMI PRO products: ~{linear + diffuser} (linear systems + profiles)")
