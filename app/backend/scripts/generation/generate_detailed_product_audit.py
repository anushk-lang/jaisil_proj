"""
COMPLETE DATA ENTRY WORKBOOK - ALL PRODUCTS ALL FIELDS
=======================================================
Every product listed • All current fields shown • All missing fields in RED
"""

import pandas as pd
from pymongo import MongoClient
import os
from datetime import datetime

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Load files
print("Loading source data...")
lumiflex_df = pd.read_excel('/app/lumiflex_products.xlsx')
lumipro_df = pd.read_excel('/app/lumipro_erp_items_list.xlsx')
lumitronix_list = list(db.products.find({'family': 'LUMITRONIX'}, {'_id': 0}))

print(f"LUMIFLEX: {len(lumiflex_df)} products")
print(f"LUMIPRO: {len(lumipro_df)} products")
print(f"LUMITRONIX: {len(lumitronix_list)} products")

# Create Excel
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
output_file = f'/app/frontend/public/COMPLETE_DATA_ENTRY_{timestamp}.xlsx'
writer = pd.ExcelWriter(output_file, engine='xlsxwriter')
workbook = writer.book

# Formats
header_fmt = workbook.add_format({'bold': True, 'bg_color': '#000000', 'font_color': 'white', 'border': 1, 'text_wrap': True})
missing_fmt = workbook.add_format({'bg_color': '#ffcccc', 'font_color': '#cc0000', 'border': 1, 'bold': True})
has_data_fmt = workbook.add_format({'bg_color': '#e8f5e9', 'border': 1})
note_fmt = workbook.add_format({'bg_color': '#fff9c4', 'border': 1})

print("\nGenerating sheets...\n")

# ============================================================================
# INSTRUCTIONS SHEET
# ============================================================================

instructions_df = pd.DataFrame({
    'STEP': [1, 2, 3, 4, 5, 6],
    'ACTION': [
        'Open the sheet for your system (LUMIFLEX/LUMIPRO/LUMITRONIX)',
        'Find fields with RED background - these are MISSING or need to be filled',
        'Fill in the missing data based on product specs, datasheets, or testing',
        'Fields with GREEN background have data - verify accuracy',
        'Use the FIELD GUIDE sheet for definitions and examples',
        'Save and return completed file to development team'
    ],
    'NOTES': [
        'Each system has separate sheets by component type',
        'RED = Must fill | GREEN = Has data (verify) | YELLOW = Notes',
        'See "Field Definitions" sheet for valid values and examples',
        'Some fields may need standardization (e.g., voltage format)',
        'Last sheet has complete field definitions with examples',
        'After import, we can build the configurators!'
    ]
})

instructions_df.to_excel(writer, sheet_name='📋 INSTRUCTIONS', index=False)
ws_inst = writer.sheets['📋 INSTRUCTIONS']
ws_inst.set_column('A:A', 10)
ws_inst.set_column('B:B', 70)
ws_inst.set_column('C:C', 60)
for col_num in range(3):
    ws_inst.write(0, col_num, instructions_df.columns[col_num], header_fmt)

# ============================================================================
# LUMIFLEX - ALL PRODUCTS
# ============================================================================

print("[1/4] Processing LUMIFLEX (ALL 1,797 products)...")

# Process ALL lumiflex products
lumiflex_all = []
for idx, row in lumiflex_df.iterrows():
    product = {
        # Identifiers
        'SKU': row.get('Item Code'),
        'Product_Name': row.get('Item Name'),
        'Series': row.get('Series Name'),
        'Brand': row.get('Brand'),
        'Category': row.get('Category List'),
        
        # Current data (✓ = has, check accuracy)
        'Current_Power': row.get('Power'),
        'Current_Input': row.get('Input'),
        'Current_Lumen_Output': row.get('Lumen Output'),
        'Current_Color_Temp': row.get('Color Temp '),
        'Current_CRI': row.get('CRI'),
        'Current_Beam_Angle': row.get('Beam Angle'),
        'Current_IP_Rate': row.get('IP Rate'),
        'Current_Light_Source': row.get('Light Source'),
        'Current_Dimension': row.get('Dimension'),
        'Current_Material': row.get('Material'),
        'Current_Body_Finish': row.get('Body Finish'),
        'Current_Mounting': row.get('Mounting'),
        
        # NEW REQUIRED FIELDS (all marked for entry)
        'ADD_Wattage_Per_Meter': '',
        'ADD_Lumens_Per_Meter': '',
        'ADD_Voltage': '',
        'ADD_LED_Type': '',
        'ADD_LED_Density_per_m': '',
        'ADD_CCT_Options': '',
        'ADD_Color_System': '',
        'ADD_IP_Rating_Standard': '',
        'ADD_Strip_Width_mm': '',
        'ADD_Reel_Length_m': '',
        'ADD_Cut_Length_mm': '',
        'ADD_Bendable': '',
        'ADD_Bend_Radius_mm': '',
        'ADD_Dimming_Protocols': '',
        'ADD_Compatible_Profiles': '',
        'ADD_Adhesive_Backing': '',
        'ADD_PCB_Color': '',
        'ADD_Beam_Angle_deg': '',
        'ADD_CRI_Standard': '',
        'ADD_R9_Value': '',
        'ADD_Flicker_Free': '',
        'ADD_Efficacy_lm_W': '',
        'ADD_L70_Hours': '',
        'ADD_Certifications': '',
        'ADD_Applications': '',
        
        # Neon-specific
        'ADD_Neon_Type': '',
        'ADD_Neon_Bend_Direction': '',
        'ADD_Neon_Size': '',
        
        # Advanced features
        'ADD_Addressable': '',
        'ADD_IC_Model': '',
        'ADD_Pixel_Pitch_mm': '',
        'ADD_Tunable_White': '',
        'ADD_CCT_Range': '',
        'ADD_Channel_Count': '',
        'ADD_RGBW': '',
        'ADD_Human_Centric': '',
        
        # Profile-specific (if profile)
        'ADD_Profile_Type': '',
        'ADD_Profile_Shape': '',
        'ADD_Compatible_Strip_Widths': '',
        'ADD_Diffuser_Type': '',
        'ADD_Mounting_Method': '',
        
        # Completion tracking
        'NOTES': '',
        'Completed_By': '',
        'Date_Completed': ''
    }
    
    lumiflex_all.append(product)

df_lumiflex = pd.DataFrame(lumiflex_all)
df_lumiflex.to_excel(writer, sheet_name='LUMIFLEX_ALL_PRODUCTS', index=False, freeze_panes=(1, 5))

ws_lf = writer.sheets['LUMIFLEX_ALL_PRODUCTS']

# Set column widths
ws_lf.set_column('A:A', 18)  # SKU
ws_lf.set_column('B:B', 45)  # Name
ws_lf.set_column('C:E', 18)  # Series, Brand, Category
ws_lf.set_column('F:Q', 20)  # Current data
ws_lf.set_column('R:BT', 25)  # Missing fields

# Apply formatting
for col_num in range(len(df_lumiflex.columns)):
    col_name = df_lumiflex.columns[col_num]
    ws_lf.write(0, col_num, col_name, header_fmt)

for row_num in range(1, min(len(df_lumiflex) + 1, 5000)):  # Limit to prevent timeout
    for col_num in range(len(df_lumiflex.columns)):
        col_name = df_lumiflex.columns[col_num]
        cell_value = df_lumiflex.iloc[row_num - 1, col_num]
        
        # Current data columns
        if col_name.startswith('Current_'):
            if pd.isna(cell_value) or str(cell_value).strip() in ['', 'nan', 'None']:
                ws_lf.write(row_num, col_num, 'MISSING', missing_fmt)
            else:
                ws_lf.write(row_num, col_num, cell_value, has_data_fmt)
        
        # ADD_ columns (empty, need filling)
        elif col_name.startswith('ADD_'):
            ws_lf.write(row_num, col_num, '', missing_fmt)
        
        # Notes
        elif col_name in ['NOTES', 'Completed_By', 'Date_Completed']:
            ws_lf.write(row_num, col_num, '', note_fmt)

print(f"✓ LUMIFLEX sheet: {len(df_lumiflex)} products")

# ============================================================================
# LUMIPRO - ALL PRODUCTS
# ============================================================================

print("[2/4] Processing LUMIPRO (ALL 1,365 products)...")

lumipro_all = []
for idx, row in lumipro_df.iterrows():
    product = {
        'SKU': row.get('Item Code'),
        'Product_Name': (row.get('Item Name') or row.get('Short Description', ''))[:50],
        'Series': row.get('Series Name'),
        'Category': row.get('Category List'),
        'Sub_Brand': row.get('Sub Brand'),
        
        # Current data
        'Current_Dimension': row.get('Dimension'),
        'Current_Cut_Out': row.get('Cut Out'),
        'Current_Material': row.get('Material'),
        'Current_Body_Finish': row.get('Body Finish'),
        'Current_Power': row.get('Power'),
        'Current_Lumen_Output': row.get('Lumen Output'),
        'Current_Color_Temp': row.get('Color Temp '),
        'Current_CRI': row.get('CRI'),
        'Current_Beam_Angle': row.get('Beam Angle'),
        'Current_IP_Rate': row.get('IP Rate'),
        'Current_Input': row.get('Input'),
        'Current_Mounting': row.get('Mounting'),
        
        # FOR PROFILES
        'ADD_Profile_Series': '',
        'ADD_Profile_Type': '',
        'ADD_Width_mm': '',
        'ADD_Height_mm': '',
        'ADD_Length_mm': '',
        'ADD_Compatible_LED_Modules': '',
        'ADD_Compatible_Diffusers': '',
        'ADD_Mounting_Hardware': '',
        'ADD_Max_LED_Wattage': '',
        
        # FOR DIFFUSERS
        'ADD_Diffuser_Type': '',
        'ADD_Transmission_%': '',
        'ADD_Compatible_Profiles': '',
        'ADD_Material_Type': '',
        
        # FOR LED MODULES
        'ADD_Module_Wattage_W': '',
        'ADD_Module_Lumens': '',
        'ADD_Module_Length_mm': '',
        'ADD_Module_Voltage': '',
        'ADD_Module_CCT': '',
        'ADD_Module_CRI': '',
        'ADD_Compatible_Profile_Series': '',
        'ADD_Dimming_Protocol': '',
        'ADD_LED_Technology': '',
        'ADD_Efficacy_lm_W': '',
        
        # UNIVERSAL
        'ADD_IP_Rating_Standard': '',
        'ADD_Certifications': '',
        'ADD_Applications': '',
        'ADD_Installation_Method': '',
        
        'NOTES': '',
        'Completed_By': '',
        'Date_Completed': ''
    }
    
    lumipro_all.append(product)

df_lumipro = pd.DataFrame(lumipro_all)
df_lumipro.to_excel(writer, sheet_name='LUMIPRO_ALL_PRODUCTS', index=False, freeze_panes=(1, 5))

ws_lp = writer.sheets['LUMIPRO_ALL_PRODUCTS']
ws_lp.set_column('A:A', 18)
ws_lp.set_column('B:B', 45)
ws_lp.set_column('C:E', 18)
ws_lp.set_column('F:Q', 20)
ws_lp.set_column('R:BH', 28)

for col_num in range(len(df_lumipro.columns)):
    ws_lp.write(0, col_num, df_lumipro.columns[col_num], header_fmt)

for row_num in range(1, min(len(df_lumipro) + 1, 5000)):
    for col_num in range(len(df_lumipro.columns)):
        col_name = df_lumipro.columns[col_num]
        cell_value = df_lumipro.iloc[row_num - 1, col_num]
        
        if col_name.startswith('Current_'):
            if pd.isna(cell_value) or str(cell_value).strip() in ['', 'nan', 'None']:
                ws_lp.write(row_num, col_num, 'MISSING', missing_fmt)
            else:
                ws_lp.write(row_num, col_num, cell_value, has_data_fmt)
        elif col_name.startswith('ADD_'):
            ws_lp.write(row_num, col_num, '', missing_fmt)
        elif col_name in ['NOTES', 'Completed_By', 'Date_Completed']:
            ws_lp.write(row_num, col_num, '', note_fmt)

print(f"✓ LUMIPRO sheet: {len(df_lumipro)} products")

# ============================================================================
# LUMITRONIX - ALL DRIVERS
# ============================================================================

print("[3/4] Processing LUMITRONIX (ALL 429 products)...")

lumitronix_all = []
for product in lumitronix_list:
    skus = product.get('skus', [])
    first_sku = skus[0] if skus else {}
    sku_specs = first_sku.get('specifications', {})
    
    lumitronix_all.append({
        'Base_Code': product.get('base_code'),
        'Product_Name': product.get('name'),
        'Category': product.get('category'),
        'Tronix_Category': product.get('tronix_category_name'),
        'SKU_Variants': len(skus),
        
        # Current data
        'Current_Input': sku_specs.get('input'),
        'Current_Output_Voltage': sku_specs.get('output_voltage'),
        'Current_Current': sku_specs.get('current'),
        'Current_Wattage': sku_specs.get('wattage'),
        'Current_IP_Rating': sku_specs.get('ip_rating'),
        'Current_Dimension': sku_specs.get('dimension'),
        'Current_Application': product.get('application'),
        'Current_Mounting': product.get('mounting_type'),
        
        # CRITICAL MISSING FIELDS
        'ADD_Wattage_Capacity_W': '',
        'ADD_Input_Voltage_Range': '',
        'ADD_Output_Voltage_DC': '',
        'ADD_Output_Current_mA': '',
        'ADD_Efficiency_%': '',
        'ADD_Dimming_Protocols': '',
        'ADD_Dimming_Range_%': '',
        'ADD_Channel_Count': '',
        'ADD_Form_Factor': '',
        'ADD_IP_Rating_Standard': '',
        'ADD_Compatible_LED_Types': '',
        'ADD_Compatible_Families': '',
        'ADD_Flicker_Free': '',
        'ADD_PWM_Frequency_kHz': '',
        'ADD_Certifications': '',
        'ADD_Warranty_Years': '',
        'ADD_Protection_Features': '',
        'ADD_Noise_Level_dB': '',
        'ADD_Mounting_Type': '',
        
        # Controller-specific
        'ADD_Control_Protocol': '',
        'ADD_Max_Load_W': '',
        'ADD_Zones_or_Channels': '',
        'ADD_Scene_Memory': '',
        
        'NOTES': '',
        'Completed_By': '',
        'Date_Completed': ''
    })

df_lumitronix = pd.DataFrame(lumitronix_all)
df_lumitronix.to_excel(writer, sheet_name='LUMITRONIX_ALL_PRODUCTS', index=False, freeze_panes=(1, 5))

ws_tr = writer.sheets['LUMITRONIX_ALL_PRODUCTS']
ws_tr.set_column('A:A', 18)
ws_tr.set_column('B:B', 45)
ws_tr.set_column('C:E', 18)
ws_tr.set_column('F:M', 20)
ws_tr.set_column('N:AO', 25)

for col_num in range(len(df_lumitronix.columns)):
    ws_tr.write(0, col_num, df_lumitronix.columns[col_num], header_fmt)

for row_num in range(1, len(df_lumitronix) + 1):
    for col_num in range(len(df_lumitronix.columns)):
        col_name = df_lumitronix.columns[col_num]
        cell_value = df_lumitronix.iloc[row_num - 1, col_num]
        
        if col_name.startswith('Current_'):
            if pd.isna(cell_value) or str(cell_value).strip() in ['', 'nan', 'None', '{}', '[]']:
                ws_tr.write(row_num, col_num, 'MISSING', missing_fmt)
            else:
                ws_tr.write(row_num, col_num, str(cell_value)[:50], has_data_fmt)
        elif col_name.startswith('ADD_'):
            ws_tr.write(row_num, col_num, '', missing_fmt)
        elif col_name in ['NOTES', 'Completed_By', 'Date_Completed']:
            ws_tr.write(row_num, col_num, '', note_fmt)

print(f"✓ LUMITRONIX sheet: {len(df_lumitronix)} products")

# ============================================================================
# FIELD DEFINITIONS GUIDE
# ============================================================================

print("[4/4] Creating Field Definitions Guide...")

field_guide_data = {
    'Field_Name': [
        'Wattage_Per_Meter',
        'Lumens_Per_Meter',
        'Voltage',
        'LED_Type',
        'LED_Density_per_m',
        'CCT_Options',
        'Color_System',
        'IP_Rating_Standard',
        'Cut_Length_mm',
        'Dimming_Protocols',
        'Compatible_Profiles',
        'Profile_Series',
        'Compatible_LED_Modules',
        'Wattage_Capacity_W',
        'Compatible_Families',
        'Transmission_%',
        'Module_Wattage_W',
        'Module_Lumens',
        'Compatible_Profile_Series',
        'Flicker_Free',
        'Efficacy_lm_W',
        'Certifications',
        'Applications'
    ],
    'Format': [
        'Number', 'Number', 'Text', 'Text', 'Number', 'List', 'Text', 'Text', 'Number',
        'List', 'List', 'Text', 'List', 'Number', 'List', 'Number', 'Number', 'Number',
        'List', 'Yes/No', 'Number', 'List', 'List'
    ],
    'Example_Value': [
        '14.4', '1200', '24V', 'SMD2835', '240', '2700,3000,4000,6500',
        'Single', 'IP65', '50', 'TRIAC,0-10V,DALI', '8mm,10mm,12mm',
        'LP1714', 'LP1714.LED.18W,LP1714.LED.24W', '60', 'LUMIFLEX,LUMIPRO,MAGNETIC',
        '85', '18', '2400', 'LP1714,LP1816', 'Yes', '83.3',
        'CE,UL,RoHS', 'residential,commercial,hospitality'
    ],
    'Why_Needed': [
        'Calculate total system power for driver sizing',
        'Specify lighting levels for application requirements',
        'Must match driver output voltage',
        'Determines compatible profiles/drivers/applications',
        'Affects lighting quality and price point',
        'Customer CCT selection options',
        'Determines driver requirements (channels)',
        'Application suitability (indoor vs outdoor/wet)',
        'Installation planning and waste calculation',
        'CRITICAL - Must match driver and control capabilities',
        'Profile-to-strip matching in configurator',
        'System component grouping',
        'CRITICAL - Profile-to-LED module matching',
        'CRITICAL - Auto driver sizing in configurator',
        'CRITICAL - Universal driver selector across systems',
        'Calculate actual light output with optics',
        'Driver sizing for LUMIPRO systems',
        'Light output specification',
        'CRITICAL - Which profiles can use this module',
        'Lighting quality specification',
        'Energy efficiency comparison',
        'Compliance and quality assurance',
        'Filtering and recommendation logic'
    ],
    'Priority': [
        'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL', 'P1-High', 'P0-CRITICAL',
        'P0-CRITICAL', 'P0-CRITICAL', 'P1-High', 'P0-CRITICAL', 'P0-CRITICAL',
        'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL',
        'P0-CRITICAL', 'P0-CRITICAL', 'P0-CRITICAL', 'P1-High', 'P1-High',
        'P1-High', 'P1-High'
    ]
}

df_guide = pd.DataFrame(field_guide_data)
df_guide.to_excel(writer, sheet_name='📖 FIELD_GUIDE', index=False)

ws_guide = writer.sheets['📖 FIELD_GUIDE']
ws_guide.set_column('A:A', 30)
ws_guide.set_column('B:B', 15)
ws_guide.set_column('C:C', 40)
ws_guide.set_column('D:D', 60)
ws_guide.set_column('E:E', 18)

for col_num in range(len(df_guide.columns)):
    ws_guide.write(0, col_num, df_guide.columns[col_num], header_fmt)

for row_num in range(1, len(df_guide) + 1):
    priority = str(df_guide.iloc[row_num - 1]['Priority'])
    if 'P0' in priority:
        ws_guide.write(row_num, 4, priority, missing_fmt)

writer.close()

print("\n" + "="*80)
print("✅ COMPLETE DATA ENTRY WORKBOOK GENERATED!")
print("="*80)
print(f"\nFile: {output_file}")
print(f"Size: {os.path.getsize(output_file) / 1024:.1f} KB")
print(f"\n📊 Contains:")
print(f"   • LUMIFLEX: {len(df_lumiflex)} products")
print(f"   • LUMIPRO: {len(df_lumipro)} products")
print(f"   • LUMITRONIX: {len(df_lumitronix)} products")
print(f"   • TOTAL: {len(df_lumiflex) + len(df_lumipro) + len(df_lumitronix)} products")
print(f"\n🎯 All missing fields marked in RED")
print(f"✓ All current fields marked in GREEN")
print(f"📝 Notes columns in YELLOW for tracking")
print("\n" + "="*80)
