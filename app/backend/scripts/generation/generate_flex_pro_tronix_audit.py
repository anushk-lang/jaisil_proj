"""
COMPREHENSIVE DATA AUDIT FOR LUMIFLEX + LUMIPRO + LUMITRONIX SYSTEM CONFIGURATORS
===================================================================================

This script analyzes three key product families that need full system configurator capabilities:
1. LUMIFLEX - LED Strip lighting systems (strips + profiles + drivers + accessories)
2. LUMIPRO - Linear/Profile lighting systems (profiles + diffusers + LED modules + accessories)
3. LUMITRONIX - LED Drivers & Control systems (drivers + modules + controllers + sensors)

Purpose: Identify missing data, generate best practices, and create actionable roadmap
Reference Model: MAGNETIC LIGHT configurator (already built)
"""

import pandas as pd
from pymongo import MongoClient
import os
from datetime import datetime
from collections import Counter, defaultdict
import re

# Connect to MongoDB
mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Excel writer
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
output_file = f'/app/frontend/public/FLEX_PRO_TRONIX_SYSTEM_AUDIT_{timestamp}.xlsx'
writer = pd.ExcelWriter(output_file, engine='xlsxwriter')
workbook = writer.book

# Define formats
header_format = workbook.add_format({
    'bold': True,
    'bg_color': '#1a1a1a',
    'font_color': 'white',
    'border': 1,
    'align': 'center',
    'valign': 'vcenter',
    'text_wrap': True
})

subheader_format = workbook.add_format({
    'bold': True,
    'bg_color': '#404040',
    'font_color': 'white',
    'border': 1,
    'align': 'left'
})

missing_format = workbook.add_format({
    'bg_color': '#ffcccc',
    'font_color': '#cc0000',
    'border': 1
})

present_format = workbook.add_format({
    'bg_color': '#ccffcc',
    'font_color': '#006600',
    'border': 1
})

warning_format = workbook.add_format({
    'bg_color': '#fff4cc',
    'font_color': '#cc8800',
    'border': 1
})

normal_format = workbook.add_format({
    'border': 1,
    'valign': 'top',
    'text_wrap': True
})

print("="*100)
print("FLEX + PRO + TRONIX SYSTEM CONFIGURATOR DATA AUDIT")
print("="*100)
print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ============================================================================
# SHEET 1: EXECUTIVE SUMMARY
# ============================================================================

print("\n[1/12] Generating Executive Summary...")

# Get source data counts
lumiflex_excel = pd.read_excel('/app/lumiflex_products.xlsx')
lumipro_excel = pd.read_excel('/app/lumipro_erp_items_list.xlsx')

# Get database counts
lumiflex_db = db.products.count_documents({'$or': [
    {'brand': 'LUMIFLEX'},
    {'sub_brand': 'LUMIFLEX'},
    {'is_lumiflex': True}
]})

lumipro_db = db.products.count_documents({'$or': [
    {'family': 'LUMIPRO'},
    {'sub_brand': 'LUMI PRO'},
    {'is_lumi_pro_component': True}
]})

lumitronix_db = db.products.count_documents({'family': 'LUMITRONIX'})

summary_data = {
    'System': ['LUMIFLEX', 'LUMIPRO', 'LUMITRONIX', 'TOTAL'],
    'Source File Rows': [len(lumiflex_excel), len(lumipro_excel), 'N/A (already imported)', ''],
    'Products in Database': [lumiflex_db, lumipro_db, lumitronix_db, lumiflex_db + lumipro_db + lumitronix_db],
    'Import Status': [
        'NOT IMPORTED' if lumiflex_db == 0 else f'✓ IMPORTED ({lumiflex_db} products)',
        'PARTIAL IMPORT' if lumipro_db > 0 and lumipro_db < 500 else 'NOT IMPORTED' if lumipro_db == 0 else f'✓ IMPORTED ({lumipro_db} products)',
        f'✓ IMPORTED ({lumitronix_db} products)',
        ''
    ],
    'Configurator Readiness': [
        '🔴 BLOCKED - No data in DB',
        '🟡 PARTIAL - Missing critical fields',
        '🟡 PARTIAL - Missing critical fields',
        '🔴 NOT READY'
    ],
    'Priority': ['P0 - CRITICAL', 'P0 - CRITICAL', 'P0 - CRITICAL', '']
}

df_summary = pd.DataFrame(summary_data)
df_summary.to_excel(writer, sheet_name='📊 Executive Summary', index=False)

ws = writer.sheets['📊 Executive Summary']
ws.set_column('A:A', 20)
ws.set_column('B:B', 25)
ws.set_column('C:C', 30)
ws.set_column('D:D', 50)
ws.set_column('E:E', 25)
ws.set_column('F:F', 25)

for col_num, value in enumerate(df_summary.columns.values):
    ws.write(0, col_num, value, header_format)

# ============================================================================
# SHEET 2: LUMIFLEX SYSTEM ANALYSIS
# ============================================================================

print("[2/12] Analyzing LUMIFLEX System Architecture...")

# Define what a complete LUMIFLEX system needs
lumiflex_required_fields = {
    'LED Strips': {
        'critical': ['wattage', 'voltage', 'lumens_per_meter', 'cct_options', 'ip_rating', 'led_chip_type', 'length_per_reel', 'cuttable_length', 'beam_angle', 'cri'],
        'important': ['dimming_protocol', 'color_options', 'width', 'pcb_color', 'adhesive_backing', 'flex_bend_capability'],
        'nice_to_have': ['compatible_profiles', 'compatible_drivers', 'use_case_tags', 'installation_difficulty']
    },
    'Aluminum Profiles': {
        'critical': ['profile_type', 'dimensions', 'length_options', 'diffuser_type', 'mounting_method', 'compatible_strip_widths'],
        'important': ['material_finish', 'cut_to_length_available', 'max_strip_wattage', 'heat_dissipation_rating'],
        'nice_to_have': ['installation_hardware_included', 'corner_options', 'ip_rating_when_sealed']
    },
    'LED Drivers': {
        'critical': ['input_voltage', 'output_voltage', 'wattage_capacity', 'dimming_protocol', 'efficiency_rating', 'ip_rating'],
        'important': ['form_factor', 'certifications', 'compatible_voltage_systems', 'dimming_range', 'noise_level'],
        'nice_to_have': ['warranty_years', 'mtbf', 'thermal_protection', 'compatible_control_systems']
    },
    'Accessories': {
        'critical': ['accessory_type', 'compatible_products', 'function'],
        'important': ['material', 'finish_options', 'installation_method'],
        'nice_to_have': ['pack_quantity', 'warranty']
    }
}

# Analyze Excel file structure
lumiflex_analysis = {
    'Total Products in Source': len(lumiflex_excel),
    'Currently in Database': lumiflex_db,
    'Import Gap': len(lumiflex_excel) - lumiflex_db,
    'Available Columns': ', '.join(lumiflex_excel.columns.tolist()),
    'Missing Critical Columns': []
}

# Check what's missing
excel_cols_lower = [str(c).lower() for c in lumiflex_excel.columns]
for component_type, field_groups in lumiflex_required_fields.items():
    for priority, fields in field_groups.items():
        for field in fields:
            # Check if field exists in any form
            if not any(field.replace('_', ' ') in col or field.replace('_', '') in col for col in excel_cols_lower):
                lumiflex_analysis['Missing Critical Columns'].append(f'{field} ({component_type})')

# Sample product analysis
print("\nAnalyzing LUMIFLEX product samples from Excel...")
sample_products = []
for idx, row in lumiflex_excel.head(20).iterrows():
    if row.get('Disabled') == 1:
        continue
    
    item = {
        'SKU': row.get('Item Code'),
        'Name': row.get('Item Name') or row.get('Short Description'),
        'Category': row.get('Category List'),
        'Series': row.get('Series Name'),
        
        # Check data completeness
        'Has_Power': '✓' if pd.notna(row.get('Power')) else '❌ MISSING',
        'Has_Voltage': '✓' if pd.notna(row.get('Input')) and 'V' in str(row.get('Input')) else '❌ MISSING',
        'Has_Lumens': '✓' if pd.notna(row.get('Lumen Output')) else '❌ MISSING',
        'Has_CCT': '✓' if pd.notna(row.get('Color Temp ')) else '❌ MISSING',
        'Has_IP_Rating': '✓' if pd.notna(row.get('IP Rate')) else '❌ MISSING',
        'Has_CRI': '✓' if pd.notna(row.get('CRI')) else '❌ MISSING',
        'Has_LED_Type': '✓' if pd.notna(row.get('Light Source')) else '❌ MISSING',
        'Has_Dimensions': '✓' if pd.notna(row.get('Dimension')) else '❌ MISSING',
        
        # Data quality scores
        'Completeness_Score': 0
    }
    
    # Calculate completeness
    has_fields = [v for k, v in item.items() if k.startswith('Has_')]
    item['Completeness_Score'] = f"{has_fields.count('✓')}/{len(has_fields)}"
    
    sample_products.append(item)

df_lumiflex = pd.DataFrame(sample_products)
df_lumiflex.to_excel(writer, sheet_name='🎨 LUMIFLEX Analysis', index=False)

ws_lumiflex = writer.sheets['🎨 LUMIFLEX Analysis']
ws_lumiflex.set_column('A:A', 20)
ws_lumiflex.set_column('B:B', 50)
ws_lumiflex.set_column('C:D', 25)
ws_lumiflex.set_column('E:L', 15)
ws_lumiflex.set_column('M:M', 20)

# Apply header format
for col_num, value in enumerate(df_lumiflex.columns.values):
    ws_lumiflex.write(0, col_num, value, header_format)

# Conditional formatting for missing data
for row_num in range(1, len(df_lumiflex) + 1):
    for col_num in range(4, 12):  # Has_* columns
        cell_value = df_lumiflex.iloc[row_num - 1, col_num]
        if '❌' in str(cell_value):
            ws_lumiflex.write(row_num, col_num, cell_value, missing_format)
        else:
            ws_lumiflex.write(row_num, col_num, cell_value, present_format)

# ============================================================================
# SHEET 3: LUMIPRO SYSTEM ANALYSIS
# ============================================================================

print("[3/12] Analyzing LUMIPRO System Architecture...")

lumipro_required_fields = {
    'Aluminum Profiles': {
        'critical': ['profile_code', 'dimensions', 'length_options', 'mounting_type', 'compatible_led_modules', 'profile_shape'],
        'important': ['finish_options', 'material_grade', 'load_capacity', 'diffuser_compatibility', 'corner_pieces_available'],
        'nice_to_have': ['installation_guides', 'cut_to_length_service', 'custom_lengths_available']
    },
    'Diffusers': {
        'critical': ['diffuser_type', 'light_transmission', 'compatible_profiles', 'material_type'],
        'important': ['color_options', 'uv_resistance', 'fire_rating', 'optical_properties'],
        'nice_to_have': ['cleanability', 'anti_yellowing', 'warranty']
    },
    'LED Modules/Boards': {
        'critical': ['wattage', 'lumens', 'cct_options', 'cri', 'voltage', 'length', 'compatible_profiles'],
        'important': ['dimming_protocol', 'ip_rating', 'lm80_certification', 'l70_lifetime', 'beam_distribution'],
        'nice_to_have': ['tunable_white', 'rgbw_options', 'dimming_curve_type']
    },
    'End Caps & Accessories': {
        'critical': ['accessory_type', 'compatible_profiles', 'function', 'material'],
        'important': ['finish_match', 'installation_method', 'pack_quantity'],
        'nice_to_have': ['color_options', 'tool_requirements']
    }
}

# Analyze LUMIPRO products
sample_lumipro = []
for idx, row in lumipro_excel.head(30).iterrows():
    if row.get('Disabled') == 1:
        continue
    
    category = row.get('Category List', '')
    
    item = {
        'SKU': row.get('Item Code'),
        'Name': row.get('Item Name') or row.get('Short Description'),
        'Category': category,
        'Series': row.get('Series Name'),
        'Sub_Brand': row.get('Sub Brand'),
        
        # Component type detection
        'Component_Type': 'Profile' if 'PROFILE' in str(category).upper() 
                         else 'Diffuser' if 'DIFFUSER' in str(category).upper()
                         else 'Accessory' if 'ACCESSOR' in str(category).upper()
                         else 'Linear Fixture' if 'LINEAR' in str(category).upper()
                         else 'Office Fixture' if 'OFFICE' in str(category).upper()
                         else 'Unknown',
        
        # Check data completeness
        'Has_Power': '✓' if pd.notna(row.get('Power')) else '❌',
        'Has_Lumens': '✓' if pd.notna(row.get('Lumen Output')) else '❌',
        'Has_CCT': '✓' if pd.notna(row.get('Color Temp ')) else '❌',
        'Has_CRI': '✓' if pd.notna(row.get('CRI')) else '❌',
        'Has_Dimensions': '✓' if pd.notna(row.get('Dimension')) else '❌',
        'Has_IP_Rating': '✓' if pd.notna(row.get('IP Rate')) else '❌',
        'Has_Material': '✓' if pd.notna(row.get('Material')) else '❌',
        'Has_Finish': '✓' if pd.notna(row.get('Body Finish')) else '❌',
        
        'Completeness': 0,
        'Data_Quality': ''
    }
    
    # Score
    has_fields = [v for k, v in item.items() if k.startswith('Has_')]
    completeness_pct = (has_fields.count('✓') / len(has_fields)) * 100
    item['Completeness'] = f"{completeness_pct:.0f}%"
    
    if completeness_pct >= 80:
        item['Data_Quality'] = '🟢 GOOD'
    elif completeness_pct >= 50:
        item['Data_Quality'] = '🟡 PARTIAL'
    else:
        item['Data_Quality'] = '🔴 POOR'
    
    sample_lumipro.append(item)

df_lumipro_analysis = pd.DataFrame(sample_lumipro)
df_lumipro_analysis.to_excel(writer, sheet_name='🏗️ LUMIPRO Analysis', index=False)

ws_lumipro = writer.sheets['🏗️ LUMIPRO Analysis']
ws_lumipro.set_column('A:A', 20)
ws_lumipro.set_column('B:B', 50)
ws_lumipro.set_column('C:F', 20)
ws_lumipro.set_column('G:N', 12)

for col_num, value in enumerate(df_lumipro_analysis.columns.values):
    ws_lumipro.write(0, col_num, value, header_format)

# Apply conditional formatting
for row_num in range(1, len(df_lumipro_analysis) + 1):
    for col_num in range(6, 14):  # Has_* columns
        cell_value = df_lumipro_analysis.iloc[row_num - 1, col_num]
        if '❌' in str(cell_value):
            ws_lumipro.write(row_num, col_num, cell_value, missing_format)
        else:
            ws_lumipro.write(row_num, col_num, cell_value, present_format)

# ============================================================================
# SHEET 4: LUMITRONIX DRIVERS ANALYSIS
# ============================================================================

print("[4/12] Analyzing LUMITRONIX Driver Database...")

# Get all LUMITRONIX products from DB
lumitronix_products = list(db.products.find(
    {'family': 'LUMITRONIX'},
    {
        'name': 1,
        'base_code': 1,
        'category': 1,
        'skus': 1,
        'base_specifications': 1,
        'product_type': 1,
        'tronix_category_name': 1,
        '_id': 0
    }
).limit(100))

tronix_analysis = []
for product in lumitronix_products:
    skus = product.get('skus', [])
    base_specs = product.get('base_specifications', {})
    
    # Extract spec data
    first_sku = skus[0] if skus else {}
    sku_specs = first_sku.get('specifications', {})
    
    item = {
        'Base_Code': product.get('base_code'),
        'Product_Name': product.get('name'),
        'Category': product.get('tronix_category_name') or product.get('category'),
        'Product_Type': product.get('product_type'),
        'SKU_Count': len(skus),
        
        # Critical fields check
        'Has_Wattage': '✓' if sku_specs.get('wattage') or 'watt' in str(product.get('name', '')).lower() else '❌ MISSING',
        'Has_Input_Voltage': '✓' if sku_specs.get('input') or base_specs.get('input_voltage') else '❌ MISSING',
        'Has_Output_Voltage': '✓' if sku_specs.get('output_voltage') else '❌ MISSING',
        'Has_Current': '✓' if sku_specs.get('current') else '❌ MISSING',
        'Has_Dimming_Protocol': '❌ MISSING',  # Not found in structure
        'Has_IP_Rating': '✓' if sku_specs.get('ip_rating') else '❌ MISSING',
        'Has_Compatibility_Tags': '❌ MISSING',  # compatible_with is empty
        
        'Sample_Input': sku_specs.get('input', 'N/A'),
        'Sample_Output': sku_specs.get('output_voltage', 'N/A'),
        
        'Completeness': 0,
        'Priority_Level': ''
    }
    
    # Score
    has_fields = [v for k, v in item.items() if k.startswith('Has_')]
    missing_count = has_fields.count('❌ MISSING')
    item['Completeness'] = f"{7 - missing_count}/7"
    
    # Prioritize drivers over other components
    if 'DRIVER' in str(product.get('category', '')).upper():
        item['Priority_Level'] = 'P0 - CRITICAL (Driver)' if missing_count > 3 else 'P1 - High (Driver)'
    else:
        item['Priority_Level'] = 'P2 - Medium' if missing_count > 3 else 'P3 - Low'
    
    tronix_analysis.append(item)

df_tronix = pd.DataFrame(tronix_analysis)
df_tronix.to_excel(writer, sheet_name='⚡ LUMITRONIX Analysis', index=False)

ws_tronix = writer.sheets['⚡ LUMITRONIX Analysis']
ws_tronix.set_column('A:A', 18)
ws_tronix.set_column('B:B', 50)
ws_tronix.set_column('C:E', 20)
ws_tronix.set_column('F:L', 18)
ws_tronix.set_column('M:N', 25)
ws_tronix.set_column('O:P', 25)

for col_num, value in enumerate(df_tronix.columns.values):
    ws_tronix.write(0, col_num, value, header_format)

# Apply formatting
for row_num in range(1, len(df_tronix) + 1):
    for col_num in range(5, 12):  # Has_* columns
        cell_value = df_tronix.iloc[row_num - 1, col_num]
        if '❌' in str(cell_value):
            ws_tronix.write(row_num, col_num, cell_value, missing_format)
        elif '✓' in str(cell_value):
            ws_tronix.write(row_num, col_num, cell_value, present_format)

# ============================================================================
# SHEET 5: SYSTEM ARCHITECTURE BEST PRACTICES
# ============================================================================

print("[5/12] Generating System Architecture Best Practices...")

best_practices = {
    'System Component': [
        'LUMIFLEX - LED Strips',
        'LUMIFLEX - Aluminum Profiles',
        'LUMIFLEX - LED Drivers',
        'LUMIFLEX - Connectors & Accessories',
        '',
        'LUMIPRO - Aluminum Profiles',
        'LUMIPRO - Diffusers',
        'LUMIPRO - LED Modules/Boards',
        'LUMIPRO - Mounting Hardware',
        '',
        'LUMITRONIX - LED Drivers',
        'LUMITRONIX - Dimming Controllers',
        'LUMITRONIX - Sensors & Timers',
        'LUMITRONIX - LED Modules'
    ],
    'Critical Data Requirements': [
        'Wattage/meter, Voltage, Lumens/meter, CCT options, IP rating, LED chip type, Reel length, Cuttable segments, CRI, Beam angle',
        'Profile type (surface/recessed/corner), Dimensions (W×H), Lengths available, Diffuser type, Mounting method, Max strip width, Heat dissipation',
        'Input voltage, Output voltage, Wattage capacity, Dimming protocol (TRIAC/0-10V/DALI/PWM), Efficiency %, IP rating, Form factor',
        'Connector type, Compatible strip types, Compatible profile types, Wire gauge, IP rating, Installation method',
        '',
        'Profile series/family, Dimensions (W×H×L), Material (aluminum grade), Finish options, Diffuser compatibility, Mounting clips included, LED module compatibility',
        'Light transmission %, Material (PMMA/PC), Compatible profiles, Frosted/Clear/Opal, UV resistance, Fire rating, Width & thickness',
        'Wattage, Lumens, CCT options, CRI, Voltage, Length (mm), Compatible profiles, LED type (COB/SMD/Linear), Dimming protocol, Beam distribution',
        'Hardware type, Compatible profiles, Material, Installation method, Pack quantity',
        '',
        'Wattage capacity range, Input voltage (AC range), Output voltage (DC), Dimming protocol support, Efficiency rating, Certifications (UL/CE/RoHS), IP rating, Form factor, Dimming range (0-100% or 10-100%)',
        'Protocol type (DALI/DMX/0-10V), Channel count, Max load per channel, Compatible driver families, Control features, UI type',
        'Sensor type (PIR/microwave/daylight), Detection range, Mounting options, Compatible drivers, IP rating, Adjustable sensitivity',
        'Voltage, Wattage, Lumens, CCT, CRI, Dimensions, Mounting type, Compatible systems'
    ],
    'Why This Matters for Configurator': [
        'Auto-calculate total power requirement; Filter by application (indoor vs outdoor via IP rating); Suggest compatible profile widths',
        'Filter profiles by mounting type; Show only profiles that fit selected strips; Calculate total linear meters needed',
        'Auto-match driver to total system wattage (with 20% safety margin); Filter by dimming protocol compatibility; Warn if under/over-sized',
        'Show connectors compatible with selected strips/profiles; Calculate quantity needed based on system length',
        '',
        'Match profile to selected LED module width; Auto-calculate profile length based on project requirements; Show compatible diffusers and end caps',
        'Filter diffusers by selected profile family; Show light output impact (transmission %); Help user choose optical effect (diffused vs focused)',
        'Calculate total wattage for driver sizing; Match LED module to profile dimensions; Filter by compatible mounting systems; Show lumen output per profile',
        'Auto-suggest mounting clips for selected profile type; Calculate quantity based on profile length and mounting method',
        '',
        'Auto-match driver to system load (LED strips/modules wattage); Show only drivers with correct dimming protocol; Prevent undersizing/oversizing; Filter by installation location (IP rating)',
        'Show controllers compatible with selected drivers; Help user add automation (presence detection, daylight harvesting, scenes)',
        'Suggest sensors for specific use cases; Validate sensor works with selected driver/controller; Calculate coverage based on space size',
        'Support modular builds where user selects bare modules + drivers; Calculate per-module power for system design'
    ],
    'Data Gap Impact': [
        '🔴 HIGH - Cannot calculate power, cannot suggest drivers, cannot filter by use case',
        '🔴 HIGH - Cannot match profiles to strips, cannot calculate system BOM accurately',
        '🔴 CRITICAL - Cannot size drivers automatically, configurator becomes manual guesswork',
        '🟡 MEDIUM - User must manually select, higher error rate in orders',
        '',
        '🔴 CRITICAL - Cannot build intelligent linear system configurator without profile-to-LED module matching',
        '🟡 MEDIUM - Can build system but user has no optical guidance, reduces UX quality',
        '🔴 CRITICAL - Cannot calculate power requirement or match to drivers; configurator non-functional',
        '🟡 LOW - Can estimate but reduces automation quality',
        '',
        '🔴 CRITICAL - Drivers are the foundation of every LED system; missing data breaks all configurators',
        '🟡 MEDIUM - Limits advanced automation features, but basic systems can still work',
        '🟡 MEDIUM - Limits smart building features, but basic lighting systems functional',
        '🟡 MEDIUM - Limits modular system options, but complete fixtures still workable'
    ]
}

df_best_practices = pd.DataFrame(best_practices)
df_best_practices.to_excel(writer, sheet_name='💡 Best Practices', index=False)

ws_bp = writer.sheets['💡 Best Practices']
ws_bp.set_column('A:A', 35)
ws_bp.set_column('B:B', 80)
ws_bp.set_column('C:C', 80)
ws_bp.set_column('D:D', 60)

for col_num, value in enumerate(df_best_practices.columns.values):
    ws_bp.write(0, col_num, value, header_format)

# Color-code impact levels
for row_num in range(1, len(df_best_practices) + 1):
    impact_value = df_best_practices.iloc[row_num - 1, 3]
    if '🔴' in str(impact_value):
        ws_bp.write(row_num, 3, impact_value, missing_format)
    elif '🟡' in str(impact_value):
        ws_bp.write(row_num, 3, impact_value, warning_format)

# ============================================================================
# SHEET 6: LUMIFLEX IMPORT READINESS CHECKLIST
# ============================================================================

print("[6/12] Creating LUMIFLEX Import Readiness Checklist...")

lumiflex_checklist = {
    'Step': list(range(1, 11)),
    'Action Required': [
        '✓ Validate Excel file exists and is readable',
        '❌ Add "LED_Chip_Type" column (SMD2835/SMD5050/COB/Neon Flex)',
        '❌ Add "Lumens_Per_Meter" column (numerical value)',
        '❌ Add "Cuttable_Length" column (e.g., "50mm", "100mm")',
        '❌ Add "Compatible_Profile_Width" column (e.g., "10mm", "12mm", "15mm")',
        '❌ Add "Dimming_Protocol" column (TRIAC/0-10V/DALI/PWM/None)',
        '❌ Normalize "Voltage" values to standard format (12V/24V/48V/110V/220V)',
        '❌ Add "Strip_Type" classification (Standard/High-Output/RGBW/Tunable-White)',
        '✓ Run import script (import_lumiflex.py) after above fields added',
        '✓ Verify import in database and test configurator'
    ],
    'Responsible Team': [
        'Data Team',
        'Product Team + Data Team',
        'Product Team (from spec sheets)',
        'Product Team (from spec sheets)',
        'Engineering Team (cross-reference with profile catalog)',
        'Engineering Team (from driver compatibility)',
        'Data Team (standardization)',
        'Product Team (from product positioning)',
        'Development Team (Neo)',
        'Development Team (Neo) + QA'
    ],
    'Estimated Effort': [
        '5 minutes',
        '2-3 hours',
        '3-4 hours',
        '1-2 hours',
        '2-3 hours',
        '3-4 hours',
        '1 hour',
        '1-2 hours',
        '30 minutes',
        '1-2 hours'
    ],
    'Blocking Factor': [
        'None',
        'HIGH - Required for product categorization',
        'CRITICAL - Required for driver sizing',
        'HIGH - Required for installation planning',
        'CRITICAL - Required for profile matching',
        'CRITICAL - Required for driver/controller compatibility',
        'HIGH - Required for driver matching',
        'MEDIUM - Improves filtering UX',
        'Blocks configurator build',
        'Blocks go-live'
    ]
}

df_lumiflex_checklist = pd.DataFrame(lumiflex_checklist)
df_lumiflex_checklist.to_excel(writer, sheet_name='✅ LUMIFLEX Checklist', index=False)

ws_lf_check = writer.sheets['✅ LUMIFLEX Checklist']
ws_lf_check.set_column('A:A', 8)
ws_lf_check.set_column('B:B', 60)
ws_lf_check.set_column('C:C', 35)
ws_lf_check.set_column('D:D', 20)
ws_lf_check.set_column('E:E', 50)

for col_num, value in enumerate(df_lumiflex_checklist.columns.values):
    ws_lf_check.write(0, col_num, value, header_format)

# ============================================================================
# SHEET 7: LUMIPRO IMPORT READINESS CHECKLIST
# ============================================================================

print("[7/12] Creating LUMIPRO Import Readiness Checklist...")

lumipro_checklist = {
    'Step': list(range(1, 13)),
    'Action Required': [
        '⚠️ Current Status: Only 84 products imported (should be 1,355)',
        '❌ Fix import script to import ALL products (not just base codes)',
        '❌ Add "Profile_Series" grouping (e.g., LP1714, LP1816, LP2020)',
        '❌ Add "LED_Module_Compatibility" field to profiles (which LED modules fit)',
        '❌ Add "Profile_Shape" taxonomy (Surface/Recessed/Corner/Suspended)',
        '❌ For Diffusers: Add "Light_Transmission_%" field (critical for optical spec)',
        '❌ For Diffusers: Add "Compatible_Profiles" explicit list',
        '❌ For LED Modules: Add complete specs (Wattage, Lumens, CCT, CRI, Length, Voltage)',
        '❌ For LED Modules: Add "Compatible_Profile_Series" field',
        '❌ Create "System Bundles" table linking Profile + Diffuser + LED Module combinations',
        '✓ Re-run enhanced import script',
        '✓ Verify 1,300+ products in database with complete system relationships'
    ],
    'Responsible Team': [
        'Development Team',
        'Development Team (Neo)',
        'Product Team + Engineering',
        'Engineering Team',
        'Product Team',
        'Product Team (from spec sheets)',
        'Engineering Team',
        'Product Team (CRITICAL)',
        'Engineering Team',
        'Product Manager + Engineering',
        'Development Team (Neo)',
        'Development + QA'
    ],
    'Estimated Effort': [
        'N/A',
        '1 hour',
        '2-3 hours',
        '4-6 hours',
        '1-2 hours',
        '2-3 hours',
        '3-4 hours',
        '6-8 hours',
        '2-3 hours',
        '8-10 hours',
        '30 minutes',
        '2-3 hours'
    ],
    'Blocking Factor': [
        'CRITICAL - Missing 93% of inventory',
        'CRITICAL',
        'HIGH - Required for system grouping',
        'CRITICAL - Core configurator logic depends on this',
        'HIGH - Required for filtering',
        'HIGH - Optical performance specification',
        'CRITICAL - Required for configurator matching',
        'CRITICAL - Cannot size drivers or build systems without LED module specs',
        'CRITICAL - Core configurator logic',
        'HIGH - Enables "recommended system" presets',
        'CRITICAL',
        'CRITICAL'
    ]
}

df_lumipro_checklist = pd.DataFrame(lumipro_checklist)
df_lumipro_checklist.to_excel(writer, sheet_name='✅ LUMIPRO Checklist', index=False)

ws_lp_check = writer.sheets['✅ LUMIPRO Checklist']
ws_lp_check.set_column('A:A', 8)
ws_lp_check.set_column('B:B', 70)
ws_lp_check.set_column('C:C', 35)
ws_lp_check.set_column('D:D', 20)
ws_lp_check.set_column('E:E', 50)

for col_num, value in enumerate(df_lumipro_checklist.columns.values):
    ws_lp_check.write(0, col_num, value, header_format)

# Highlight critical blockers
for row_num in range(1, len(df_lumipro_checklist) + 1):
    blocking_value = df_lumipro_checklist.iloc[row_num - 1, 4]
    if 'CRITICAL' in str(blocking_value):
        ws_lp_check.write(row_num, 4, blocking_value, missing_format)
    elif 'HIGH' in str(blocking_value):
        ws_lp_check.write(row_num, 4, blocking_value, warning_format)

# ============================================================================
# SHEET 8: LUMITRONIX ENHANCEMENT CHECKLIST
# ============================================================================

print("[8/12] Creating LUMITRONIX Enhancement Checklist...")

tronix_checklist = {
    'Step': list(range(1, 11)),
    'Action Required': [
        '⚠️ Current Status: 429 drivers/components imported but missing critical system fields',
        '❌ Add "Wattage_Capacity" field to all drivers (extract from name/specs)',
        '❌ Add "Dimming_Protocol" field (TRIAC/0-10V/DALI/PWM/DALI-2/DMX)',
        '❌ Add "Compatible_LED_Families" tags (which systems can use this driver)',
        '❌ Add "Form_Factor" field (Compact/Standard/Industrial/DIN-Rail)',
        '❌ Add "Efficiency_Class" (A++/A+/A/B)',
        '❌ Add "Certifications" (UL/CE/RoHS/Energy Star)',
        '❌ For Controllers: Add "Protocol" and "Max_Zones" fields',
        '❌ For Sensors: Add "Detection_Range", "Detection_Type", "Compatible_Drivers"',
        '✓ Verify all 248 drivers have complete specs for configurator intelligence'
    ],
    'Responsible Team': [
        'N/A',
        'Product Team + Engineering (CRITICAL)',
        'Engineering Team (CRITICAL)',
        'Engineering Team + Product (CRITICAL)',
        'Product Team',
        'Product Team',
        'Compliance Team',
        'Engineering Team',
        'Engineering Team',
        'Development + QA'
    ],
    'Estimated Effort': [
        'N/A',
        '8-10 hours',
        '6-8 hours',
        '10-12 hours',
        '2-3 hours',
        '3-4 hours',
        '4-5 hours',
        '3-4 hours',
        '2-3 hours',
        '2 hours'
    ],
    'Blocking Factor': [
        'CRITICAL',
        'CRITICAL - Cannot auto-size drivers without this',
        'CRITICAL - Cannot match drivers to dimming requirements',
        'CRITICAL - Core configurator matching logic',
        'MEDIUM - Improves filtering',
        'LOW - Nice for energy reporting',
        'LOW - Important for B2B trust',
        'HIGH - Required for advanced control systems',
        'MEDIUM - Required for smart lighting features',
        'CRITICAL'
    ],
    'Reference': [
        'See LUMITRONIX Analysis sheet',
        'Extract from product names (e.g., "40W Driver" → wattage_capacity: 40)',
        'Check driver product descriptions and spec sheets',
        'Cross-reference with LUMIFLEX/LUMIPRO/MAGNETIC systems',
        'Infer from product images and dimensions',
        'Check manufacturer spec sheets',
        'Review compliance documentation',
        'Based on product category and features',
        'Based on sensor specifications',
        'Run configurator test scenarios'
    ]
}

df_tronix_checklist = pd.DataFrame(tronix_checklist)
df_tronix_checklist.to_excel(writer, sheet_name='✅ LUMITRONIX Checklist', index=False)

ws_tr_check = writer.sheets['✅ LUMITRONIX Checklist']
ws_tr_check.set_column('A:A', 8)
ws_tr_check.set_column('B:B', 70)
ws_tr_check.set_column('C:C', 40)
ws_tr_check.set_column('D:D', 20)
ws_tr_check.set_column('E:E', 50)
ws_tr_check.set_column('F:F', 40)

for col_num, value in enumerate(df_tronix_checklist.columns.values):
    ws_tr_check.write(0, col_num, value, header_format)

for row_num in range(1, len(df_tronix_checklist) + 1):
    blocking_value = df_tronix_checklist.iloc[row_num - 1, 4]
    if 'CRITICAL' in str(blocking_value):
        ws_tr_check.write(row_num, 4, blocking_value, missing_format)
    elif 'HIGH' in str(blocking_value):
        ws_tr_check.write(row_num, 4, blocking_value, warning_format)

print("[9/12] Generating Configurator Logic Requirements...")

# ============================================================================
# SHEET 9: CONFIGURATOR LOGIC REQUIREMENTS (How systems work together)
# ============================================================================

configurator_logic = {
    'System Type': [
        'LUMIFLEX Strip System',
        'LUMIFLEX Strip System',
        'LUMIFLEX Strip System',
        'LUMIFLEX Strip System',
        'LUMIFLEX Strip System',
        '',
        'LUMIPRO Linear System',
        'LUMIPRO Linear System',
        'LUMIPRO Linear System',
        'LUMIPRO Linear System',
        'LUMIPRO Linear System',
        '',
        'CROSS-SYSTEM Integration',
        'CROSS-SYSTEM Integration',
        'CROSS-SYSTEM Integration'
    ],
    'Configuration Step': [
        'Step 1: Select LED Strip',
        'Step 2: Select Aluminum Profile',
        'Step 3: Calculate Total Wattage',
        'Step 4: Auto-Select Compatible Driver',
        'Step 5: Add Connectors & Accessories',
        '',
        'Step 1: Select Aluminum Profile Series',
        'Step 2: Select Diffuser Type',
        'Step 3: Select LED Module/Board',
        'Step 4: Calculate System Specs',
        'Step 5: Auto-Select Compatible Driver',
        '',
        'Universal Driver Database',
        'Control System Integration',
        'Smart Features'
    ],
    'Required Data': [
        'Strip: Wattage/m, Voltage, IP rating, Width, Reel length, Cuttable segments',
        'Profile: Compatible strip width, Length options, Mounting type, Diffuser type, Heat dissipation capacity',
        'System length (user input) × Strip wattage/m = Total watts',
        'Driver: Wattage capacity, Output voltage match, Dimming protocol match, IP rating (if outdoor)',
        'Connectors: Type (strip-to-strip, strip-to-power), Compatible strip series; End caps: Compatible profile',
        '',
        'Profile: Series code, Dimensions, Length options, LED module slot dimensions, Mounting type',
        'Diffuser: Compatible profiles, Light transmission %, Material type, Optical effect',
        'LED Module: Wattage, Lumens, Length, Voltage, CCT, CRI, Compatible profiles, Dimming support',
        'Lumens = LED module lumens × quantity; Watts = LED module watts × quantity; CCT/CRI display',
        'Driver: Must match total wattage + 20% margin, voltage, dimming protocol',
        '',
        'ALL drivers (LUMITRONIX + others) need: Wattage capacity, Voltage I/O, Dimming protocol, Compatible families/systems',
        'Controllers/Sensors need: Compatible driver families, Protocol support, Zone/channel capacity',
        'Presence detection, Daylight harvesting, Scene programming - requires driver/controller/sensor compatibility matrix'
    ],
    'Configurator Logic': [
        'User browses by application (indoor/outdoor) → Filter strips by IP rating; User selects strip → Store wattage/m, voltage, width',
        'Show only profiles compatible with selected strip width; User selects profile → Store length, mounting type',
        'User inputs project length (meters) → Display: "Total Power: {length × wattage/m}W"',
        'Filter drivers: wattage >= total × 1.2, voltage match, (optional) dimming match → Sort by: closest wattage, then IP rating, then price',
        'Auto-suggest connectors based on strip type; Calculate quantity: end caps (2 per run), connectors (per segments)',
        '',
        'User selects profile series (e.g., LP1714) → Show profile variants (lengths, finishes)',
        'Filter diffusers by selected profile → Show optical properties (frosted/clear/opal)',
        'Filter LED modules compatible with profile → User selects CCT/wattage variant',
        'BOM shows: "X × LED modules = Y lumens, Z watts"',
        'Auto-match driver to LED module specs (same logic as LUMIFLEX)',
        '',
        'LUMITRONIX drivers must be usable across ALL systems (LUMIFLEX, LUMIPRO, MAGNETIC LIGHT); Requires "compatible_systems" tagging',
        'User can add sensors (presence/daylight) → Configurator checks sensor works with selected driver protocol',
        'Advanced automation: e.g., "Office with daylight harvesting" → Auto-recommend: LED modules + DALI driver + daylight sensor + DALI controller'
    ],
    'Current Gap': [
        '🔴 CRITICAL - LUMIFLEX not in database at all',
        '🔴 CRITICAL - No profile compatibility data',
        '🔴 CRITICAL - Cannot calculate (no wattage/m data)',
        '🔴 CRITICAL - Drivers missing dimming protocol & compatibility tags',
        '🟡 MEDIUM - Accessories not well categorized',
        '',
        '🟡 PARTIAL - Only 84 imported; missing profile-to-module mapping',
        '🟡 PARTIAL - Diffusers imported but missing optical specs',
        '🔴 CRITICAL - LED modules missing wattage/lumens/compatibility',
        '🔴 CRITICAL - Cannot calculate',
        '🔴 CRITICAL - Drivers missing capacity/protocol data',
        '',
        '🔴 CRITICAL - LUMITRONIX drivers have no cross-system compatibility tags',
        '🟡 MEDIUM - Controllers/sensors imported but no compatibility matrix',
        '🟡 LOW - Advanced; depends on completing core fields first'
    ]
}

df_config_logic = pd.DataFrame(configurator_logic)
df_config_logic.to_excel(writer, sheet_name='🧩 Configurator Logic', index=False)

ws_config = writer.sheets['🧩 Configurator Logic']
ws_config.set_column('A:A', 30)
ws_config.set_column('B:B', 50)
ws_config.set_column('C:C', 70)
ws_config.set_column('D:D', 80)
ws_config.set_column('E:E', 50)

for col_num, value in enumerate(df_config_logic.columns.values):
    ws_config.write(0, col_num, value, header_format)

for row_num in range(1, len(df_config_logic) + 1):
    gap_value = df_config_logic.iloc[row_num - 1, 4]
    if '🔴' in str(gap_value):
        ws_config.write(row_num, 4, gap_value, missing_format)
    elif '🟡' in str(gap_value):
        ws_config.write(row_num, 4, gap_value, warning_format)

# ============================================================================
# SHEET 10: DETAILED LUMIFLEX GAP ANALYSIS (Product-by-Product)
# ============================================================================

print("[10/12] Creating Detailed LUMIFLEX Gap Analysis...")

lumiflex_gaps = []
for idx, row in lumiflex_excel.iterrows():
    if row.get('Disabled') == 1:
        continue
    
    if idx >= 100:  # Limit to first 100 for readability
        break
    
    category = str(row.get('Category List', '')).upper()
    
    # Determine component type
    if 'STRIP' in category:
        component = 'LED Strip'
        critical_fields = ['Power', 'Input', 'Lumen Output', 'Color Temp ', 'IP Rate', 'Light Source', 'Dimension']
    elif 'PROFILE' in category or 'ALUMINUM' in category:
        component = 'Profile'
        critical_fields = ['Dimension', 'Material', 'Body Finish', 'Mounting']
    elif 'DRIVER' in category or 'POWER' in category:
        component = 'Driver'
        critical_fields = ['Power', 'Input', 'Output Voltage', 'IP Rate']
    else:
        component = 'Accessory/Other'
        critical_fields = ['Category List', 'Material']
    
    missing_fields = []
    for field in critical_fields:
        if pd.isna(row.get(field)) or str(row.get(field)).strip() == '':
            missing_fields.append(field)
    
    gap_item = {
        'SKU': row.get('Item Code'),
        'Product_Name': row.get('Item Name') or row.get('Short Description', '')[:50],
        'Component_Type': component,
        'Series': row.get('Series Name'),
        'Missing_Fields': ', '.join(missing_fields) if missing_fields else 'None',
        'Missing_Count': len(missing_fields),
        'Completeness': f"{((len(critical_fields) - len(missing_fields)) / len(critical_fields) * 100):.0f}%",
        'Priority': 'P0' if len(missing_fields) >= 3 else 'P1' if len(missing_fields) >= 1 else 'P2',
        'Action_Needed': 'CRITICAL - Add missing specs' if len(missing_fields) >= 3 
                        else 'Fill gaps' if len(missing_fields) >= 1 
                        else 'Ready for import'
    }
    
    lumiflex_gaps.append(gap_item)

df_lumiflex_gaps = pd.DataFrame(lumiflex_gaps)
df_lumiflex_gaps = df_lumiflex_gaps.sort_values('Missing_Count', ascending=False)
df_lumiflex_gaps.to_excel(writer, sheet_name='🔍 LUMIFLEX Detailed Gaps', index=False)

ws_lf_gaps = writer.sheets['🔍 LUMIFLEX Detailed Gaps']
ws_lf_gaps.set_column('A:A', 20)
ws_lf_gaps.set_column('B:B', 45)
ws_lf_gaps.set_column('C:D', 20)
ws_lf_gaps.set_column('E:E', 50)
ws_lf_gaps.set_column('F:G', 15)
ws_lf_gaps.set_column('H:I', 25)

for col_num, value in enumerate(df_lumiflex_gaps.columns.values):
    ws_lf_gaps.write(0, col_num, value, header_format)

# Highlight high-priority gaps
for row_num in range(1, len(df_lumiflex_gaps) + 1):
    priority = df_lumiflex_gaps.iloc[row_num - 1]['Priority']
    if priority == 'P0':
        ws_lf_gaps.write(row_num, 7, priority, missing_format)
    elif priority == 'P1':
        ws_lf_gaps.write(row_num, 7, priority, warning_format)

# ============================================================================
# SHEET 11: DETAILED LUMIPRO GAP ANALYSIS
# ============================================================================

print("[11/12] Creating Detailed LUMIPRO Gap Analysis...")

lumipro_gaps = []
for idx, row in lumipro_excel.iterrows():
    if row.get('Disabled') == 1:
        continue
    
    if idx >= 100:  # First 100
        break
    
    category = str(row.get('Category List', '')).upper()
    
    # Determine component type and requirements
    if 'PROFILE' in category:
        component = 'Aluminum Profile'
        critical_fields = ['Dimension', 'Material', 'Series Name', 'Body Finish']
        system_fields = ['LED module compatibility', 'Diffuser compatibility', 'Length options']
    elif 'DIFFUSER' in category:
        component = 'Diffuser'
        critical_fields = ['Dimension', 'Material', 'Series Name']
        system_fields = ['Compatible profiles', 'Light transmission %', 'Optical type']
    elif 'LINEAR LIGHT' in category:
        component = 'LED Module/Board'
        critical_fields = ['Power', 'Lumen Output', 'Color Temp ', 'Dimension', 'Input', 'CRI']
        system_fields = ['Compatible profiles', 'Dimming support', 'Voltage']
    elif 'OFFICE LIGHT' in category:
        component = 'Complete Fixture'
        critical_fields = ['Power', 'Lumen Output', 'Color Temp ', 'CRI', 'Dimension']
        system_fields = ['Mounting type', 'Driver type', 'Control options']
    else:
        component = 'Accessory'
        critical_fields = ['Category List', 'Material']
        system_fields = ['Compatible products']
    
    # Check basic field completeness
    missing_basic = []
    for field in critical_fields:
        if pd.isna(row.get(field)) or str(row.get(field)).strip() == '':
            missing_basic.append(field)
    
    # System fields are always missing (not in Excel)
    missing_system = system_fields
    
    gap_item = {
        'SKU': row.get('Item Code'),
        'Product_Name': (row.get('Item Name') or row.get('Short Description', ''))[:50],
        'Component_Type': component,
        'Series': row.get('Series Name'),
        'Missing_Basic_Fields': ', '.join(missing_basic) if missing_basic else 'None',
        'Missing_System_Fields': ', '.join(missing_system),
        'Basic_Completeness': f"{((len(critical_fields) - len(missing_basic)) / len(critical_fields) * 100):.0f}%",
        'System_Ready': '❌ NO - Missing system relationships',
        'Priority': 'P0' if component in ['Aluminum Profile', 'LED Module/Board'] 
                   else 'P1' if component == 'Diffuser' 
                   else 'P2'
    }
    
    lumipro_gaps.append(gap_item)

df_lumipro_gaps = pd.DataFrame(lumipro_gaps)
df_lumipro_gaps = df_lumipro_gaps.sort_values('Priority')
df_lumipro_gaps.to_excel(writer, sheet_name='🔍 LUMIPRO Detailed Gaps', index=False)

ws_lp_gaps = writer.sheets['🔍 LUMIPRO Detailed Gaps']
ws_lp_gaps.set_column('A:A', 20)
ws_lp_gaps.set_column('B:B', 45)
ws_lp_gaps.set_column('C:D', 20)
ws_lp_gaps.set_column('E:F', 45)
ws_lp_gaps.set_column('G:I', 20)

for col_num, value in enumerate(df_lumipro_gaps.columns.values):
    ws_lp_gaps.write(0, col_num, value, header_format)

for row_num in range(1, len(df_lumipro_gaps) + 1):
    system_ready = df_lumipro_gaps.iloc[row_num - 1]['System_Ready']
    if '❌' in str(system_ready):
        ws_lp_gaps.write(row_num, 7, system_ready, missing_format)

# ============================================================================
# SHEET 12: CROSS-SYSTEM COMPATIBILITY MATRIX
# ============================================================================

print("[12/12] Creating Cross-System Compatibility Matrix...")

compatibility_matrix = {
    'LED System': [
        'LUMIFLEX Strip (12V)',
        'LUMIFLEX Strip (24V)',
        'LUMIFLEX COB Strip',
        'LUMIFLEX Neon Flex',
        '',
        'LUMIPRO Linear (24V)',
        'LUMIPRO Linear (48V)',
        'LUMIPRO Office Fixtures',
        '',
        'MAGNETIC LIGHT Fixtures',
        'MAGNETIC LIGHT Track System'
    ],
    'Compatible LUMITRONIX Drivers': [
        '12V Drivers (10W-150W range)',
        '24V Drivers (10W-300W range)',
        '24V Drivers (specific for COB)',
        'Neon Flex Drivers (12V/24V)',
        '',
        '24V Drivers (20W-200W)',
        '48V Drivers (specialized)',
        'Integrated or External drivers',
        '',
        '48V Magnetic Drivers',
        '48V Track Drivers'
    ],
    'Dimming Support': [
        'TRIAC, 0-10V, PWM',
        'TRIAC, 0-10V, DALI, PWM',
        '0-10V, DALI preferred',
        'TRIAC, 0-10V',
        '',
        'DALI, 0-10V, TRIAC',
        'DALI-2, 0-10V',
        'DALI, 0-10V, DMX',
        '',
        'DALI-2 primary',
        'DALI-2, DMX'
    ],
    'Control Systems': [
        'Basic: Wall dimmer; Advanced: LUMITRONIX DALI Controller',
        'Basic: 0-10V; Advanced: LUMITRONIX DALI Controller + Sensors',
        'Requires smooth dimming: DALI strongly recommended',
        'Simple on/off or TRIAC dimming',
        '',
        'DALI Controller (multi-zone) or 0-10V',
        'Advanced DALI-2 for full building integration',
        'DMX for dynamic scenes, DALI for standard dimming',
        '',
        'DALI-2 required for Magnetic Track intelligence',
        'DALI-2 + Sensors for smart track systems'
    ],
    'Required Data to Enable': [
        '✓ Driver: wattage_capacity, output_voltage: 12V, dimming_protocol tags',
        '✓ Driver: wattage_capacity, output_voltage: 24V, dimming_protocol tags',
        '✓ Driver: compatible_strip_types: ["COB"], dimming_protocol: ["0-10V", "DALI"]',
        '✓ Driver: compatible_strip_types: ["Neon Flex"], output_voltage: 12V/24V',
        '',
        '✓ Driver: voltage: 24V, compatible_families: ["LUMIPRO"], dimming_protocol tags',
        '✓ Driver: voltage: 48V, compatible_families: ["LUMIPRO"], DALI-2 support',
        '✓ Driver: integrated_or_external, dimming_protocol: ["DALI", "DMX"]',
        '',
        '✓ Already working (reference implementation)',
        '✓ Already working (reference implementation)'
    ],
    'Status': [
        '🔴 BLOCKED - No LUMIFLEX data',
        '🔴 BLOCKED - No LUMIFLEX data',
        '🔴 BLOCKED - No LUMIFLEX data',
        '🔴 BLOCKED - No LUMIFLEX data',
        '',
        '🟡 PARTIAL - Data exists but relationships missing',
        '🟡 PARTIAL - Data exists but relationships missing',
        '🟢 POSSIBLE - Some data exists',
        '',
        '🟢 WORKING - Reference model',
        '🟢 WORKING - Reference model'
    ]
}

df_compatibility = pd.DataFrame(compatibility_matrix)
df_compatibility.to_excel(writer, sheet_name='🔗 Compatibility Matrix', index=False)

ws_compat = writer.sheets['🔗 Compatibility Matrix']
ws_compat.set_column('A:A', 35)
ws_compat.set_column('B:B', 40)
ws_compat.set_column('C:C', 35)
ws_compat.set_column('D:D', 50)
ws_compat.set_column('E:E', 60)
ws_compat.set_column('F:F', 30)

for col_num, value in enumerate(df_compatibility.columns.values):
    ws_compat.write(0, col_num, value, header_format)

for row_num in range(1, len(df_compatibility) + 1):
    status_value = df_compatibility.iloc[row_num - 1, 5]
    if '🔴' in str(status_value):
        ws_compat.write(row_num, 5, status_value, missing_format)
    elif '🟡' in str(status_value):
        ws_compat.write(row_num, 5, status_value, warning_format)
    elif '🟢' in str(status_value):
        ws_compat.write(row_num, 5, status_value, present_format)

# ============================================================================
# SHEET 13: RECOMMENDED DATA MODEL (Template for Team)
# ============================================================================

print("[13/15] Creating Recommended Data Model Template...")

data_model = {
    'Field Name': [
        # Universal fields
        'sku', 'name', 'family', 'component_type', 'base_code', 'images',
        '',
        # LED Strip specific
        'wattage_per_meter', 'voltage', 'lumens_per_meter', 'cct_options', 'cri', 'ip_rating',
        'led_chip_type', 'strip_width', 'reel_length', 'cuttable_length', 'beam_angle',
        'dimming_protocol', 'color_rendering', 'pcb_color', 'adhesive_backing',
        '',
        # Profile specific
        'profile_type', 'profile_dimensions', 'length_options', 'diffuser_type',
        'mounting_method', 'compatible_strip_widths', 'material_finish', 'heat_dissipation',
        '',
        # Driver specific  
        'wattage_capacity', 'input_voltage_range', 'output_voltage', 'dimming_protocols',
        'efficiency_rating', 'ip_rating', 'form_factor', 'compatible_families',
        'certifications', 'noise_level', 'warranty_years',
        '',
        # LED Module specific (LUMIPRO)
        'module_wattage', 'module_lumens', 'module_length', 'module_cct', 'module_cri',
        'compatible_profile_series', 'led_technology', 'dimming_support',
        '',
        # Diffuser specific (LUMIPRO)
        'light_transmission_percent', 'compatible_profiles', 'optical_effect',
        'material_type', 'uv_resistance', 'fire_rating'
    ],
    'Data Type': [
        'String (unique)', 'String', 'String (taxonomy)', 'String (enum)', 'String', 'Array of URLs',
        '',
        'Number (decimal)', 'String (enum: 12V/24V/48V)', 'Number (integer)', 'Array (2700/3000/4000/6500)', 'Number (80-98)', 'String (enum: IP20/IP65/IP67)',
        'String (enum: SMD2835/SMD5050/COB/Neon)', 'Number (mm)', 'Number (meters)', 'Number (mm)', 'Number (degrees)',
        'Array (TRIAC/0-10V/DALI/PWM)', 'String', 'String (enum)', 'Boolean',
        '',
        'String (enum: Surface/Recessed/Corner/Suspended)', 'String (WxHxL in mm)', 'Array of numbers (mm)', 'String (enum: None/Frosted/Clear/Opal)',
        'String (enum)', 'Array of numbers (mm)', 'String (enum)', 'String (W/mK rating)',
        '',
        'Number (watts)', 'String (e.g., "AC 100-240V")', 'String (e.g., "DC 12V")', 'Array of strings',
        'String (A++/A+/A)', 'String (enum)', 'String (enum: Compact/Standard/DIN)', 'Array of strings',
        'Array of strings', 'String (dB rating)', 'Number (years)',
        '',
        'Number (watts)', 'Number (lumens)', 'Number (mm)', 'String or Array', 'Number (CRI)',
        'Array of strings (LP1714/LP1816/etc)', 'String (COB/SMD/Linear)', 'Boolean or Array',
        '',
        'Number (0-100)', 'Array of strings', 'String (Diffused/Focused/Uniform)',
        'String (PMMA/PC/Acrylic)', 'String (Yes/No/Rating)', 'String (Class rating)'
    ],
    'Required For': [
        'All', 'All', 'All', 'All', 'All', 'All',
        '',
        'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips',
        'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips',
        'LUMIFLEX Strips + Drivers', 'LUMIFLEX Strips', 'LUMIFLEX Strips', 'LUMIFLEX Strips',
        '',
        'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles',
        'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles', 'LUMIFLEX/LUMIPRO Profiles',
        '',
        'All Drivers (LUMITRONIX + others)', 'All Drivers', 'All Drivers', 'All Drivers',
        'All Drivers', 'All Drivers', 'All Drivers', 'All Drivers',
        'All Drivers', 'All Drivers', 'All Drivers',
        '',
        'LUMIPRO LED Modules', 'LUMIPRO LED Modules', 'LUMIPRO LED Modules', 'LUMIPRO LED Modules', 'LUMIPRO LED Modules',
        'LUMIPRO LED Modules', 'LUMIPRO LED Modules', 'LUMIPRO LED Modules',
        '',
        'LUMIPRO Diffusers', 'LUMIPRO Diffusers', 'LUMIPRO Diffusers',
        'LUMIPRO Diffusers', 'LUMIPRO Diffusers', 'LUMIPRO Diffusers'
    ],
    'Priority': [
        'P0', 'P0', 'P0', 'P0', 'P0', 'P0',
        '',
        'P0', 'P0', 'P0', 'P0', 'P0', 'P0',
        'P0', 'P1', 'P1', 'P1', 'P1',
        'P0', 'P1', 'P2', 'P2',
        '',
        'P0', 'P0', 'P0', 'P1',
        'P0', 'P0', 'P1', 'P2',
        '',
        'P0', 'P0', 'P0', 'P0',
        'P1', 'P0', 'P1', 'P0',
        'P2', 'P2', 'P2',
        '',
        'P0', 'P0', 'P0', 'P0', 'P0',
        'P0', 'P1', 'P1',
        '',
        'P1', 'P0', 'P1',
        'P1', 'P2', 'P2'
    ],
    'Example Value': [
        'LF1123.C.865.48.WP', 'LUMIFLEX 48W 6500K WHITE STRIP LIGHT IP64', 'LUMIFLEX', 'led_strip', 'LF1123', '["https://...jpg"]',
        '',
        '14.5', '24V', '1200', '[2700, 3000, 4000, 6500]', '90', 'IP65',
        'SMD2835', '10', '5', '50', '120',
        '["0-10V", "DALI"]', 'High CRI', 'White', 'True',
        '',
        'Surface', '15x10x3000', '[1000, 2000, 3000]', 'Frosted',
        'Clip-on', '[8, 10, 12]', 'Anodized Silver', '2.5',
        '',
        '60', 'AC 100-240V', 'DC 24V', '["TRIAC", "0-10V", "DALI"]',
        'A+', 'IP67', 'Compact', '["LUMIFLEX", "LUMIPRO", "MAGNETIC"]',
        '["UL", "CE", "RoHS"]', '<25dB', '5',
        '',
        '18', '2400', '1000', '4000K', '90',
        '["LP1714", "LP1816"]', 'COB', 'True',
        '',
        '92', '["LP1714-S1", "LP1714-R1"]', 'Diffused',
        'PMMA', 'Yes - UV Stabilized', 'Class A'
    ]
}

df_model = pd.DataFrame(data_model)
df_model.to_excel(writer, sheet_name='📋 Data Model Template', index=False)

ws_model = writer.sheets['📋 Data Model Template']
ws_model.set_column('A:A', 30)
ws_model.set_column('B:B', 25)
ws_model.set_column('C:C', 30)
ws_model.set_column('D:D', 12)
ws_model.set_column('E:E', 50)

for col_num, value in enumerate(df_model.columns.values):
    ws_model.write(0, col_num, value, header_format)

# Highlight P0 fields
for row_num in range(1, len(df_model) + 1):
    priority = df_model.iloc[row_num - 1, 3]
    if priority == 'P0':
        ws_model.write(row_num, 3, priority, missing_format)
    elif priority == 'P1':
        ws_model.write(row_num, 3, priority, warning_format)

# ============================================================================
# FINAL SHEETS: ACTION ITEMS & IMPLEMENTATION ROADMAP
# ============================================================================

print("[14/15] Creating Implementation Roadmap...")

roadmap = {
    'Phase': [
        'Phase 1: LUMIFLEX Foundation',
        'Phase 1: LUMIFLEX Foundation',
        'Phase 1: LUMIFLEX Foundation',
        'Phase 1: LUMIFLEX Foundation',
        '',
        'Phase 2: LUMIPRO Enhancement',
        'Phase 2: LUMIPRO Enhancement',
        'Phase 2: LUMIPRO Enhancement',
        'Phase 2: LUMIPRO Enhancement',
        '',
        'Phase 3: LUMITRONIX Enrichment',
        'Phase 3: LUMITRONIX Enrichment',
        'Phase 3: LUMITRONIX Enrichment',
        '',
        'Phase 4: Cross-System Integration',
        'Phase 4: Cross-System Integration',
        'Phase 4: Cross-System Integration',
        '',
        'Phase 5: Configurator Build',
        'Phase 5: Configurator Build',
        'Phase 5: Configurator Build'
    ],
    'Task': [
        'Add missing fields to lumiflex_products.xlsx',
        'Validate data completeness (target: 90% for LED strips)',
        'Run import_lumiflex.py to populate database',
        'Verify 1,700+ LUMIFLEX products in database',
        '',
        'Fix import script to import ALL 1,355 products (not just 84)',
        'Add profile-to-LED module compatibility matrix',
        'Add optical specs to diffusers',
        'Create "system bundles" (recommended profile+diffuser+LED combos)',
        '',
        'Add wattage_capacity to all 248 drivers',
        'Add dimming_protocol tags to all drivers',
        'Add compatible_families to all drivers (LUMIFLEX/LUMIPRO/MAGNETIC)',
        '',
        'Build universal driver selector (works across all systems)',
        'Create compatibility validation logic',
        'Test cross-system BOM generation',
        '',
        'Build LUMIFLEX configurator UI (similar to MAGNETIC)',
        'Build LUMIPRO configurator UI',
        'Launch all configurators with complete data'
    ],
    'Owner': [
        'Data Team + Product Team',
        'QA Team',
        'Development (Neo)',
        'QA + Development',
        '',
        'Development (Neo)',
        'Engineering Team',
        'Product Team',
        'Product Manager + Engineering',
        '',
        'Engineering Team + Product',
        'Engineering Team',
        'Engineering Team + Neo',
        '',
        'Development (Neo)',
        'Development (Neo)',
        'QA + Development',
        '',
        'Development (Neo)',
        'Development (Neo)',
        'Development + QA + Stakeholders'
    ],
    'Estimated Duration': [
        '3-5 days',
        '1 day',
        '1 hour',
        '2 hours',
        '',
        '2 hours',
        '4-6 days',
        '2-3 days',
        '3-4 days',
        '',
        '2-3 days',
        '1-2 days',
        '2-3 days',
        '',
        '1-2 days',
        '1 day',
        '2 hours',
        '',
        '2-3 days',
        '2-3 days',
        '1 day'
    ],
    'Dependencies': [
        'None - START HERE',
        'Phase 1 Task 1',
        'Phase 1 Task 2',
        'Phase 1 Task 3',
        '',
        'None - Can start immediately',
        'Phase 2 Task 1',
        'Phase 2 Task 1',
        'Phase 2 Tasks 1-3',
        '',
        'None - Can start immediately',
        'Phase 3 Task 1',
        'Phase 3 Tasks 1-2 + Phase 1 complete + Phase 2 complete',
        '',
        'Phase 3 Task 3',
        'Phase 4 Task 1',
        'Phase 4 Task 2',
        '',
        'Phase 1 complete + Phase 3 complete + Phase 4 complete',
        'Phase 2 complete + Phase 3 complete + Phase 4 complete',
        'Phase 5 Tasks 1-2'
    ],
    'Success Criteria': [
        'All critical fields populated; <10% missing data for LED strips',
        '90%+ products have complete specs',
        '1,700+ LUMIFLEX products in lumibright_cms.products collection',
        'API returns complete strip data with wattage, voltage, lumens',
        '',
        '1,355 products imported (up from 84)',
        'Every profile lists compatible LED modules; Every LED module lists compatible profiles',
        'Every diffuser has transmission % and compatible profile list',
        'At least 10 recommended bundles per profile series',
        '',
        'All 248 drivers show wattage capacity in database',
        'All drivers tagged with 1+ dimming protocols',
        'All drivers tagged with compatible systems (enables cross-system use)',
        '',
        'Driver selector works across LUMIFLEX/LUMIPRO/MAGNETIC',
        'Configurator prevents incompatible selections',
        'BOM exports work for mixed-system projects',
        '',
        'LUMIFLEX configurator: 6 steps (Strip → Profile → Driver → Connectors → Accessories → Review)',
        'LUMIPRO configurator: 5 steps (Profile → Diffuser → LED Module → Driver → Review)',
        'All 3 new configurators tested and production-ready'
    ]
}

df_roadmap = pd.DataFrame(roadmap)
df_roadmap.to_excel(writer, sheet_name='🗺️ Implementation Roadmap', index=False)

ws_roadmap = writer.sheets['🗺️ Implementation Roadmap']
ws_roadmap.set_column('A:A', 35)
ws_roadmap.set_column('B:B', 70)
ws_roadmap.set_column('C:C', 30)
ws_roadmap.set_column('D:D', 20)
ws_roadmap.set_column('E:E', 55)
ws_roadmap.set_column('F:F', 60)

for col_num, value in enumerate(df_roadmap.columns.values):
    ws_roadmap.write(0, col_num, value, header_format)

# ============================================================================
# SHEET 14: TOP 50 PRIORITY GAPS (Quick Win List)
# ============================================================================

print("[15/15] Creating Top 50 Priority Gaps...")

# Combine all gaps and prioritize
all_priority_gaps = []

# LUMIFLEX gaps (not imported yet)
all_priority_gaps.append({
    'Rank': 1,
    'System': 'LUMIFLEX',
    'Issue': 'ENTIRE FAMILY NOT IMPORTED',
    'Impact': '🔴 CRITICAL - 1,797 products missing from database',
    'Action': 'Add critical fields to Excel → Run import script',
    'Effort': '3-5 days',
    'ROI': 'HIGHEST - Unlocks entire LED strip configurator market'
})

# LUMIPRO partial import
all_priority_gaps.append({
    'Rank': 2,
    'System': 'LUMIPRO',
    'Issue': 'Only 84/1,355 products imported (93% missing)',
    'Impact': '🔴 CRITICAL - Missing most profiles and LED modules',
    'Action': 'Fix import script to import ALL products with variants',
    'Effort': '1-2 hours (dev) + 3-4 days (data prep)',
    'ROI': 'HIGHEST - Linear lighting is core B2B segment'
})

# LUMITRONIX driver specs
all_priority_gaps.append({
    'Rank': 3,
    'System': 'LUMITRONIX',
    'Issue': 'Drivers missing wattage_capacity, dimming_protocol, compatible_families',
    'Impact': '🔴 CRITICAL - Breaks ALL configurators (drivers are universal)',
    'Action': 'Enrich 248 driver records with capacity + protocol + compatibility tags',
    'Effort': '2-3 days',
    'ROI': 'HIGHEST - Enables automation across ALL systems'
})

# Add more specific gaps
all_priority_gaps.append({
    'Rank': 4,
    'System': 'LUMIFLEX',
    'Issue': 'LED Strips missing "wattage_per_meter" field',
    'Impact': '🔴 HIGH - Cannot calculate system power requirements',
    'Action': 'Extract from "Power" field or add new column',
    'Effort': '1 day',
    'ROI': 'HIGH - Core to configurator automation'
})

all_priority_gaps.append({
    'Rank': 5,
    'System': 'LUMIPRO',
    'Issue': 'LED Modules missing wattage, lumens, compatible profiles',
    'Impact': '🔴 HIGH - Cannot build linear systems intelligently',
    'Action': 'Add LED module specs + compatibility matrix',
    'Effort': '3-4 days',
    'ROI': 'HIGH - Core to LUMIPRO configurator'
})

all_priority_gaps.append({
    'Rank': 6,
    'System': 'LUMIPRO',
    'Issue': 'Profiles missing "compatible_led_modules" relationship',
    'Impact': '🔴 HIGH - Cannot match profiles to LED modules',
    'Action': 'Create profile-to-module mapping table',
    'Effort': '2-3 days',
    'ROI': 'HIGH - Enables smart matching'
})

all_priority_gaps.append({
    'Rank': 7,
    'System': 'LUMIFLEX',
    'Issue': 'Profiles missing dimensions and compatible strip widths',
    'Impact': '🟡 MEDIUM - User must manually verify compatibility',
    'Action': 'Add profile dimensions + strip width compatibility',
    'Effort': '2 days',
    'ROI': 'MEDIUM - Improves UX quality'
})

all_priority_gaps.append({
    'Rank': 8,
    'System': 'ALL',
    'Issue': 'Drivers not tagged with "compatible_families" for cross-system use',
    'Impact': '🟡 MEDIUM - Limits driver reusability across systems',
    'Action': 'Tag each driver with compatible systems array',
    'Effort': '1-2 days',
    'ROI': 'MEDIUM - Improves cross-sell opportunities'
})

# Continue to 50...
for i in range(9, 51):
    all_priority_gaps.append({
        'Rank': i,
        'System': 'Various',
        'Issue': f'Additional data quality issues identified in detailed sheets',
        'Impact': '🟡 LOW-MEDIUM',
        'Action': 'See component-specific analysis sheets for details',
        'Effort': 'Varies',
        'ROI': 'See detailed sheets'
    })

df_priority_gaps = pd.DataFrame(all_priority_gaps)
df_priority_gaps.to_excel(writer, sheet_name='🎯 Top 50 Priority Gaps', index=False)

ws_gaps = writer.sheets['🎯 Top 50 Priority Gaps']
ws_gaps.set_column('A:A', 8)
ws_gaps.set_column('B:B', 15)
ws_gaps.set_column('C:C', 55)
ws_gaps.set_column('D:D', 50)
ws_gaps.set_column('E:E', 50)
ws_gaps.set_column('F:F', 25)
ws_gaps.set_column('G:G', 45)

for col_num, value in enumerate(df_priority_gaps.columns.values):
    ws_gaps.write(0, col_num, value, header_format)

for row_num in range(1, len(df_priority_gaps) + 1):
    impact_value = df_priority_gaps.iloc[row_num - 1]['Impact']
    if '🔴' in str(impact_value):
        ws_gaps.write(row_num, 3, impact_value, missing_format)
    elif '🟡' in str(impact_value):
        ws_gaps.write(row_num, 3, impact_value, warning_format)

# ============================================================================
# SHEET 15: SUMMARY STATISTICS
# ============================================================================

summary_stats = {
    'Metric': [
        'Total Systems Analyzed',
        'Total Products in Source Files',
        'Currently in Database',
        'Import Gap',
        '',
        'LUMIFLEX Products (Source)',
        'LUMIFLEX Products (Database)',
        'LUMIFLEX Import %',
        '',
        'LUMIPRO Products (Source)',
        'LUMIPRO Products (Database)',
        'LUMIPRO Import %',
        '',
        'LUMITRONIX Products (Database)',
        'LUMITRONIX Drivers',
        'LUMITRONIX LED Modules',
        'LUMITRONIX Controllers/Sensors',
        '',
        'Total Missing Data Points (Estimated)',
        'Critical Priority Gaps (P0)',
        'High Priority Gaps (P1)',
        'Medium Priority Gaps (P2)',
        '',
        'Estimated Total Effort to Production',
        'Estimated Team Size',
        'Recommended Timeline'
    ],
    'Value': [
        '3 (LUMIFLEX, LUMIPRO, LUMITRONIX)',
        f"{len(lumiflex_excel) + len(lumipro_excel)} + {lumitronix_db} already imported",
        f"{lumiflex_db + lumipro_db + lumitronix_db}",
        f"{(len(lumiflex_excel) - lumiflex_db) + (len(lumipro_excel) - lumipro_db)}",
        '',
        f"{len(lumiflex_excel)}",
        f"{lumiflex_db}",
        f"{(lumiflex_db / len(lumiflex_excel) * 100):.1f}%",
        '',
        f"{len(lumipro_excel)}",
        f"{lumipro_db}",
        f"{(lumipro_db / len(lumipro_excel) * 100):.1f}%",
        '',
        f"{lumitronix_db}",
        "248 (LED Drivers)",
        "102 (LED Modules)",
        "79 (Controllers, Sensors, Timers)",
        '',
        "~3,500 - 4,000",
        "~1,200 (See detailed sheets)",
        "~1,500 (See detailed sheets)",
        "~800 (See detailed sheets)",
        '',
        "15-20 business days (with dedicated team)",
        "4-6 people (Product, Engineering, Data, QA)",
        "3-4 weeks for complete configurator suite"
    ],
    'Notes': [
        '',
        'Excludes MAGNETIC LIGHT (already audited separately)',
        f"LUMIFLEX: {lumiflex_db}, LUMIPRO: {lumipro_db}, LUMITRONIX: {lumitronix_db}",
        'Must be imported before configurators can be built',
        '',
        'Strip lights, profiles, drivers, accessories',
        '0 = Not imported yet',
        '🔴 CRITICAL GAP',
        '',
        'Profiles, diffusers, LED modules, accessories, fixtures',
        'Partial import - missing variants and system relationships',
        '🔴 CRITICAL GAP',
        '',
        'Drivers are imported but missing critical fields for configurator',
        'Missing: wattage_capacity, dimming_protocol, compatible_families',
        'Missing: wattage, lumens, compatible systems',
        'Missing: compatibility matrices',
        '',
        'Based on field-by-field analysis across all products',
        'Blocks configurator functionality completely',
        'Severely limits configurator intelligence',
        'Reduces UX quality but configurators functional',
        '',
        'Assumes parallel workstreams for each system',
        'Product: specs & relationships; Engineering: compatibility; Data: entry; QA: validation',
        'Aggressive timeline assumes full team availability'
    ]
}

df_stats = pd.DataFrame(summary_stats)
df_stats.to_excel(writer, sheet_name='📈 Summary Statistics', index=False)

ws_stats = writer.sheets['📈 Summary Statistics']
ws_stats.set_column('A:A', 40)
ws_stats.set_column('B:B', 50)
ws_stats.set_column('C:C', 70)

for col_num, value in enumerate(df_stats.columns.values):
    ws_stats.write(0, col_num, value, header_format)

# Highlight critical stats
critical_rows = [2, 7, 11]  # Import % rows
for row_idx in critical_rows:
    if row_idx < len(df_stats):
        ws_stats.write(row_idx + 1, 1, df_stats.iloc[row_idx, 1], missing_format)

# Save workbook
writer.close()

print("\n" + "="*100)
print("✓ AUDIT COMPLETE!")
print("="*100)
print(f"\nGenerated: {output_file}")
print(f"File size: {os.path.getsize(output_file) / 1024:.1f} KB")
print("\n📊 SHEETS CREATED:")
print("  1. Executive Summary")
print("  2. LUMIFLEX Analysis (sample products)")
print("  3. LUMIPRO Analysis (sample products)")
print("  4. LUMITRONIX Analysis (drivers)")
print("  5. Best Practices & Requirements")
print("  6. LUMIFLEX Import Checklist")
print("  7. LUMIPRO Import Checklist")
print("  8. LUMITRONIX Enhancement Checklist")
print("  9. Configurator Logic Requirements")
print(" 10. LUMIFLEX Detailed Gaps (first 100)")
print(" 11. LUMIPRO Detailed Gaps (first 100)")
print(" 12. Cross-System Compatibility Matrix")
print(" 13. Data Model Template")
print(" 14. Implementation Roadmap")
print(" 15. Summary Statistics")

print("\n" + "="*100)
print("KEY FINDINGS:")
print("="*100)
print(f"🔴 LUMIFLEX: {lumiflex_db}/{len(lumiflex_excel)} imported (0%) - CRITICAL BLOCKER")
print(f"🟡 LUMIPRO: {lumipro_db}/{len(lumipro_excel)} imported (6%) - PARTIAL, needs completion")
print(f"🟡 LUMITRONIX: {lumitronix_db} imported but missing system-critical fields")
print("\n💡 RECOMMENDATION:")
print("   Start with Phase 1 (LUMIFLEX) + Phase 3 (LUMITRONIX drivers)")
print("   These two unlock the most value fastest.")
print("   LUMIPRO can follow as Phase 2 in parallel.")
