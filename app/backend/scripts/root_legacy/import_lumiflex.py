import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright']

def clean_value(value):
    """Clean and normalize values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value):
    """Extract numeric value from string"""
    if not value:
        return None
    try:
        match = re.search(r'(\d+\.?\d*)', str(value))
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def determine_product_type(item_name, category, series):
    """Determine if product is strip, profile, driver, or accessory"""
    combined = f"{str(item_name)} {str(category)} {str(series)}".lower()
    
    # LED Strips/Tapes
    if any(x in combined for x in ['strip light', 'led strip', 'smd', 'neon flex', 'cob strip']):
        if 'driver' not in combined and 'profile' not in combined:
            return 'led_strip'
    
    # Profiles/Channels
    if any(x in combined for x in ['profile', 'channel', 'aluminum', 'aluminium', 'extrusion']):
        return 'profile'
    
    # Drivers/Power Supplies
    if any(x in combined for x in ['driver', 'power supply', 'transformer', 'controller']):
        return 'driver'
    
    # Accessories
    if any(x in combined for x in ['end cap', 'mounting', 'clip', 'connector', 'accessory']):
        return 'accessory'
    
    # Wall Washers (complete fixtures)
    if 'wall washer' in combined:
        return 'fixture'
    
    return 'led_strip'  # default

def extract_voltage(input_val):
    """Extract voltage (12V, 24V, etc.)"""
    if not input_val:
        return None
    match = re.search(r'(\d+)V', str(input_val))
    if match:
        return f"{match.group(1)}V"
    return None

def extract_ip_rating(ip_val):
    """Extract IP rating"""
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

def extract_led_type(light_source):
    """Extract LED chip type"""
    if not light_source:
        return None
    source_str = str(light_source).upper()
    
    # SMD types
    for smd_type in ['5050', '5630', '3528', '2835', '3014']:
        if smd_type in source_str:
            return f"SMD {smd_type}"
    
    # COB
    if 'COB' in source_str:
        return 'COB LED'
    
    # Neon
    if 'NEON' in source_str:
        return 'Neon Flex'
    
    return light_source

def determine_application(category, range_val, ip_rating):
    """Determine primary application"""
    category_str = str(category).lower()
    range_str = str(range_val).lower()
    ip_str = str(ip_rating).lower()
    
    # Outdoor if high IP rating
    if 'ip6' in ip_str or 'outdoor' in range_str:
        return 'outdoor'
    
    # Specific applications
    if 'neon' in category_str:
        return 'hospitality'  # Neon often used for signage/decoration
    elif 'wall washer' in category_str:
        return 'museum-gallery'  # Wall washing for art/architecture
    elif 'cove' in category_str or 'indirect' in category_str:
        return 'office'
    
    return 'residential'  # Most strip lighting is residential/commercial

def map_to_collection(product_type, category):
    """Map to Lumibright collection"""
    category_str = str(category).lower()
    
    if product_type == 'led_strip':
        if 'neon' in category_str:
            return 'lumi-deco'  # Neon flex → decorative
        else:
            return 'lumi-flex'  # LED strips → flex collection
    elif product_type == 'profile':
        return 'lumi-sys'  # Profiles → system components
    elif product_type == 'driver':
        return 'lumi-tronix'  # Drivers → electronics
    elif product_type == 'fixture':
        return 'lumi-arc'  # Wall washers → architectural
    else:
        return 'lumi-flex'

def create_system_recommendations(product_type, voltage, power, ip_rating):
    """Generate compatible component recommendations"""
    recommendations = {
        'profiles': [],
        'drivers': [],
        'accessories': []
    }
    
    if product_type == 'led_strip':
        # Recommend profiles based on strip width
        recommendations['profiles'] = ['surface-profile', 'recessed-profile', 'corner-profile']
        
        # Recommend drivers based on voltage and power
        if voltage == '12V':
            recommendations['drivers'] = ['12v-driver-30w', '12v-driver-60w', '12v-driver-100w']
        elif voltage == '24V':
            recommendations['drivers'] = ['24v-driver-30w', '24v-driver-60w', '24v-driver-100w']
        
        # Accessories
        recommendations['accessories'] = ['end-caps', 'mounting-clips', 'connectors']
    
    return recommendations

# Read Excel file
print("Reading Lumiflex Excel file...")
df = pd.read_excel('/app/lumiflex_products.xlsx')

print(f"Total products in file: {len(df)}")
print("\nProcessing Lumiflex products...")

products_to_insert = []
processed = 0
skipped = 0

# Statistics
stats = {
    'led_strips': 0,
    'profiles': 0,
    'drivers': 0,
    'accessories': 0,
    'fixtures': 0
}

for idx, row in df.iterrows():
    try:
        # Skip disabled products
        if row.get('Disabled', 0) == 1:
            skipped += 1
            continue
        
        item_code = clean_value(row.get('Item Code'))
        if not item_code:
            skipped += 1
            continue
        
        # Determine product type
        product_type = determine_product_type(
            row.get('Item Name'),
            row.get('Category List'),
            row.get('Series Name')
        )
        
        stats[product_type] = stats.get(product_type, 0) + 1
        
        # Extract key specifications
        voltage = extract_voltage(row.get('Input'))
        ip_rating = extract_ip_rating(row.get('IP Rate'))
        led_type = extract_led_type(row.get('Light Source'))
        power = clean_value(row.get('Power'))
        power_numeric = extract_numeric(power)
        
        # Build product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'name': clean_value(row.get('Item Name')) or clean_value(row.get('Short Description')) or item_code,
            'short_description': clean_value(row.get('Short Description')),
            'description': clean_value(row.get('Description')),
            'brand': 'LUMIFLEX',
            'sub_brand': clean_value(row.get('Brand')) or 'LUMIFLEX',
            'series': clean_value(row.get('Series Name')),
            'category': clean_value(row.get('Category List')),
            
            # Product type classification
            'product_type': product_type,
            'is_component': product_type in ['led_strip', 'profile', 'driver', 'accessory'],
            'is_complete_fixture': product_type == 'fixture',
            
            # Technical specs
            'power': power,
            'power_numeric': power_numeric,
            'voltage': voltage,
            'lumen_output': clean_value(row.get('Lumen Output')),
            'lumen_numeric': extract_numeric(row.get('Lumen Output')),
            'color_temp': clean_value(row.get('Color Temp ')),
            'cri': clean_value(row.get('CRI')),
            'beam_angle': clean_value(row.get('Beam Angle')),
            'ip_rating': ip_rating,
            'led_type': led_type,
            'life_time': clean_value(row.get('Life Time')),
            'working_temp': clean_value(row.get('Working Temp')),
            
            # Physical specs
            'dimension': clean_value(row.get('Dimension')),
            'material': clean_value(row.get('Material')),
            'body_finish': clean_value(row.get('Body Finish')),
            
            # For strips
            'output_voltage': clean_value(row.get('Output Voltage')),
            'output_current': clean_value(row.get('Output Current')),
            
            # Warranty
            'warranty': clean_value(row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(row.get('Image')),
            'images': [clean_value(row.get('Image'))] if clean_value(row.get('Image')) else [],
            
            # Categorization
            'mounting_type': 'strip-tape',  # All Lumiflex products
            'application': determine_application(
                row.get('Category List'),
                row.get('Range'),
                ip_rating
            ),
            'collection': map_to_collection(product_type, row.get('Category List')),
            'range': clean_value(row.get('Range')),
            
            # System building
            'compatible_with': create_system_recommendations(
                product_type,
                voltage,
                power_numeric,
                ip_rating
            ),
            
            # Metadata
            'remarks': clean_value(row.get('Remarks')),
            'variant_of': clean_value(row.get('Variant Of')),
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'is_lumiflex': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 200 == 0:
            print(f"Processed {processed} products...")
        
    except Exception as e:
        print(f"Error processing row {idx}: {str(e)}")
        skipped += 1
        continue

print(f"\nProcessing complete!")
print(f"Total processed: {processed}")
print(f"Total skipped: {skipped}")

# Insert into MongoDB
if products_to_insert:
    print(f"\nInserting {len(products_to_insert)} Lumiflex products...")
    
    # Insert new products (don't delete existing - append to catalog)
    result = db.products.insert_many(products_to_insert)
    print(f"✓ Inserted {len(result.inserted_ids)} products successfully!")
    
    # Print statistics
    print("\n" + "="*70)
    print("LUMIFLEX PRODUCT STATISTICS")
    print("="*70)
    
    print("\nBy Product Type:")
    for ptype, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"  {ptype.replace('_', ' ').title()}: {count}")
    
    # Voltage distribution
    voltage_counts = {}
    for p in products_to_insert:
        v = p.get('voltage')
        if v:
            voltage_counts[v] = voltage_counts.get(v, 0) + 1
    
    print("\nBy Voltage:")
    for volt, count in sorted(voltage_counts.items()):
        print(f"  {volt}: {count}")
    
    # IP Rating distribution
    ip_counts = {}
    for p in products_to_insert:
        ip = p.get('ip_rating')
        if ip:
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
    
    print("\nBy IP Rating:")
    for ip, count in sorted(ip_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {ip}: {count}")
    
    # LED Type distribution
    led_counts = {}
    for p in products_to_insert:
        led = p.get('led_type')
        if led:
            led_counts[led] = led_counts.get(led, 0) + 1
    
    print("\nBy LED Type:")
    for led, count in sorted(led_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {led}: {count}")

print("\n✓ LUMIFLEX IMPORT COMPLETE!")
print("\nTotal products in database:", db.products.count_documents({}))
