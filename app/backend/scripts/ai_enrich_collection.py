"""
AI-Powered Product Data Enrichment Script
Enriches products with missing CCT, colors, beam angles, power, and descriptions using OpenAI API.

Usage:
  python ai_enrich_collection.py --collection lumi-pro --batch-size 100
  python ai_enrich_collection.py --collection lumi-pro --limit 50 --dry-run
  python ai_enrich_collection.py --all-collections --parents-only
"""

import os
import sys
import json
import argparse
from pymongo import MongoClient
from datetime import datetime, timezone
from openai import OpenAI
import time
import re
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

# OpenAI client
openai_api_key = os.environ.get('OPENAI_API_KEY')
if not openai_api_key:
    print("❌ Error: OPENAI_API_KEY not found in environment")
    sys.exit(1)

openai_client = OpenAI(api_key=openai_api_key)

# Enrichment version for tracking
ENRICHMENT_VERSION = "v1.0"

def parse_product_name_fallback(name):
    """
    Fallback parser for structured SKU names like LP13246.C.857.WBK.72
    Returns dict with extracted values or None
    """
    result = {
        'cct': None,
        'color': None,
        'beam': None
    }
    
    # CCT pattern: 3-4 digit number that looks like temperature (2700-6500)
    cct_match = re.search(r'\b([2-6][0-9]{3})\b', name)
    if cct_match:
        cct_val = cct_match.group(1)
        # Validate it's in reasonable CCT range
        if 2700 <= int(cct_val) <= 6500:
            result['cct'] = cct_val
    
    # Beam angle: number followed by ° or before .DR/.D
    beam_match = re.search(r'\.(\d{2,3})(?:\.|°|$)', name)
    if beam_match:
        result['beam'] = f"{beam_match.group(1)}°"
    
    # Color codes: WBK, WWH, MBK, PWH, etc.
    color_codes = {
        'WBK': 'Warm Black',
        'WWH': 'Warm White',
        'MBK': 'Matt Black',
        'MWH': 'Matt White',
        'PWH': 'Pure White',
        'SIL': 'Silver',
        'GLD': 'Gold',
        'BRS': 'Brass',
        'CPR': 'Copper',
        'CHR': 'Chrome'
    }
    
    for code, color_name in color_codes.items():
        if code in name.upper():
            result['color'] = color_name
            break
    
    return result


def enrich_product_with_ai(product, dry_run=False):
    """
    Use OpenAI to enrich a single product's missing fields
    Returns enriched data dict or None on failure
    """
    name = product.get('name', '')
    base_code = product.get('base_code', '')
    category = product.get('category', '')
    description = product.get('description', '')
    
    # Build prompt for OpenAI
    prompt = f"""You are a lighting product data specialist. Analyze this product and extract/infer the following specifications.

Product Details:
- Name/SKU: {name}
- Base Code: {base_code}
- Category: {category}
- Description: {description[:200] if description else 'N/A'}

Extract or intelligently infer these specifications:

1. CCT Options (Color Temperature in Kelvin): Common values are 2700, 3000, 4000, 5000, 6000, 6500. Look for encoded values like "830" (means 3000K), "840" (4000K), "857" (5700K), "927" (2700K), "930" (3000K), "940" (4000K). Return as array of strings.

2. Color Finishes: Look for color codes or names like WBK (Warm Black), WWH (Warm White), MBK (Matt Black), MWH (Matt White), PWH (Pure White), or full names like "BLACK", "WHITE". Return as array of strings with proper case.

3. Beam Angle: Look for numbers followed by ° or just numbers that represent beam angles (typically 10-120). Common values: 24°, 30°, 38°, 60°, 72°, 110°, or "DIFFUSED". Return as string with ° symbol.

4. Power/Wattage: Look for power specifications like "10W", "20W", etc. Return as string with W unit.

5. Short Description: Create a concise 1-2 sentence technical description of this lighting product suitable for a B2B catalog.

Return ONLY valid JSON in this exact format (no markdown, no explanation):
{{
  "cct_options": ["3000", "4000"],
  "colors": ["Warm Black", "White"],
  "beam_angle": "24°",
  "power": "10W",
  "short_description": "Premium LED spot light with adjustable beam angle..."
}}

For any field you cannot determine with confidence, use null.
"""
    
    try:
        # Call OpenAI API with structured output and retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = openai_client.chat.completions.create(
                    model="gpt-5.2",  # Latest GPT-5.2 model for best extraction quality
                    messages=[
                        {"role": "system", "content": "You are a lighting specification data extraction expert. Return ONLY valid JSON, no markdown formatting."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,  # Lower temperature for more deterministic extraction
                    max_completion_tokens=500,  # GPT-5.2 uses max_completion_tokens
                    timeout=30  # 30 second timeout per request
                )
                break  # Success, exit retry loop
            except Exception as retry_error:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2  # Exponential backoff: 2s, 4s, 6s
                    time.sleep(wait_time)
                    continue
                else:
                    raise  # Final attempt failed, re-raise
        
        # Parse response
        content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        content = re.sub(r'^```json\s*', '', content)
        content = re.sub(r'^```\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
        
        enriched_data = json.loads(content)
        
        # Validate structure
        required_keys = ['cct_options', 'colors', 'beam_angle', 'power', 'short_description']
        for key in required_keys:
            if key not in enriched_data:
                enriched_data[key] = None
        
        # Normalize data types
        if enriched_data['cct_options'] and not isinstance(enriched_data['cct_options'], list):
            enriched_data['cct_options'] = [str(enriched_data['cct_options'])]
        if enriched_data['colors'] and not isinstance(enriched_data['colors'], list):
            enriched_data['colors'] = [str(enriched_data['colors'])]
        
        # Clean up None values in arrays
        if enriched_data['cct_options']:
            enriched_data['cct_options'] = [c for c in enriched_data['cct_options'] if c]
        if enriched_data['colors']:
            enriched_data['colors'] = [c for c in enriched_data['colors'] if c]
        
        return enriched_data
        
    except json.JSONDecodeError as e:
        print(f"  ⚠ JSON parse error for {name[:50]}: {e}")
        print(f"    Raw response: {content[:200]}")
        return None
    except Exception as e:
        print(f"  ⚠ API error for {name[:50]}: {e}")
        return None


def enrich_collection(collection_slug, parents_only=True, limit=None, skip=0, dry_run=False, batch_size=50, overwrite=False):
    """
    Enrich products in a collection with AI-generated data
    """
    print(f"{'='*80}")
    print(f"AI PRODUCT DATA ENRICHMENT")
    print(f"{'='*80}")
    print(f"Collection: {collection_slug}")
    print(f"Parents only: {parents_only}")
    print(f"Batch size: {batch_size}")
    print(f"Dry run: {dry_run}")
    print(f"Overwrite existing: {overwrite}")
    print(f"")
    
    # Build query
    query = {'collection_slug': collection_slug}
    if parents_only:
        # For parents, include:
        # 1. Products explicitly marked as parents (merged=True)
        # 2. Products in unorganized collections (merged=None or missing)
        # Exclude: Products explicitly marked as variants (merged=False)
        query['merged_flat_products'] = {'$ne': False}
    
    # Get products to enrich
    cursor = db.products.find(query, {
        '_id': 1,
        'product_id': 1,
        'name': 1,
        'base_code': 1,
        'category': 1,
        'description': 1,
        'power': 1,
        'cct_options': 1,
        'colors': 1,
        'beam_angle': 1
    }).skip(skip)
    
    if limit:
        cursor = cursor.limit(limit)
    
    products = list(cursor)
    
    print(f"Found {len(products)} products to process")
    print(f"")
    
    # Statistics
    stats = {
        'processed': 0,
        'enriched': 0,
        'skipped': 0,
        'failed': 0,
        'fields_filled': {
            'cct_options': 0,
            'colors': 0,
            'beam_angle': 0,
            'power': 0,
            'short_description': 0
        }
    }
    
    # Process in batches
    for i in range(0, len(products), batch_size):
        batch = products[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(products) + batch_size - 1) // batch_size
        
        print(f"[Batch {batch_num}/{total_batches}] Processing products {i+1}-{min(i+batch_size, len(products))}...")
        
        for j, product in enumerate(batch):
            product_id = product['_id']  # Use _id for MongoDB updates
            name = product.get('name', 'N/A')
            
            stats['processed'] += 1
            
            # Check if product needs enrichment
            needs_enrichment = False
            missing_fields = []
            
            if not product.get('cct_options') or overwrite:
                needs_enrichment = True
                missing_fields.append('cct_options')
            if not product.get('colors') or overwrite:
                needs_enrichment = True
                missing_fields.append('colors')
            if not product.get('beam_angle') or overwrite:
                needs_enrichment = True
                missing_fields.append('beam_angle')
            if not product.get('power') or overwrite:
                needs_enrichment = True
                missing_fields.append('power')
            
            if not needs_enrichment:
                stats['skipped'] += 1
                if j == 0:  # Only print for first in batch
                    print(f"  ✓ Skipping {name[:50]} (already enriched)")
                continue
            
            # Enrich with AI
            if dry_run:
                print(f"  [DRY RUN] Would enrich: {name[:50]} (missing: {', '.join(missing_fields)})")
                stats['enriched'] += 1
                continue
            
            enriched = enrich_product_with_ai(product, dry_run)
            
            if not enriched:
                stats['failed'] += 1
                print(f"  ❌ Failed: {name[:50]}")
                continue
            
            # Build update document
            update_doc = {
                'ai_enriched_at': datetime.now(timezone.utc).isoformat(),
                'ai_enrichment_version': ENRICHMENT_VERSION,
                'ai_enrichment_source': 'openai'
            }
            
            # Only update fields that were missing or if overwrite is enabled
            if (not product.get('cct_options') or overwrite) and enriched.get('cct_options'):
                update_doc['cct_options'] = enriched['cct_options']
                stats['fields_filled']['cct_options'] += 1
            
            if (not product.get('colors') or overwrite) and enriched.get('colors'):
                update_doc['colors'] = enriched['colors']
                stats['fields_filled']['colors'] += 1
            
            if (not product.get('beam_angle') or overwrite) and enriched.get('beam_angle'):
                update_doc['beam_angle'] = enriched['beam_angle']
                stats['fields_filled']['beam_angle'] += 1
            
            if (not product.get('power') or overwrite) and enriched.get('power'):
                update_doc['power'] = enriched['power']
                stats['fields_filled']['power'] += 1
            
            if enriched.get('short_description'):
                update_doc['ai_short_description'] = enriched['short_description']
                stats['fields_filled']['short_description'] += 1
            
            # Update database using _id
            db.products.update_one(
                {'_id': product_id},
                {'$set': update_doc}
            )
            
            stats['enriched'] += 1
            
            # Progress indicator (every 10 products)
            if stats['processed'] % 10 == 0:
                print(f"  Progress: {stats['processed']}/{len(products)} | Enriched: {stats['enriched']} | Failed: {stats['failed']}")
        
        # Rate limiting between batches (OpenAI has rate limits)
        if not dry_run and i + batch_size < len(products):
            # Shorter delay for larger batches to optimize throughput
            delay = 1 if batch_size >= 150 else 2
            print(f"  Pausing {delay}s between batches...")
            time.sleep(delay)
    
    # Final statistics
    print(f"\n{'='*80}")
    print(f"ENRICHMENT COMPLETE")
    print(f"{'='*80}")
    print(f"Total processed: {stats['processed']}")
    print(f"Successfully enriched: {stats['enriched']}")
    print(f"Skipped (already complete): {stats['skipped']}")
    print(f"Failed: {stats['failed']}")
    print(f"")
    print(f"Fields filled:")
    print(f"  CCT options: {stats['fields_filled']['cct_options']}")
    print(f"  Colors/finishes: {stats['fields_filled']['colors']}")
    print(f"  Beam angles: {stats['fields_filled']['beam_angle']}")
    print(f"  Power: {stats['fields_filled']['power']}")
    print(f"  Short descriptions: {stats['fields_filled']['short_description']}")
    print(f"")
    
    # Post-enrichment verification
    if not dry_run:
        print(f"POST-ENRICHMENT VERIFICATION:")
        print(f"{'='*80}")
        
        query_base = {'collection_slug': collection_slug}
        if parents_only:
            query_base['merged_flat_products'] = True
        
        total = db.products.count_documents(query_base)
        cct_filled = db.products.count_documents({**query_base, 'cct_options': {'$ne': None, '$exists': True, '$not': {'$size': 0}}})
        colors_filled = db.products.count_documents({**query_base, 'colors': {'$ne': None, '$exists': True, '$not': {'$size': 0}}})
        beam_filled = db.products.count_documents({**query_base, 'beam_angle': {'$ne': None, '$exists': True, '$ne': ''}})
        power_filled = db.products.count_documents({**query_base, 'power': {'$ne': None, '$exists': True, '$ne': ''}})
        
        print(f"Coverage for {collection_slug}:")
        print(f"  CCT options: {cct_filled}/{total} ({cct_filled/total*100:.1f}%)")
        print(f"  Colors: {colors_filled}/{total} ({colors_filled/total*100:.1f}%)")
        print(f"  Beam angle: {beam_filled}/{total} ({beam_filled/total*100:.1f}%)")
        print(f"  Power: {power_filled}/{total} ({power_filled/total*100:.1f}%)")


def main():
    parser = argparse.ArgumentParser(description='AI-powered product data enrichment')
    parser.add_argument('--collection', type=str, help='Collection slug to enrich (e.g., lumi-pro)')
    parser.add_argument('--all-collections', action='store_true', help='Enrich all collections')
    parser.add_argument('--parents-only', action='store_true', default=True, help='Only enrich parent products (default: True)')
    parser.add_argument('--limit', type=int, help='Limit number of products to process')
    parser.add_argument('--skip', type=int, default=0, help='Skip first N products')
    parser.add_argument('--batch-size', type=int, default=50, help='Batch size for processing')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without making changes')
    parser.add_argument('--overwrite', action='store_true', help='Overwrite existing field values')
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.collection and not args.all_collections:
        print("❌ Error: Must specify --collection or --all-collections")
        sys.exit(1)
    
    # Get collections to process
    if args.all_collections:
        collections_cursor = db.products.distinct('collection_slug')
        collections = [c for c in collections_cursor if c]  # Remove None
    else:
        collections = [args.collection]
    
    print(f"Collections to process: {', '.join(collections)}")
    print(f"")
    
    # Process each collection
    for col_slug in collections:
        enrich_collection(
            collection_slug=col_slug,
            parents_only=args.parents_only,
            limit=args.limit,
            skip=args.skip,
            dry_run=args.dry_run,
            batch_size=args.batch_size,
            overwrite=args.overwrite
        )
        print(f"\n")


if __name__ == '__main__':
    main()
