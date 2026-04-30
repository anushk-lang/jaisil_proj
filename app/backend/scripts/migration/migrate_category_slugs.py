"""
Migration script to fix category slug inconsistency
Applications collection uses plural slugs (track-lights) while products use singular (track-light)
This script standardizes to singular form across both collections
"""
import pymongo
from dotenv import load_dotenv
import os

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.environ['MONGO_URL']
client = pymongo.MongoClient(mongo_url)
db = client['lumibright_cms']

# Mapping of plural to singular
slug_mapping = {
    'track-lights': 'track-light',
    'panel-lights': 'panel-light',
    'spot-lights': 'spot-light',
    'wall-lights': 'wall-light',
    'pendant-lights': 'pendant-light',
    'downlights': 'downlight',
    'linear-systems': 'linear-system',
    'magnetic-systems': 'magnetic-system',
    'track-systems': 'track-system',
}

print("=" * 60)
print("Category Slug Standardization Migration")
print("=" * 60)

# Update applications collection - fix recommended_categories
applications = db.applications.find({})
app_count = 0

for app in applications:
    app_slug = app.get('slug')
    recommended = app.get('recommended_categories', [])
    
    if not recommended:
        continue
    
    updated_categories = []
    has_changes = False
    
    for cat in recommended:
        old_slug = cat.get('slug')
        if old_slug in slug_mapping:
            new_slug = slug_mapping[old_slug]
            cat['slug'] = new_slug
            has_changes = True
            print(f"  Application '{app_slug}': {old_slug} -> {new_slug}")
        updated_categories.append(cat)
    
    if has_changes:
        db.applications.update_one(
            {'slug': app_slug},
            {'$set': {'recommended_categories': updated_categories}}
        )
        app_count += 1

print(f"\n✓ Updated {app_count} applications")

# Verify the fix
print("\n" + "=" * 60)
print("Verification")
print("=" * 60)

# Check if any plural slugs remain
apps_with_plurals = db.applications.find({
    'recommended_categories.slug': {'$in': list(slug_mapping.keys())}
})

remaining_count = 0
for app in apps_with_plurals:
    remaining_count += 1
    print(f"  ⚠ Still has plural slugs: {app.get('slug')}")

if remaining_count == 0:
    print("✓ All category slugs standardized to singular form")
else:
    print(f"⚠ {remaining_count} applications still have plural slugs")

# Sample check
print("\n" + "=" * 60)
print("Sample After Migration")
print("=" * 60)

sample_apps = db.applications.find({}, {'slug': 1, 'recommended_categories.slug': 1}).limit(3)
for app in sample_apps:
    print(f"\nApplication: {app.get('slug')}")
    cats = app.get('recommended_categories', [])
    if cats:
        for cat in cats:
            print(f"  - {cat.get('slug')}")

print("\n✓ Migration complete!")
