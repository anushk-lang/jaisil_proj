"""
Lumi-Ville Lamp Enrichment Script (Fixed)
- Correctly parses BLUBS pages where specs blocks and LVB codes are listed separately
- Cross-references products by lamp_type -> compatible LVB lamps
- Fills missing power/lumen/CCT/CRI from compatible lamp data
- Adds compatible_lamp configurator option
"""
import fitz
import re
import os
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
client = MongoClient(MONGO_URL)
db = client[DB_NAME]

doc = fitz.open("/tmp/lumiville-catalogue.pdf")

print("=" * 70)
print("LUMI-VILLE LAMP SPECS ENRICHMENT (v2)")
print("=" * 70)

# ============================================
# STEP 1: Parse ALL lamp data from BLUBS pages
# ============================================
print("\n--- STEP 1: Parsing lamp database ---")

lamp_database = {}

for pg in range(434, 439):
    text = doc[pg].get_text()
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    # Parse spec blocks: each starts with "NAME - XW" pattern
    spec_blocks = []
    current_block = {}
    
    for line in lines:
        # Detect lamp name: "FOCO MR16  - 4W" or "SMART FOCO MR16 - 6W"
        name_match = re.match(r'^(.+?)\s*[-–]\s*(\d+\.?\d*)\s*W\s*$', line, re.I)
        if name_match and not line.startswith('LV') and not line.startswith('IP'):
            # Save previous block
            if current_block and current_block.get('name'):
                spec_blocks.append(current_block)
            
            name = name_match.group(1).strip()
            current_block = {
                'name': name,
                'power': f"{name_match.group(2)}W",
                'power_numeric': float(name_match.group(2)),
            }
            # Detect socket type
            socket_match = re.search(r'(MR\d+|PAR\d+|G\d+\.?\d*|E\d+|GU\d+)', name, re.I)
            if socket_match:
                current_block['socket_type'] = socket_match.group(1).upper()
            continue
        
        if current_block:
            m = re.match(r'LIGHT SOURCE\s*[:\-]?\s*(.+)', line, re.I)
            if m:
                current_block['light_source'] = m.group(1).strip()
                continue
            m = re.match(r'INPUT\s*[:\-]?\s*(.+)', line, re.I)
            if m:
                current_block['input_voltage'] = m.group(1).strip()
                continue
            m = re.match(r'OUTPUT\s*[:\-]?\s*(\d+)\s*(?:lm|LM)', line, re.I)
            if m:
                current_block['lumen_output'] = f"{m.group(1)}lm"
                current_block['lumen_numeric'] = int(m.group(1))
                continue
            m = re.match(r'DIMENSION\s*[:\-]?\s*(.+)', line, re.I)
            if m:
                current_block['dimension'] = m.group(1).strip()
                continue
    
    # Save last block
    if current_block and current_block.get('name'):
        spec_blocks.append(current_block)
    
    # Extract LVB codes (appear after all spec blocks)
    lvb_codes = re.findall(r'(LVB\d{4})', text.upper())
    
    # Extract IP ratings (appear at end)
    ip_ratings = re.findall(r'(IP\d+)', text)
    # Filter unique IPs that come after LVB codes
    ip_start = text.upper().rfind(lvb_codes[-1]) if lvb_codes else 0
    ip_text = text[ip_start:]
    ip_ratings = re.findall(r'(IP\d+)', ip_text)
    
    # Match specs to codes (same order)
    for i, code in enumerate(lvb_codes):
        if i < len(spec_blocks):
            specs = spec_blocks[i]
            if i < len(ip_ratings):
                specs['ip_rating'] = ip_ratings[i]
            lamp_database[code] = specs
    
    print(f"  Page {pg}: {len(spec_blocks)} specs, {len(lvb_codes)} codes -> {min(len(spec_blocks), len(lvb_codes))} matched")

# Transformer data from page 447-448
transformer_database = {}
for pg in range(447, 450):
    text = doc[pg].get_text()
    codes = re.findall(r'(LTT\d{5}\w+)', text.upper())
    for code in codes:
        block_start = text.upper().find(code)
        if block_start < 0:
            continue
        block = text[block_start:block_start + 300]
        specs = {'name': code}
        m = re.search(r'Power\s*[:\-]?\s*(\d+)\s*[Ww]', block, re.I)
        if m:
            specs['power'] = f"{m.group(1)}W"
            specs['power_numeric'] = float(m.group(1))
        m = re.search(r'Input Voltage\s*[:\-]?\s*(.+?)(?:\n|$)', block, re.I)
        if m:
            specs['input_voltage'] = m.group(1).strip()
        m = re.search(r'Output Voltage\s*[:\-]?\s*(.+?)(?:\n|$)', block, re.I)
        if m:
            specs['output_voltage'] = m.group(1).strip()
        m = re.search(r'Finish\s*[:\-]?\s*(.+?)(?:\n|$)', block, re.I)
        if m:
            specs['finish'] = m.group(1).strip()
        m = re.search(r'Materials?\s*[:\-]?\s*(.+?)(?:\n|$)', block, re.I)
        if m:
            specs['material'] = m.group(1).strip()
        m = re.search(r'Dimensions?\s*[:\-]?\s*(.+?)(?:\n|$)', block, re.I)
        if m:
            specs['body_dimensions'] = m.group(1).strip()
        transformer_database[code] = specs

doc.close()

print(f"\nTotal lamp database entries: {len(lamp_database)}")
for code, specs in sorted(lamp_database.items()):
    print(f"  {code}: {specs.get('name','?')} | {specs.get('power','?')} | {specs.get('lumen_output','?')} | Socket: {specs.get('socket_type','?')} | {specs.get('input_voltage','?')} | {specs.get('ip_rating','?')}")

print(f"\nTransformer entries: {len(transformer_database)}")

# ============================================
# STEP 2: Build socket-type -> compatible lamps lookup
# ============================================
print("\n--- STEP 2: Building socket compatibility map ---")

socket_to_lamps = defaultdict(list)
for code, specs in lamp_database.items():
    socket = specs.get('socket_type', '')
    if socket:
        socket_to_lamps[socket].append({
            'code': code,
            'name': specs.get('name', ''),
            'power': specs.get('power', ''),
            'power_numeric': specs.get('power_numeric', 0),
            'lumen_output': specs.get('lumen_output', ''),
            'lumen_numeric': specs.get('lumen_numeric', 0),
            'input_voltage': specs.get('input_voltage', ''),
            'dimension': specs.get('dimension', ''),
            'ip_rating': specs.get('ip_rating', ''),
        })

for socket, lamps in sorted(socket_to_lamps.items()):
    print(f"  {socket}: {len(lamps)} lamps")
    for l in lamps:
        print(f"    {l['code']}: {l['name']} {l['power']} {l['lumen_output']}")

# ============================================
# STEP 3: Update LVB lamp products in DB
# ============================================
print("\n--- STEP 3: Updating LVB products with parsed specs ---")

lvb_updated = 0
for code, specs in lamp_database.items():
    update_fields = {
        "light_source": "LED",
        "catalogue_enriched": True,
        "enriched_at": datetime.now(timezone.utc).isoformat()
    }
    for field in ['power', 'power_numeric', 'lumen_output', 'lumen_numeric', 
                  'input_voltage', 'socket_type', 'ip_rating']:
        if specs.get(field):
            update_fields[field] = specs[field]
    
    if specs.get('input_voltage'):
        update_fields['input_voltage_normalized'] = specs['input_voltage']
    if specs.get('ip_rating'):
        update_fields['ip_rating_normalized'] = specs['ip_rating']
    if specs.get('dimension'):
        update_fields['body_dimensions'] = specs['dimension']
    if specs.get('socket_type'):
        update_fields['lamp_type'] = specs['socket_type']
    
    result = db.products.update_many(
        {"base_code": {"$regex": f"^{code}$", "$options": "i"}},
        {"$set": update_fields}
    )
    lvb_updated += result.modified_count

print(f"LVB products updated: {lvb_updated}")

# ============================================
# STEP 4: Enrich ALL LV products with compatible lamp data
# ============================================
print("\n--- STEP 4: Enriching products with compatible lamp data ---")

DEFAULT_CCT = [2700, 3000]
DEFAULT_CCT_OPTIONS = ["2700K", "3000K"]
DEFAULT_CRI = 80

products_with_lamp = list(db.products.find(
    {"base_code": {"$regex": "^LV", "$options": "i"}, 
     "lamp_type": {"$exists": True, "$ne": None}},
    {"_id": 1, "base_code": 1, "family": 1, "lamp_type": 1, "is_parent": 1,
     "power": 1, "power_numeric": 1, "lumen_output": 1, "lumen_numeric": 1,
     "cct_values": 1, "cct_options": 1, "cri_numeric": 1, "cri_values": 1,
     "input_voltage": 1, "configurator": 1, "product_id": 1}
))

enriched = 0
for prod in products_with_lamp:
    code = prod['base_code'].upper()
    if code.startswith('LVB'):
        continue
    
    lamp_type = (prod.get('lamp_type') or '').upper().strip().replace(' ', '')
    type_map = {'M16': 'MR16', 'PAR16': 'GU10', 'G5.3': 'MR16'}
    lamp_type = type_map.get(lamp_type, lamp_type)
    
    compatible = socket_to_lamps.get(lamp_type, [])
    update = {}
    
    # Add compatible lamps reference
    if compatible:
        lamp_refs = []
        for lamp in compatible:
            lamp_refs.append({
                'code': lamp['code'],
                'name': lamp['name'],
                'power': lamp['power'],
                'lumen': lamp['lumen_output'],
                'ip_rating': lamp.get('ip_rating', '')
            })
        update['compatible_lamps'] = lamp_refs
    
    # Fill missing power from compatible lamps
    if not prod.get('power_numeric') and compatible:
        powers = sorted(set(l['power_numeric'] for l in compatible if l['power_numeric']))
        if powers:
            update['power'] = f"{min(powers)}-{max(powers)}W" if len(powers) > 1 else f"{powers[0]}W"
            update['power_numeric'] = max(powers)
    
    # Fill missing lumen from compatible lamps
    if not prod.get('lumen_numeric') and compatible:
        lumens = sorted(set(l['lumen_numeric'] for l in compatible if l['lumen_numeric']))
        if lumens:
            update['lumen_output'] = f"{min(lumens)}-{max(lumens)}lm" if len(lumens) > 1 else f"{lumens[0]}lm"
            update['lumen_numeric'] = max(lumens)
    
    # Fill default CCT
    if not prod.get('cct_values') or prod.get('cct_values') == []:
        update['cct_values'] = DEFAULT_CCT
        update['cct_options'] = DEFAULT_CCT_OPTIONS
    
    # Fill default CRI
    if not prod.get('cri_numeric'):
        update['cri_numeric'] = DEFAULT_CRI
        update['cri_values'] = [f"CRI {DEFAULT_CRI}"]
    
    # Fill input voltage from lamp
    if not prod.get('input_voltage') and compatible:
        voltages = set(l['input_voltage'] for l in compatible if l.get('input_voltage'))
        if voltages:
            update['input_voltage'] = sorted(voltages)[0]
            update['input_voltage_normalized'] = sorted(voltages)[0]
    
    # Add compatible lamp to configurator
    if compatible:
        configurator = prod.get('configurator', {}) or {}
        options = dict(configurator.get('options', {}))
        option_labels = dict(configurator.get('option_labels', {}))
        
        lamp_options = [f"{l['code']} - {l['name']} {l['power']} ({l['lumen_output']})" for l in compatible]
        options['compatible_lamp'] = lamp_options
        option_labels['compatible_lamp'] = f'Compatible Lamp ({lamp_type})'
        
        # Add CCT
        cct_opts = update.get('cct_options') or prod.get('cct_options', [])
        if cct_opts and not options.get('color_temperature'):
            options['color_temperature'] = cct_opts
            option_labels['color_temperature'] = 'Color Temperature'
        
        update['configurator'] = {'options': options, 'option_labels': option_labels}
    
    if update:
        update['enriched_at'] = datetime.now(timezone.utc).isoformat()
        db.products.update_one({"_id": prod["_id"]}, {"$set": update})
        enriched += 1

print(f"Products enriched with lamp data: {enriched}")

# ============================================
# STEP 5: Fill CCT/CRI defaults for remaining products
# ============================================
print("\n--- STEP 5: Filling defaults for remaining products ---")

remaining = list(db.products.find(
    {"base_code": {"$regex": "^LV[LU]", "$options": "i"}, 
     "$or": [{"cct_values": {"$in": [None, []]}}, {"cct_values": {"$exists": False}}]},
    {"_id": 1, "cri_numeric": 1, "configurator": 1}
))

defaults_set = 0
for prod in remaining:
    update = {
        'cct_values': DEFAULT_CCT,
        'cct_options': DEFAULT_CCT_OPTIONS,
    }
    if not prod.get('cri_numeric'):
        update['cri_numeric'] = DEFAULT_CRI
        update['cri_values'] = [f"CRI {DEFAULT_CRI}"]
    
    # Also add CCT to configurator
    configurator = prod.get('configurator', {}) or {}
    options = dict(configurator.get('options', {}))
    option_labels = dict(configurator.get('option_labels', {}))
    if not options.get('color_temperature'):
        options['color_temperature'] = DEFAULT_CCT_OPTIONS
        option_labels['color_temperature'] = 'Color Temperature'
        update['configurator'] = {'options': options, 'option_labels': option_labels}
    
    db.products.update_one({"_id": prod["_id"]}, {"$set": update})
    defaults_set += 1

print(f"Defaults set: {defaults_set}")

# ============================================
# STEP 6: Propagate to variants
# ============================================
print("\n--- STEP 6: Propagating to variants ---")

parents = list(db.products.find(
    {"base_code": {"$regex": "^LV", "$options": "i"}, "is_parent": True,
     "compatible_lamps": {"$exists": True}},
    {"_id": 0, "product_id": 1, "compatible_lamps": 1, "cct_values": 1, "cct_options": 1,
     "cri_numeric": 1, "cri_values": 1, "power": 1, "power_numeric": 1,
     "lumen_output": 1, "lumen_numeric": 1, "input_voltage": 1, "configurator": 1}
))

variants_updated = 0
for parent in parents:
    update_fields = {}
    for field in ['compatible_lamps', 'cct_values', 'cct_options', 'cri_numeric', 'cri_values']:
        if parent.get(field):
            update_fields[field] = parent[field]
    
    if update_fields:
        result = db.products.update_many(
            {"parent_id": parent["product_id"], "compatible_lamps": {"$exists": False}},
            {"$set": update_fields}
        )
        variants_updated += result.modified_count

# Propagate power/lumen/configurator
for parent in parents:
    update_fields = {}
    for field in ['power', 'power_numeric', 'lumen_output', 'lumen_numeric', 'configurator']:
        if parent.get(field):
            update_fields[field] = parent[field]
    if update_fields:
        db.products.update_many(
            {"parent_id": parent["product_id"],
             "$or": [{"power": None}, {"power": {"$exists": False}}]},
            {"$set": update_fields}
        )

print(f"Variants updated: {variants_updated}")

# ============================================
# FINAL STATS
# ============================================
print(f"\n{'='*70}")
print("FINAL STATS")
print(f"{'='*70}")

total = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}})
with_power = db.products.count_documents({"base_code": {"$regex": "^LV"}, "power_numeric": {"$exists": True, "$ne": None}})
with_lumen = db.products.count_documents({"base_code": {"$regex": "^LV"}, "lumen_numeric": {"$exists": True, "$ne": None}})
with_cct = db.products.count_documents({"base_code": {"$regex": "^LV"}, "cct_values": {"$exists": True, "$ne": []}})
with_cri = db.products.count_documents({"base_code": {"$regex": "^LV"}, "cri_numeric": {"$exists": True, "$ne": None}})
with_lamps = db.products.count_documents({"base_code": {"$regex": "^LV"}, "compatible_lamps": {"$exists": True, "$ne": []}})
with_config = db.products.count_documents({"base_code": {"$regex": "^LV"}, "configurator.options": {"$exists": True}})

print(f"Total LV: {total}")
print(f"Power: {with_power}/{total} ({with_power*100//total}%)")
print(f"Lumen: {with_lumen}/{total} ({with_lumen*100//total}%)")
print(f"CCT: {with_cct}/{total} ({with_cct*100//total}%)")
print(f"CRI: {with_cri}/{total} ({with_cri*100//total}%)")
print(f"Compatible lamps: {with_lamps}")
print(f"Configurator: {with_config}")
print("DONE!")
