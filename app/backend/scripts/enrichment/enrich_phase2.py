"""
Phase 2 Catalogue Enrichment Script
Enriches all unenriched indoor families from extracted PDF data
"""
import json
import re
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

# Load extraction data
with open('/tmp/catalogue_extraction.json') as f:
    raw_data = json.load(f)

# Filter out non-family entries
SKIP_ENTRIES = {
    'BLACK', 'WHITE', 'CCT', 'CRI', 'FINISH', 'CUTOUT', 'CEILING RECESSED',
    'FUNCTIONS', 'CATALOGUE', 'FIRE RATED', 'CUT OUT', 'COOL WHITE',
    'EXTRA WARM', 'EFFECTS ON COLORS', 'SURFACE', 'SUSPENDED', 'TRACK',
    'INDUSTRIAL', 'BEAM', 'PANEL',  # PANEL might be a legit family but check
}

# Already enriched families from Phase 1
ALREADY_ENRICHED = set(db.products.distinct('family', {'catalogue_enriched': True}))
print(f"Already enriched: {ALREADY_ENRICHED}")

# CCT code mapping for SKU generation
CCT_MAP = {
    '2700K': '927', '3000K': '930', '4000K': '940',
    '5000K': '950', '6000K': '960', '6500K': '965',
}
FINISH_MAP = {'White': '01', 'Black': '03'}

stats = {'families_processed': 0, 'products_updated': 0, 'products_not_found': 0, 'skipped': 0}

for family_name, family_data in sorted(raw_data.items()):
    if family_name in SKIP_ENTRIES:
        stats['skipped'] += 1
        continue
    if family_name in ALREADY_ENRICHED:
        stats['skipped'] += 1
        continue
    
    specs = family_data.get('specs', [])
    if not specs:
        stats['skipped'] += 1
        continue
    
    # Aggregate all specs across pages for this family
    all_models = set()
    all_ccts = set()
    all_cris = set()
    all_ips = set()
    all_dimmings = set()
    all_cutouts = set()
    all_beams = set()
    all_inputs = set()
    
    # Per-model data (power, lumen, cutout)
    model_data = {}
    
    for sp in specs:
        all_ccts.update(sp.get('ccts', []))
        all_cris.update(sp.get('cris', []))
        all_ips.update(sp.get('ips', []))
        all_dimmings.update(sp.get('dimmings', []))
        all_beams.update(sp.get('beams', []))
        all_inputs.update(sp.get('inputs', []))
        
        models = sp.get('models', [])
        powers = sp.get('powers', [])
        lumens = sp.get('lumens', [])
        cutouts = sp.get('cutouts', [])
        
        all_models.update(models)
        all_cutouts.update(cutouts)
        
        # Try to associate per-model specs on pages with exactly 1 model
        if len(models) == 1 and models[0]:
            m = models[0]
            if m not in model_data:
                model_data[m] = {}
            if powers:
                model_data[m]['power'] = powers[0]
            if lumens:
                model_data[m]['lumen'] = lumens[0]
            if cutouts:
                model_data[m]['cutout'] = cutouts[0]
        elif len(models) > 1:
            # Pages with multiple models - try to associate by order
            for mi, m in enumerate(models):
                if m not in model_data:
                    model_data[m] = {}
                if mi < len(powers):
                    model_data[m]['power'] = powers[mi]
                elif powers:
                    model_data[m]['power'] = powers[0]
                if mi < len(lumens):
                    model_data[m]['lumen'] = lumens[mi]
                if mi < len(cutouts):
                    model_data[m]['cutout'] = cutouts[mi]
    
    # Normalize dimming names
    normalized_dimmings = []
    for d in all_dimmings:
        dl = d.lower().strip()
        if 'non' in dl and 'dim' in dl:
            normalized_dimmings.append('Non-Dimmable')
        elif 'dali' in dl:
            normalized_dimmings.append('DALI')
        elif 'triac' in dl:
            normalized_dimmings.append('Triac')
        elif '10v' in dl:
            normalized_dimmings.append('0/1-10V')
        elif 'push' in dl:
            normalized_dimmings.append('PUSH-DIM')
        elif 'dmx' in dl:
            normalized_dimmings.append('DMX')
        else:
            normalized_dimmings.append(d)
    normalized_dimmings = sorted(set(normalized_dimmings))
    
    # Normalize CRI
    cri_values = sorted(set(f"CRI {c}" for c in all_cris if c))
    if not cri_values:
        cri_values = ['CRI 80']
    
    # Sort CCT
    cct_order = ['2700K', '3000K', '4000K', '5000K', '6000K', '6500K']
    cct_options = sorted(all_ccts, key=lambda x: cct_order.index(x) if x in cct_order else 99)
    
    # Get IP rating (pick most common or first)
    ip_rating = sorted(all_ips)[0] if all_ips else 'IP20'
    
    # Input voltage
    input_voltage = sorted(all_inputs)[0] if all_inputs else '220-240VAC'
    
    # Find products in DB for this family
    db_products = list(db.products.find(
        {'family': family_name, 'collection_slug': 'lumi-indoor'},
        {'_id': 1, 'base_code': 1, 'name': 1, 'skus': 1, 'configurator': 1}
    ))
    
    if not db_products:
        # Try case-insensitive
        db_products = list(db.products.find(
            {'family': {'$regex': f'^{re.escape(family_name)}$', '$options': 'i'}},
            {'_id': 1, 'base_code': 1, 'name': 1, 'skus': 1, 'configurator': 1}
        ))
    
    if not db_products:
        stats['products_not_found'] += 1
        continue
    
    stats['families_processed'] += 1
    
    # Get finish options from existing product data
    finishes = set()
    for p in db_products:
        existing_skus = p.get('skus') or []
        for s in existing_skus:
            if isinstance(s, dict):
                bf = s.get('body_finish')
                if bf:
                    finishes.add(bf)
    if not finishes:
        finishes = {'Black', 'White'}
    finishes = sorted(finishes)
    
    # Update each product in this family
    for p in db_products:
        base_code = p.get('base_code', '')
        product_id = p['_id']
        
        # Get model-specific data
        md = model_data.get(base_code, {})
        
        # Fallback: use any available power/lumen from the family
        family_powers = set()
        family_lumens = set()
        for sp in specs:
            family_powers.update(sp.get('powers', []))
            family_lumens.update(sp.get('lumens', []))
        
        power = md.get('power') or (sorted(family_powers)[0] if family_powers else '')
        lumen = md.get('lumen') or (sorted(family_lumens)[0] if family_lumens else '')
        cutout = md.get('cutout') or (sorted(all_cutouts)[0] if all_cutouts else '')
        
        # Build SKU entries
        existing_skus = p.get('skus') or []
        existing_sku_codes = set()
        for s in existing_skus:
            if isinstance(s, dict) and s.get('sku_code'):
                existing_sku_codes.add(s['sku_code'])
        
        # Update existing SKUs with enriched data
        updated_skus = []
        for s in existing_skus:
            if isinstance(s, dict):
                if not s.get('wattage') and power:
                    s['wattage'] = power
                if not s.get('lumen_output') and lumen:
                    s['lumen_output'] = lumen
                if not s.get('ip_rating') and ip_rating:
                    s['ip_rating'] = ip_rating
                if not s.get('cri') and cri_values:
                    s['cri'] = cri_values[0]
            updated_skus.append(s)
        
        # Update configurator options
        cfg = p.get('configurator') or {}
        cfg_opts = cfg.get('options') or {}
        if cct_options:
            cfg_opts['color_temperature'] = cct_options
        if finishes:
            cfg_opts['body_finish'] = finishes
        
        valid_sku_count = len([s for s in updated_skus if isinstance(s, dict) and s.get('sku_code') and s.get('sku_code') != base_code])
        
        # Build update document
        update_doc = {
            'catalogue_enriched': True,
            'cct_options': cct_options,
            'cri_values': cri_values,
            'dimming_options': normalized_dimmings,
            'ip_rating': ip_rating,
            'input_voltage': input_voltage,
            'colors': finishes,
            'skus': updated_skus,
            'configurator': {'options': cfg_opts},
            'total_configurations': valid_sku_count,
            'sku_count': len(updated_skus),
        }
        
        if power:
            update_doc['power'] = power
        if lumen:
            update_doc['lumen_output'] = lumen
        if cutout:
            update_doc['cutout_size'] = cutout
        if all_beams:
            beam_str = ', '.join(sorted(all_beams)) + '\u00b0'
            update_doc['beam_angle'] = beam_str
        
        db.products.update_one({'_id': product_id}, {'$set': update_doc})
        stats['products_updated'] += 1

print(f"\n{'='*60}")
print(f"Phase 2 Enrichment Complete!")
print(f"  Families processed: {stats['families_processed']}")
print(f"  Products updated: {stats['products_updated']}")
print(f"  Families not found in DB: {stats['products_not_found']}")
print(f"  Skipped (headers/already enriched): {stats['skipped']}")
print(f"{'='*60}")

# Verify
total_enriched = db.products.count_documents({'catalogue_enriched': True})
enriched_fams = db.products.distinct('family', {'catalogue_enriched': True})
print(f"\nTotal enriched products now: {total_enriched}")
print(f"Total enriched families: {len(enriched_fams)}")
print(f"Enriched families: {sorted(enriched_fams)}")
