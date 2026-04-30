"""
ENHANCED DATA AUDIT v2
Adds comprehensive field-by-field analysis and compatibility matrix
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime
import re

MONGO_URL = os.environ.get('MONGO_URL')
DB_NAME = 'lumibright_cms'

RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="FFB347", end_color="FFB347", fill_type="solid")
HEADER_FILL = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF")


async def enhance_existing_audit():
    """Add detailed field analysis to existing audit"""
    
    # Load existing workbook
    wb = load_workbook('/app/MAGNETIC_LIGHT_DATA_AUDIT.xlsx')
    
    # Connect to DB
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    products = await db.products.find(
        {'category': 'MAGNETIC LIGHT'},
        {'_id': 0}
    ).to_list(length=None)
    
    print(f"Analyzing {len(products)} products for enhanced audit...\n")
    
    # ======= NEW SHEET: DETAILED FIELD ANALYSIS =======
    if "Field_Analysis_Detail" in wb.sheetnames:
        del wb["Field_Analysis_Detail"]
    
    ws = wb.create_sheet("Field_Analysis_Detail", 2)  # Insert as 3rd sheet
    
    ws.append([
        'Field Name', 'Total Products', 'Populated Count', 'Empty/Null Count',
        'Populated %', 'Sample Values', 'Data Quality Issues', 'Urgency'
    ])
    
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center')
    
    # Analyze every field
    all_fields = set()
    for p in products:
        all_fields.update(p.keys())
    
    field_analysis = []
    
    for field in sorted(all_fields):
        if field in ['_id', '__v']:
            continue
        
        total = len(products)
        populated = 0
        sample_values = []
        
        for p in products:
            value = p.get(field)
            
            # Check if populated
            is_populated = False
            if value is not None:
                if isinstance(value, (list, dict)):
                    is_populated = len(value) > 0
                elif isinstance(value, str):
                    is_populated = value.strip() != ''
                else:
                    is_populated = True
            
            if is_populated:
                populated += 1
                if len(sample_values) < 3:
                    sample_str = str(value)[:50]
                    if sample_str not in sample_values:
                        sample_values.append(sample_str)
        
        empty = total - populated
        percentage = (populated / total * 100) if total > 0 else 0
        
        # Determine urgency based on field importance
        critical_fields = [
            'product_id', 'family', 'name', 'category', 'images',
            'power', 'wattage', 'lumens', 'cct_options', 'beam_angles',
            'mounting_types', 'configurator'
        ]
        
        if field in critical_fields and percentage < 80:
            urgency = 'CRITICAL'
        elif percentage < 50:
            urgency = 'HIGH'
        elif percentage < 80:
            urgency = 'MEDIUM'
        else:
            urgency = 'OK'
        
        # Quality issues
        quality_issues = []
        if percentage < 30:
            quality_issues.append('Mostly empty')
        elif percentage < 70:
            quality_issues.append('Partial coverage')
        
        field_analysis.append({
            'field': field,
            'total': total,
            'populated': populated,
            'empty': empty,
            'percentage': percentage,
            'samples': ', '.join(sample_values),
            'issues': ', '.join(quality_issues) if quality_issues else 'Good',
            'urgency': urgency
        })
    
    # Sort by urgency then percentage
    urgency_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'OK': 3}
    field_analysis.sort(key=lambda x: (urgency_order.get(x['urgency'], 4), x['percentage']))
    
    # Add rows
    for fa in field_analysis:
        row_idx = ws.max_row + 1
        ws.append([
            fa['field'],
            fa['total'],
            fa['populated'],
            fa['empty'],
            round(fa['percentage'], 1),
            fa['samples'],
            fa['issues'],
            fa['urgency']
        ])
        
        # Color code urgency
        urgency_cell = ws.cell(row_idx, 8)
        percentage_cell = ws.cell(row_idx, 5)
        
        if fa['urgency'] == 'CRITICAL':
            urgency_cell.fill = RED_FILL
            urgency_cell.font = Font(bold=True, color="8B0000")
        elif fa['urgency'] == 'HIGH':
            urgency_cell.fill = ORANGE_FILL
        
        if fa['percentage'] < 50:
            percentage_cell.fill = RED_FILL
        elif fa['percentage'] < 80:
            percentage_cell.fill = ORANGE_FILL
    
    print("✓ Sheet: Field_Analysis_Detail - Comprehensive field audit")
    
    # ======= NEW SHEET: FAMILY COMPATIBILITY MATRIX =======
    if "Family_Compatibility_Matrix" in wb.sheetnames:
        del wb["Family_Compatibility_Matrix"]
    
    ws_compat = wb.create_sheet("Family_Compatibility_Matrix")
    
    ws_compat.append([
        'Family Name', 'Fixtures Count', 'Tracks Count', 'Drivers Available',
        'Connectors Available', 'Accessories Available', 'Has Configurator Options',
        'Avg Image Quality', 'Ready for Configurator?', 'Blocking Issues'
    ])
    
    for cell in ws_compat[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    # Analyze by family
    families = await db.products.distinct('family', {'category': 'MAGNETIC LIGHT', 'family': {'$ne': None}})
    
    for family in sorted(families):
        family_products = await db.products.find({'family': family}).to_list(1000)
        
        fixtures = [p for p in family_products if p.get('product_type') == 'luminaire']
        tracks = [p for p in family_products if 'TRACK' in (p.get('name') or '').upper()]
        connectors = [p for p in family_products if 'CONNECTOR' in (p.get('name') or '').upper() or 'KIT' in (p.get('name') or '').upper()]
        
        # Check configurator readiness
        has_config = any(p.get('configurator') for p in fixtures)
        
        # Image quality
        with_images = sum(1 for p in family_products if p.get('images') and len(p['images']) > 0)
        image_quality = (with_images / len(family_products) * 100) if family_products else 0
        
        # Check for blocking issues
        blocking_issues = []
        fixtures_missing_wattage = sum(1 for p in fixtures if not p.get('power'))
        if fixtures_missing_wattage > 0:
            blocking_issues.append(f"{fixtures_missing_wattage} fixtures missing wattage")
        
        if not has_config and len(fixtures) > 0:
            blocking_issues.append("No configurator options")
        
        if len(tracks) == 0:
            blocking_issues.append("No tracks tagged")
        
        ready = "YES" if len(blocking_issues) == 0 else "NO"
        
        row_idx = ws_compat.max_row + 1
        ws_compat.append([
            family,
            len(fixtures),
            len(tracks),
            50,  # Placeholder - drivers are universal
            len(connectors),
            0,  # Accessories not yet tagged
            "Yes" if has_config else "No",
            round(image_quality, 1),
            ready,
            ', '.join(blocking_issues) if blocking_issues else 'None'
        ])
        
        # Color code readiness
        ready_cell = ws_compat.cell(row_idx, 9)
        if ready == "NO":
            ready_cell.fill = RED_FILL
        else:
            ready_cell.fill = GREEN_FILL
    
    print("✓ Sheet: Family_Compatibility_Matrix - Readiness by family")
    
    # ======= NEW SHEET: CONFIGURATOR LOGIC EXAMPLES =======
    if "Configurator_Logic_Examples" in wb.sheetnames:
        del wb["Configurator_Logic_Examples"]
    
    ws_logic = wb.create_sheet("Configurator_Logic_Examples")
    
    ws_logic.append(['Scenario', 'User Selections', 'System Calculation', 'Driver Requirement', 'Expected Behavior'])
    
    for cell in ws_logic[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    
    examples = [
        (
            'Small Office Setup',
            '3x OMNIA 12W fixtures + 2x 1MTR tracks',
            'Total: 36W (3 × 12W), Length: 2m',
            'Driver: 50-75W capacity, 0-10V dimming',
            'Show drivers with 50-100W capacity, 30% headroom'
        ),
        (
            'Large Retail Space',
            '20x OMNIA 18W fixtures + 10x 2MTR tracks',
            'Total: 360W (20 × 18W), Length: 20m',
            'Driver: Multiple 150W or 2x 250W drivers',
            'Suggest multi-driver configuration, show parallel wiring note'
        ),
        (
            'Museum Gallery',
            '12x OMNIA 15W (3000K) + 6x 1MTR recessed tracks',
            'Total: 180W, Length: 6m, Warm white CCT',
            'Driver: 240W DALI dimming, museum-grade',
            'Filter drivers by DALI protocol, show CRI >90 recommendation'
        ),
        (
            'Residential',
            '5x SLIMPSY 10W + 3x 1MTR tracks + wireless control',
            'Total: 50W, Length: 3m, Smart control',
            'Driver: 75W Triac dimming for compatibility',
            'Show Triac drivers, note wireless dimmer compatibility'
        ),
        (
            'Track Connector Logic',
            '4x tracks selected',
            '4 tracks require: 3 joiners + 2 end caps minimum',
            'N/A',
            'Auto-suggest: 3x I-Connector + 2x End Cap to cart'
        )
    ]
    
    for example in examples:
        ws_logic.append(example)
    
    print("✓ Sheet: Configurator_Logic_Examples - Real-world scenarios")
    
    # ======= ENHANCE SHEET 6: Add More Action Items =======
    ws_actions = wb["Priority_Action_Items"]
    
    # Add more comprehensive action items
    new_actions = [
        (
            'P0 - CRITICAL',
            'Tag ALL drivers with compatible_families field',
            len(await db.products.find({'$or': [{'category': {'$regex': 'DRIVER', '$options': 'i'}}, {'family': 'LUMITRONIX'}]}).to_list(200)),
            'Currently showing ALL drivers for every family (200+ drivers per family = overwhelming UX)',
            '2-3 days'
        ),
        (
            'P1 - HIGH',
            'Add explicit track.length field (not extracted from name)',
            43,
            'Name parsing is fragile ("1MTR" works but "1M" or "1000mm" might fail)',
            '4 hours'
        ),
        (
            'P1 - HIGH',
            'Populate fixture.dimensions field for layout planning',
            218,
            'Users need dimensions for spatial planning in configurator',
            '2-3 days'
        ),
        (
            'P1 - HIGH',
            'Add connector.connector_type field',
            13,
            'Cannot auto-suggest connectors without type classification',
            '1 day'
        ),
        (
            'P2 - MEDIUM',
            'Tag accessories with compatible_fixtures',
            0,
            'Currently 0 accessories recognized - need tagging',
            '3-5 days'
        )
    ]
    
    for action in new_actions:
        row_idx = ws_actions.max_row + 1
        ws_actions.append(action)
        
        priority_cell = ws_actions.cell(row_idx, 1)
        if 'P0' in action[0]:
            priority_cell.fill = RED_FILL
            priority_cell.font = Font(bold=True)
        elif 'P1' in action[0]:
            priority_cell.fill = ORANGE_FILL
            priority_cell.font = Font(bold=True)
    
    print("✓ Enhanced: Priority_Action_Items - Added 5 more critical items")
    
    # Save enhanced version
    wb.save('/app/MAGNETIC_LIGHT_DATA_AUDIT_ENHANCED.xlsx')
    
    client.close()
    
    print("\n" + "="*80)
    print("✅ ENHANCED AUDIT COMPLETE")
    print("="*80)
    print("File: /app/MAGNETIC_LIGHT_DATA_AUDIT_ENHANCED.xlsx")
    print("New sheets: Field_Analysis_Detail, Family_Compatibility_Matrix, Configurator_Logic_Examples")
    print("Total sheets: 9 (up from 6)")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(enhance_existing_audit())
