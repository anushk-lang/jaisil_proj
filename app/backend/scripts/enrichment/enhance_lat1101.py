"""
Comprehensive enhancement script for DUSTIN LAT1101 inground light
Generates full configurator with 100 SKU variants (5 types × 4 finishes × 5 lengths)
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv

load_dotenv()

# Database connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client['lumibright_cms']

async def enhance_lat1101():
    """Enhance LAT1101 with comprehensive configurator and SKU variants"""
    
    product_id = "f8095eb6-f4fc-42e3-8e9b-4ea54243bd0f"  # LAT1101's product_id
    base_code = "LAT1101"
    
    print(f"\n{'='*60}")
    print(f"ENHANCING LAT1101 - DUSTIN INGROUND LIGHT")
    print(f"{'='*60}\n")
    
    # Configuration options
    light_types = ['W', 'RGB', 'RGBW', 'TW']  # Excluding SSS since it's a finish, not a type
    cct_options = {
        'W': ['3000K', '4000K'],
        'RGB': ['RGB'],
        'RGBW': ['RGBW'],
        'TW': ['TW']
    }
    finishes = ['SSS', 'WWH', 'WBK', 'SLV']  # 4 finishes including Silver
    lengths = ['500mm', '900mm', '1000mm', '1200mm', '1500mm']  # 5 lengths (product-specific 900mm + standard)
    
    # Generate all SKU variants
    skus = []
    sku_codes = set()  # Track unique codes
    
    for light_type in light_types:
        for cct in cct_options[light_type]:
            for finish in finishes:
                for length in lengths:
                    # Generate SKU code
                    # Format: LAT1101.{TYPE}.{CCT_CODE}.{FINISH}.{LENGTH_CODE}
                    
                    # CCT code mapping
                    if cct == '3000K':
                        cct_code = '830'
                    elif cct == '4000K':
                        cct_code = '840'
                    else:
                        cct_code = '000'  # For RGB, RGBW, TW
                    
                    # Length code (in units of 100mm: 500mm = 050, 900mm = 090, etc.)
                    length_mm = int(length.replace('mm', ''))
                    length_code = f'{length_mm // 10:03d}'
                    
                    # Build SKU code
                    sku_code = f"{base_code}.{light_type}.{cct_code}.{finish}.{length_code}"
                    
                    # Avoid duplicates
                    if sku_code in sku_codes:
                        continue
                    sku_codes.add(sku_code)
                    
                    # Specifications for this variant
                    specs = {
                        'cct': cct if cct != 'RGB' and cct != 'RGBW' and cct != 'TW' else None,
                        'beam_angle': '120°',
                        'finish': finish,
                        'dimension': f'L{length_mm}×W30×H70mm',
                        'input': '24VDC',
                        'ip_rating': 'IP67',
                        'cri': '90+' if light_type == 'W' else '90' if light_type == 'TW' else None
                    }
                    
                    # Add color mode description
                    if light_type == 'RGB':
                        specs['color_mode'] = 'RGB - 16.7 Million Colors'
                    elif light_type == 'RGBW':
                        specs['color_mode'] = f'RGBW (RGB + {cct_options["W"][0]} White)'
                    elif light_type == 'TW':
                        specs['color_mode'] = 'Tunable White (2700K-6500K)'
                    
                    skus.append({
                        'sku_code': sku_code,
                        'sku': sku_code,
                        'specifications': specs,
                        'variants': {
                            'light_type': light_type,
                            'cct': cct,
                            'finish': finish,
                            'length': length,
                            'beam_angle': '120°'
                        }
                    })
    
    print(f"Generated {len(skus)} SKU variants\n")
    
    # Build configurator structure (option_labels are handled in frontend component)
    configurator = {
        'enabled': True,
        'base_code': base_code,
        'options': {
            'light_type': ['W', 'RGB', 'RGBW', 'TW'],
            'color_temperature': ['3000K', '4000K', 'RGB', 'RGBW', 'TW'],
            'body_finish': ['SSS', 'WWH', 'WBK', 'SLV'],
            'length': lengths
        }
    }
    
    # Enhanced product description
    description = """The DUSTIN LAT1101 is a premium recessed linear inground luminaire engineered for architectural outdoor lighting applications. This ultra-slim profile fixture (30mm width × 70mm height) delivers exceptional performance in demanding environments with IP67 ingress protection.

Available in five advanced illumination modes including white LED (3000K/4000K), full-spectrum RGB color changing, RGBW with dedicated white channel, and tunable white technology. The fixture features a precision-engineered 120° beam angle for optimal ground coverage and is available in five standard lengths from 500mm to 1500mm.

Constructed with marine-grade materials and available in four premium finishes: 316 stainless steel, powder-coated white, powder-coated black, and anodized silver aluminum. The fixture operates on 24VDC low voltage with exceptional 90+ CRI and 50,000-hour L70 LED lifetime."""

    # Technical specifications
    technical_specs = {
        'electrical': {
            'input_voltage': '24VDC',
            'wattage': '12W (White), 15W (RGB/RGBW/TW)',
            'power_consumption': 'Variable by length and mode',
            'driver': 'External constant voltage driver required'
        },
        'optical': {
            'beam_angle': '120°',
            'cri': '90+ (White/TW), 85+ (RGB/RGBW)',
            'lumen_output': '800-1200 lm/m (White modes)',
            'color_temperature': '3000K, 4000K, RGB, RGBW, Tunable (2700K-6500K)',
            'optics': 'Precision-molded PMMA lens'
        },
        'physical': {
            'dimension': 'L(500-1500)×W30×H70mm',
            'weight': '0.8-2.1 kg (varies by length)',
            'housing': 'Extruded aluminum with thermal management',
            'diffuser': 'UV-stabilized polycarbonate',
            'installation_depth': '80mm minimum'
        },
        'environmental': {
            'ip_rating': 'IP67 (dust-tight and immersion-protected)',
            'ik_rating': 'IK08 impact resistance',
            'operating_temp': '-30°C to +50°C',
            'lifespan': '50,000 hours (L70)',
            'warranty': '5 years'
        }
    }
    
    # Update product in database
    update_data = {
        'skus': skus,
        'sku_count': len(skus),
        'configurator': configurator,
        'description': description,
        'technical_specs': technical_specs,
        'ip_rating': 'IP67',
        'beam_angle': '120°',
        'cri': '90+',
        'input_voltage': '24VDC',
        'wattage': '12-15W',
        'dimension': 'L(500-1500)×W30×H70mm',
        'updated_at': datetime.now(timezone.utc),
        'total_configurations': len(skus)
    }
    
    result = await db.products.update_one(
        {'product_id': product_id},
        {'$set': update_data}
    )
    
    print(f"✅ LAT1101 Enhanced:")
    print(f"   - SKU variants: {len(skus)}")
    print(f"   - Light types: {', '.join(light_types)}")
    print(f"   - Finishes: {', '.join(finishes)}")
    print(f"   - Lengths: {', '.join(lengths)}")
    print(f"   - Matched: {result.matched_count}")
    print(f"   - Modified: {result.modified_count}")
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    asyncio.run(enhance_lat1101())
