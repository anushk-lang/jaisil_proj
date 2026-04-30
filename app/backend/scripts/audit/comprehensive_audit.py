"""
Comprehensive Audit: Website vs Database
Cross-check all products from lumibright.co.uk against database
"""
import asyncio
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

print("="*70)
print("COMPREHENSIVE AUDIT: Website vs Database")
print("="*70)

# Product counts from website (based on navigation menu)
WEBSITE_COUNTS = {
    'lumi-indoor': 1097,
    'lumi-outdoor': 907,
    'lumi-pro': 302,
    'lumi-retro': 86,
    'lumi-flex': 215,
    'lumi-tronix': 200,
    'lumi-deco': 2053,
    'lumi-arc': 78,
    'lumi-sys': 151,
    'lumi-ville': 250,
    'lumi-brick': 95,
    'lumi-solar': 9
}

print("\nCollection Comparison:\n")
print(f"{'Collection':<20} {'Website':<12} {'Database':<12} {'Diff':<12} {'Status'}")
print("-" * 70)

total_website = 0
total_database = 0

for slug, website_count in sorted(WEBSITE_COUNTS.items()):
    db_count = db.products.count_documents({'collection_slug': slug})
    diff = db_count - website_count
    diff_pct = (diff / website_count * 100) if website_count > 0 else 0
    
    if abs(diff_pct) < 5:
        status = "✓ Match"
    elif diff > 0:
        status = f"⚠ +{diff} extra"
    else:
        status = f"✗ {diff} missing"
    
    print(f"{slug:<20} {website_count:<12,} {db_count:<12,} {diff:<12,} {status}")
    
    total_website += website_count
    total_database += db_count

print("-" * 70)
print(f"{'TOTAL':<20} {total_website:<12,} {total_database:<12,} {total_database - total_website:<12,}")

print("\n" + "="*70)
print("DETAILED ANALYSIS BY COLLECTION")
print("="*70)

# Detailed breakdown for collections with large discrepancies
problem_collections = []

for slug, website_count in WEBSITE_COUNTS.items():
    db_count = db.products.count_documents({'collection_slug': slug})
    diff_pct = abs((db_count - website_count) / website_count * 100) if website_count > 0 else 0
    
    if diff_pct > 10:  # More than 10% difference
        problem_collections.append({
            'slug': slug,
            'website': website_count,
            'database': db_count,
            'diff': db_count - website_count
        })

if problem_collections:
    print(f"\n⚠ Found {len(problem_collections)} collections with significant discrepancies:\n")
    
    for pc in problem_collections:
        print(f"\n{pc['slug'].upper()}:")
        print(f"  Website: {pc['website']:,} products")
        print(f"  Database: {pc['database']:,} products")
        print(f"  Difference: {pc['diff']:+,} ({abs(pc['diff']/pc['website']*100):.1f}%)")
        
        # Get category breakdown
        pipeline = [
            {'$match': {'collection_slug': pc['slug']}},
            {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 5}
        ]
        
        cats = list(db.products.aggregate(pipeline))
        if cats:
            print(f"  Top categories:")
            for c in cats:
                print(f"    - {c['_id']}: {c['count']:,}")

print("\n" + "="*70)
print("RECOMMENDATIONS")
print("="*70)

print("\n1. LUMI PRO: Already deactivated (24K+ misclassified products)")
print("   Action: Requires complete data migration")

print("\n2. Other Collections: Need to verify categorization logic")
print("   - Check if products are in correct collections")
print("   - Verify subcategories match website structure")

print("\n✓ Audit complete!")
