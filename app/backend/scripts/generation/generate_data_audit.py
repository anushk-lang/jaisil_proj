"""
COMPREHENSIVE MAGNETIC LIGHT DATA AUDIT
Generates detailed Excel report with:
- All 1500+ products organized by family
- All available fields + missing fields marked in RED
- Required fields for configurator functionality
- Driver/Controller logic requirements
- Compatibility matrix
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import re

MONGO_URL = os.environ.get('MONGO_URL')
DB_NAME = 'lumibright_cms'

# REQUIRED FIELDS FOR CONFIGURATOR
REQUIRED_FIELDS = {
    'fixtures': [
        'product_id', 'family', 'base_code', 'name', 'category',
        'wattage', 'lumens', 'cct_options', 'beam_angles', 
        'cri', 'ip_rating', 'dimensions', 'mounting_types',
        'images', 'configurator_options'
    ],
    'tracks': [
        'product_id', 'family', 'base_code', 'name', 'category',
        'length', 'mounting_type', 'color_finish', 'material',
        'compatible_fixtures', 'images'
    ],
    'drivers': [
        'product_id', 'base_code', 'name', 'category',
        'wattage_capacity', 'input_voltage', 'output_voltage',
        'dimming_protocol', 'compatible_families', 'certifications'
    ],
    'connectors': [
        'product_id', 'family', 'base_code', 'name', 'category',
        'connector_type', 'compatible_tracks', 'material', 'images'
    ],
    'accessories': [
        'product_id', 'family', 'base_code', 'name', 'category',
        'accessory_type', 'compatible_fixtures', 'images'
    ]
}

# Color coding
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
HEADER_FILL = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")


async def fetch_all_magnetic_products():
    """Fetch ALL magnetic light products"""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("Fetching all magnetic light products...")
    products = await db.products.find(
        {'category': 'MAGNETIC LIGHT'},
        {'_id': 0}
    ).to_list(length=None)
    
    client.close()
    print(f"✓ Fetched {len(products)} products")
    return products


def categorize_product(product):
    """Determine product component type"""
    product_type = product.get('product_type', 'unknown')
    category = (product.get('category') or '').upper()
    name = (product.get('name') or '').upper()
    
    if product_type == 'luminaire':
        return 'fixtures'
    elif 'TRACK' in category or 'TRACK' in name:
        return 'tracks'
    elif 'CONNECTOR' in name or 'KIT' in name or 'JOINER' in name:
        return 'connectors'
    elif 'ACCESSOR' in category:
        return 'accessories'
    elif 'DRIVER' in category or 'DRIVER' in name:
        return 'drivers'
    else:
        return 'other'


def extract_wattage(product):
    """Try to extract wattage from various fields"""
    # Check direct power field
    if product.get('power'):
        match = re.search(r'(\d+(?:\.\d+)?)\s*W', str(product['power']), re.IGNORECASE)
        if match:
            return float(match.group(1))
    
    # Check name
    if product.get('name'):
        match = re.search(r'(\d+(?:\.\d+)?)\s*W', product['name'], re.IGNORECASE)
        if match:
            return float(match.group(1))
    
    # Check SKUs
    if product.get('skus'):
        for sku in product['skus']:
            if sku.get('wattage'):
                try:
                    return float(str(sku['wattage']).replace('W', ''))
                except:
                    pass
    
    return None


def extract_length(product):
    """Extract track length"""
    name = product.get('name', '')
    match = re.search(r'(\d+(?:\.\d+)?)\s*M(?:TR|ETER)?', name, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return None


def check_field_completeness(product, component_type):
    """Check which required fields are missing"""
    required = REQUIRED_FIELDS.get(component_type, [])
    missing = []
    partial = []
    
    for field in required:
        value = product.get(field)
        
        # Check if missing
        if value is None or value == '' or value == []:
            missing.append(field)
        # Check if partial (arrays with empty/null values)
        elif isinstance(value, list) and all(v is None or v == '' for v in value):
            partial.append(field)
    
    return missing, partial


async def generate_audit_excel():
    """Generate comprehensive audit Excel file"""
    
    print("\n" + "="*80)
    print("LUMIBRIGHT MAGNETIC LIGHT - COMPREHENSIVE DATA AUDIT")
    print("="*80 + "\n")
    
    # Fetch data
    products = await fetch_all_magnetic_products()
    
    # Organize by family
    by_family = {}
    by_component_type = {'fixtures': [], 'tracks': [], 'drivers': [], 'connectors': [], 'accessories': [], 'other': []}
    
    for product in products:
        family = product.get('family') or 'NO_FAMILY'  # Handle None
        component_type = categorize_product(product)
        
        if family not in by_family:
            by_family[family] = []
        by_family[family].append(product)
        by_component_type[component_type].append(product)
    
    print(f"✓ Organized into {len(by_family)} families")
    print(f"  Fixtures: {len(by_component_type['fixtures'])}")
    print(f"  Tracks: {len(by_component_type['tracks'])}")
    print(f"  Connectors: {len(by_component_type['connectors'])}")
    print(f"  Drivers: {len(by_component_type['drivers'])}")
    print(f"  Accessories: {len(by_component_type['accessories'])}")
    print(f"  Other: {len(by_component_type['other'])}\n")
    
    # Create workbook
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet
    
    # ======= SHEET 1: ALL PRODUCTS BY FAMILY =======
    ws1 = wb.create_sheet("Products_By_Family")
    
    headers = [
        'Family', 'Component Type', 'Product ID', 'Base Code', 'Name', 'Category',
        'Product Type', 'Wattage (W)', 'Lumens', 'CCT Options', 'Beam Angles',
        'CRI', 'IP Rating', 'Dimensions', 'Mounting Types', 'Color Finish',
        'Track Length (m)', 'Connector Type', 'Has Image', 'Has Configurator',
        'SKU Count', 'Application Slugs', 'Compatibility Note', 'Data Completeness %'
    ]
    
    ws1.append(headers)
    
    # Style header row
    for cell in ws1[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Add products sorted by family
    for family in sorted(by_family.keys()):
        family_products = by_family[family]
        
        for product in family_products:
            component_type = categorize_product(product)
            missing, partial = check_field_completeness(product, component_type)
            
            # Calculate completeness score
            required_count = len(REQUIRED_FIELDS.get(component_type, []))
            complete_count = required_count - len(missing) - len(partial)
            completeness = (complete_count / required_count * 100) if required_count > 0 else 0
            
            # Extract data
            wattage = extract_wattage(product)
            length = extract_length(product)
            
            row = [
                family,
                component_type,
                product.get('product_id', ''),
                product.get('base_code', ''),
                product.get('name', ''),
                product.get('category', ''),
                product.get('product_type', ''),
                wattage if wattage else '',
                product.get('lumens', ''),
                ', '.join(product.get('cct_options') or []) if product.get('cct_options') else '',
                ', '.join(product.get('beam_angles') or []) if product.get('beam_angles') else '',
                product.get('cri', ''),
                product.get('ip_rating', ''),
                product.get('dimensions', ''),
                ', '.join(product.get('mounting_types') or []) if product.get('mounting_types') else '',
                product.get('color_finish', ''),
                length if length else '',
                product.get('connector_type', ''),
                'Yes' if (product.get('images') and len(product['images']) > 0) else 'No',
                'Yes' if product.get('configurator') else 'No',
                len(product.get('skus', [])),
                ', '.join(product.get('application_slugs') or [])[:100] if product.get('application_slugs') else '',
                ', '.join(missing[:3]) if missing else 'Complete',
                round(completeness, 1)
            ]
            
            row_idx = ws1.max_row + 1
            ws1.append(row)
            
            # Color code by completeness
            completeness_cell = ws1.cell(row_idx, len(headers))
            if completeness < 50:
                completeness_cell.fill = RED_FILL
            elif completeness < 80:
                completeness_cell.fill = YELLOW_FILL
            else:
                completeness_cell.fill = GREEN_FILL
    
    # Auto-size columns
    for col in ws1.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws1.column_dimensions[column].width = adjusted_width
    
    # Freeze header row
    ws1.freeze_panes = 'A2'
    
    print("✓ Sheet 1: Products by Family (complete)")
    
    # ======= SHEET 2: MISSING DATA SUMMARY =======
    ws2 = wb.create_sheet("Missing_Data_Summary")
    
    ws2.append(['Family', 'Component Type', 'Total Products', 'Missing Wattage', 'Missing Images', 
                'Missing CCT', 'Missing Configurator', 'Avg Completeness %'])
    
    for cell in ws2[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    # Analyze by family and component
    for family in sorted(by_family.keys()):
        family_products = by_family[family]
        
        by_type = {}
        for p in family_products:
            comp_type = categorize_product(p)
            if comp_type not in by_type:
                by_type[comp_type] = []
            by_type[comp_type].append(p)
        
        for comp_type, products_list in by_type.items():
            total = len(products_list)
            missing_wattage = sum(1 for p in products_list if not extract_wattage(p) and comp_type == 'fixtures')
            missing_images = sum(1 for p in products_list if not (p.get('images') and len(p['images']) > 0))
            missing_cct = sum(1 for p in products_list if not (p.get('cct_options') and len(p['cct_options']) > 0))
            missing_config = sum(1 for p in products_list if not p.get('configurator'))
            
            # Calculate average completeness
            completeness_scores = []
            for p in products_list:
                missing, partial = check_field_completeness(p, comp_type)
                required_count = len(REQUIRED_FIELDS.get(comp_type, []))
                complete_count = required_count - len(missing) - len(partial)
                score = (complete_count / required_count * 100) if required_count > 0 else 0
                completeness_scores.append(score)
            
            avg_completeness = sum(completeness_scores) / len(completeness_scores) if completeness_scores else 0
            
            ws2.append([
                family,
                comp_type,
                total,
                missing_wattage,
                missing_images,
                missing_cct,
                missing_config,
                round(avg_completeness, 1)
            ])
    
    print("✓ Sheet 2: Missing Data Summary (complete)")
    
    # ======= SHEET 3: REQUIRED FIELDS DOCUMENTATION =======
    ws3 = wb.create_sheet("Required_Fields_Spec")
    
    ws3.append(['Component Type', 'Field Name', 'Purpose', 'Data Type', 'Example', 'Priority'])
    
    for cell in ws3[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    field_specs = [
        # Fixtures
        ('fixtures', 'wattage', 'Driver sizing calculation', 'Number (W)', '12.5', 'CRITICAL'),
        ('fixtures', 'lumens', 'Light output specification', 'Number (lm)', '1200', 'HIGH'),
        ('fixtures', 'cct_options', 'Color temperature choices', 'Array of strings', '["3000K", "4000K"]', 'CRITICAL'),
        ('fixtures', 'beam_angles', 'Beam angle options', 'Array of strings', '["24°", "36°", "60°"]', 'HIGH'),
        ('fixtures', 'cri', 'Color rendering index', 'String', '>80, >90', 'MEDIUM'),
        ('fixtures', 'ip_rating', 'Ingress protection rating', 'String', 'IP20, IP44', 'HIGH'),
        ('fixtures', 'dimensions', 'Physical dimensions', 'String', 'L220xW22xH110mm', 'MEDIUM'),
        ('fixtures', 'mounting_types', 'Mounting methods', 'Array', '["Recessed", "Surface", "Suspended"]', 'HIGH'),
        ('fixtures', 'configurator_options', 'Selectable options', 'Object', '{color: [...], cct: [...]}', 'CRITICAL'),
        
        # Tracks
        ('tracks', 'length', 'Track length for layout calc', 'Number (m)', '1.0, 2.0, 3.0', 'CRITICAL'),
        ('tracks', 'mounting_type', 'Installation method', 'String', 'Surface, Recessed, Suspended', 'CRITICAL'),
        ('tracks', 'color_finish', 'Track color/finish', 'String', 'Black, White, Silver', 'MEDIUM'),
        ('tracks', 'compatible_fixtures', 'Which fixtures fit', 'Array of families', '["OMNIA", "SLIMPSY"]', 'HIGH'),
        
        # Drivers
        ('drivers', 'wattage_capacity', 'Max power output', 'Number (W)', '100, 150, 200', 'CRITICAL'),
        ('drivers', 'input_voltage', 'Input voltage', 'String', '220-240V AC', 'HIGH'),
        ('drivers', 'output_voltage', 'Output voltage', 'String', '24V DC', 'HIGH'),
        ('drivers', 'dimming_protocol', 'Dimming compatibility', 'Array', '["DALI", "0-10V", "Triac"]', 'CRITICAL'),
        ('drivers', 'compatible_families', 'Which families supported', 'Array', '["OMNIA", "ALL"]', 'CRITICAL'),
        
        # Connectors
        ('connectors', 'connector_type', 'Type of connector', 'String', 'L-Connector, T-Connector, End Cap', 'HIGH'),
        ('connectors', 'compatible_tracks', 'Which tracks fit', 'Array', '["1MTR TRACK", "2MTR TRACK"]', 'HIGH'),
        
        # Accessories
        ('accessories', 'accessory_type', 'Type of accessory', 'String', 'Lens, Diffuser, Mounting Kit', 'MEDIUM'),
        ('accessories', 'compatible_fixtures', 'Which fixtures compatible', 'Array', '["OMNIA", "SLIMPSY"]', 'HIGH')
    ]
    
    for spec in field_specs:
        ws3.append(spec)
    
    print("✓ Sheet 3: Required Fields Documentation (complete)")
    
    # ======= SHEET 4: DRIVER LOGIC REQUIREMENTS =======
    ws4 = wb.create_sheet("Driver_Logic_Requirements")
    
    ws4.append(['Logic Rule', 'Description', 'Implementation', 'Data Required', 'Priority'])
    
    for cell in ws4[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    logic_rules = [
        (
            'Wattage Matching',
            'Driver capacity must be >= (fixture_wattage * quantity * 1.3) for 30% headroom',
            'Filter drivers where wattage_capacity >= total_system_wattage * 1.3',
            'fixtures.wattage, drivers.wattage_capacity',
            'CRITICAL'
        ),
        (
            'Dimming Protocol Compatibility',
            'If user selects dimming, only show drivers with that protocol',
            'Match configurator dimming_protocol selection with driver.dimming_protocol array',
            'drivers.dimming_protocol, user_selection.dimming',
            'HIGH'
        ),
        (
            'Family Compatibility',
            'Drivers should be tagged with compatible families',
            'Filter drivers where compatible_families contains current family OR "ALL"',
            'drivers.compatible_families',
            'HIGH'
        ),
        (
            'Track-Fixture Compatibility',
            'Ensure selected track can mount selected fixtures',
            'Check track.compatible_fixtures includes fixture.family',
            'tracks.compatible_fixtures, fixtures.family',
            'MEDIUM'
        ),
        (
            'Connector Requirements',
            'Calculate required connectors based on track layout',
            'For N tracks, need (N-1) joiners + 2 end caps minimum',
            'tracks.count, track_layout',
            'MEDIUM'
        ),
        (
            'Total System Validation',
            'Warn if driver capacity < system wattage or > 2x system wattage',
            'Show warning badge if capacity mismatch',
            'All wattage fields',
            'HIGH'
        )
    ]
    
    for rule in logic_rules:
        ws4.append(rule)
    
    print("✓ Sheet 4: Driver Logic Requirements (complete)")
    
    # ======= SHEET 5: FIELD MAPPING GUIDE =======
    ws5 = wb.create_sheet("Field_Mapping_Guide")
    
    ws5.append(['Current DB Field', 'Configurator Needs', 'Mapping Logic', 'Data Quality Issue', 'Action Required'])
    
    for cell in ws5[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    mappings = [
        ('power', 'wattage', 'Parse "72W" → 72.0', 'Field often null or inconsistent', 'Populate all fixture power fields'),
        ('images', 'display_image', 'Use images[0] or processed_image', 'Some products have no images', 'Add product photography'),
        ('cct_options', 'color_temperature_choices', 'Direct mapping', 'Some fixtures missing CCT data', 'Add CCT specs to all fixtures'),
        ('configurator', 'selectable_options', 'Direct mapping', '127 have it, 1300+ missing', 'Add configurator object to configurable parents'),
        ('family', 'system_family', 'Direct mapping', 'Some products have null family', 'Tag all products with family'),
        ('name', 'track_length', 'Extract via regex "1MTR" → 1.0', 'Works but not explicit field', 'Add explicit length field to tracks'),
        ('None', 'dimming_protocol', 'NEW FIELD NEEDED', 'No dimming data in drivers', 'Add dimming_protocol array to drivers'),
        ('None', 'compatible_families', 'NEW FIELD NEEDED', 'No compatibility tagging', 'Tag drivers with compatible families'),
        ('None', 'compatible_fixtures', 'NEW FIELD NEEDED', 'No track compatibility data', 'Tag tracks with compatible fixture families'),
        ('mounting_types', 'mounting_options', 'Direct mapping', 'Inconsistent array data', 'Standardize mounting type values'),
    ]
    
    for mapping in mappings:
        ws5.append(mapping)
    
    print("✓ Sheet 5: Field Mapping Guide (complete)")
    
    # ======= SHEET 6: TOP PRIORITY FIXES =======
    ws6 = wb.create_sheet("Priority_Action_Items")
    
    ws6.append(['Priority', 'Action Item', 'Affected Products', 'Impact', 'Estimated Effort'])
    
    for cell in ws6[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    # Calculate statistics
    fixtures_missing_wattage = sum(1 for p in by_component_type['fixtures'] if not extract_wattage(p))
    drivers_missing_capacity = sum(1 for p in by_component_type['drivers'] if not p.get('power'))
    products_missing_images = sum(1 for p in products if not (p.get('images') and len(p['images']) > 0))
    fixtures_missing_config = sum(1 for p in by_component_type['fixtures'] if not p.get('configurator'))
    
    action_items = [
        ('P0 - CRITICAL', f'Add wattage field to ALL fixtures', fixtures_missing_wattage, 
         'Configurator cannot calculate driver requirements without wattage', '3-5 days'),
        
        ('P0 - CRITICAL', f'Add wattage_capacity to ALL drivers', drivers_missing_capacity,
         'Cannot auto-match drivers to systems', '1-2 days'),
        
        ('P0 - CRITICAL', 'Add dimming_protocol field to drivers (NEW FIELD)',
         len(by_component_type['drivers']),
         'Users cannot filter by dimming type (DALI, 0-10V, Triac)', '2-3 days'),
        
        ('P1 - HIGH', f'Add product images', products_missing_images,
         'Products without images look unprofessional', '5-10 days + photography'),
        
        ('P1 - HIGH', f'Add configurator options to configurable parents', fixtures_missing_config,
         'Cannot offer CCT/beam/color choices in configurator', '3-5 days'),
        
        ('P1 - HIGH', 'Add compatible_families field to drivers (NEW FIELD)',
         len(by_component_type['drivers']),
         'Currently showing ALL drivers for ALL families (not filtered)', '2-3 days'),
        
        ('P2 - MEDIUM', 'Add explicit length field to tracks', len(by_component_type['tracks']),
         'Currently extracting from name (fragile)', '1 day'),
        
        ('P2 - MEDIUM', 'Add compatible_fixtures field to tracks (NEW FIELD)',
         len(by_component_type['tracks']),
         'Cannot validate track-fixture compatibility', '2-3 days'),
        
        ('P3 - LOW', 'Standardize mounting_types values', len(products),
         'Inconsistent terminology (Surface vs SURFACE)', '1-2 days'),
    ]
    
    for item in action_items:
        priority_cell_idx = ws6.max_row + 1
        ws6.append(item)
        
        # Color code by priority
        priority_cell = ws6.cell(priority_cell_idx, 1)
        if 'P0' in item[0]:
            priority_cell.fill = RED_FILL
            priority_cell.font = Font(bold=True)
        elif 'P1' in item[0]:
            priority_cell.fill = YELLOW_FILL
            priority_cell.font = Font(bold=True)
    
    print("✓ Sheet 6: Priority Action Items (complete)")
    
    # Save file
    output_path = '/app/MAGNETIC_LIGHT_DATA_AUDIT.xlsx'
    wb.save(output_path)
    
    print("\n" + "="*80)
    print(f"✅ AUDIT COMPLETE")
    print("="*80)
    print(f"File saved: {output_path}")
    print(f"Total products analyzed: {len(products)}")
    print(f"Families: {len(by_family)}")
    print("\nDownload ready for backend team data completion!")
    print("="*80)
    
    return output_path


if __name__ == "__main__":
    asyncio.run(generate_audit_excel())
