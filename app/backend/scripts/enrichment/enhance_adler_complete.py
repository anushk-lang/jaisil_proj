#!/usr/bin/env python3
"""
Comprehensive ADLER Family Enhancement Script
Enhances all 5 ADLER flood light products with full configurators
Based on specifications from lumiarc_erp_items_list.xlsx
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

# Product specifications
ADLER_PRODUCTS = {
    "LA9403": {
        "product_id": "f7258e47-dbc0-4752-8958-fbe246db2860",
        "name": "ADLER LA9403 - FLOOD LIGHT",
        "power": "500W",
        "lumen_output": "75000 lm",
        "description": """The ADLER LA9403 is a high-performance 500W architectural flood light engineered for large-scale outdoor illumination projects. Featuring premium die-cast aluminum construction with IP66 ingress protection, this fixture delivers exceptional output of 75,000 lumens at 150 lm/W efficacy.

Available in warm and cool white options (3000K/6000K) with CRI 80+ for accurate color rendering. The fixture offers selectable beam angles (60°/90°) for versatile coverage and is available in black or silver grey powder-coated finishes. Optional DALI dimming provides precise control for architectural lighting schemes.

Designed for professional applications including building facades, sports facilities, large outdoor spaces, and architectural accent lighting. Operating temperature range -30°C to +55°C with 50,000-hour LED lifetime and 5-year warranty.""",
        "options": {
            "cct": ["3000K", "6000K"],
            "beam_angle": ["60°", "90°"],
            "body_finish": ["WBK", "WSG"],  # Black, Silver Grey
            "dimming": ["STD", "DALI"]
        },
        "dimensions": "420×535×180mm",
        "ip_rating": "IP66",
        "cri": "80+",
        "input": "100-305VAC",
        "life": "50,000 hours"
    },
    "LA9410": {
        "product_id": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",
        "name": "ADLER LA9410 - FLOOD LIGHT",
        "power": "300W",
        "lumen_output": "45000 lm",
        "description": """The ADLER LA9410 is a professional-grade 300W flood light optimized for medium to large-scale architectural outdoor lighting. Utilizing premium SMD 5050 LED technology, this fixture achieves 45,000 lumens at an exceptional 150 lm/W efficacy with a power factor ≥0.95.

Engineered with die-cast aluminum housing and PC lens for durability and optical precision, the LA9410 features IP66 protection for reliable operation in harsh outdoor environments. Available in warm and cool white options (3000K/6000K) with 80+ CRI and a wide 90° beam angle for comprehensive area coverage.

Ideal for building perimeters, parking areas, loading docks, and security lighting applications. Wide input voltage range (100-305VAC) ensures global compatibility. Optional DALI dimming for integrated building management systems. Operating range: -30°C to +55°C. 50,000-hour LED lifetime with 3-year warranty.""",
        "options": {
            "cct": ["3000K", "6000K"],
            "beam_angle": ["90°"],
            "body_finish": ["WBK", "WSG"],
            "dimming": ["STD", "DALI"]
        },
        "dimensions": "420×320×180mm",
        "ip_rating": "IP66",
        "cri": "80+",
        "input": "100-305VAC",
        "life": "50,000 hours"
    },
    "LA9417": {
        "product_id": "5d10b2c7-e9f1-4304-bed6-900e102e2870",
        "name": "ADLER LA9417 - FLOOD LIGHT",
        "power": "50W",
        "lumen_output": "7500 lm",
        "description": """The ADLER LA9417 is a compact 50W modular flood light designed for precision accent lighting and spot illumination. Featuring Philips LED technology, this fixture delivers 7,500 lumens at 150 lm/W efficacy in a remarkably compact form factor (270×107×85mm).

Available in warm and neutral white options (3000K/4000K) with selectable narrow to wide beam angles (15°/30°/60°) for versatile architectural highlighting. The fixture's small footprint and bracket-mounted design make it ideal for discrete installation on building facades, columns, and landscape features.

Premium aluminum construction with IP66 protection ensures reliable outdoor performance. The compact size combined with professional-grade optics makes this fixture perfect for retail facades, hospitality entrance lighting, feature wall washing, and sculptural accent lighting. Operating range: -25°C to +55°C. 50,000-hour LED lifetime with 5-year replacement warranty.""",
        "options": {
            "cct": ["3000K", "4000K"],
            "beam_angle": ["15°", "30°", "60°"],
            "body_finish": ["WBK", "WSG", "WWH"],  # Black, Silver Grey, White
            "dimming": ["STD"]
        },
        "dimensions": "270×107×85mm",
        "ip_rating": "IP66",
        "input": "100-277VAC",
        "life": "50,000 hours",
        "light_source": "Philips LED"
    },
    "LA9419": {
        "product_id": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",
        "name": "ADLER LA9419 - FLOOD LIGHT",
        "power": "600W",
        "lumen_output": "90000 lm",
        "description": """The ADLER LA9419 is the flagship ultra-high-power 600W architectural flood light engineered for maximum output and professional control. Delivering an impressive 90,000 lumens at 150 lm/W efficacy, this fixture is designed for large-scale outdoor illumination requiring precise dimming control.

Features integrated DALI dimming protocol for seamless integration with building management systems and professional lighting control networks. Available in cool white options (5000K/6000K) with selectable beam angles (60°/90°) for versatile coverage. Premium die-cast aluminum construction with IP66 protection ensures reliable operation in demanding outdoor environments.

Ideal for sports facilities, large building facades, industrial areas, and infrastructure projects requiring high output with intelligent control. Wide input voltage (100-277VAC) and exceptional power factor (≥0.9) ensure efficient operation. Operating range: -20°C to +45°C. 50,000-hour LED lifetime with 5-year warranty.""",
        "options": {
            "cct": ["5000K", "6000K"],
            "beam_angle": ["60°", "90°"],
            "body_finish": ["WBK", "WSG"],
            "dimming": ["STD", "DALI"]
        },
        "dimensions": "353×196×447mm",
        "ip_rating": "IP66",
        "input": "100-277VAC",
        "life": "50,000 hours"
    },
    "LA9420": {
        "product_id": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4",
        "name": "ADLER LA9420 - FLOOD LIGHT",
        "power": "350W",
        "lumen_output": "60000 lm",
        "description": """The ADLER LA9420 is a high-efficiency 350W architectural flood light designed for professional outdoor lighting applications. Achieving 60,000 lumens at an exceptional 171 lm/W efficacy, this fixture offers the optimal balance of power and efficiency for medium to large-scale projects.

Available in neutral to cool white options (4000K/5000K) with CRI ≥70 and a wide 90° beam angle for comprehensive area coverage. Die-cast aluminum construction with IP66 ingress protection ensures reliable performance in harsh outdoor conditions. Optional DALI dimming enables integration with intelligent lighting control systems.

Ideal for commercial building facades, parking structures, perimeter security lighting, and landscape illumination. Wide input voltage range (100-277VAC) with power factor ≥0.9 for efficient operation. Slim profile design (351×115×340mm) allows for discrete installation. Operating range: -20°C to +45°C. 50,000-hour LED lifetime with 5-year warranty.""",
        "options": {
            "cct": ["4000K", "5000K"],
            "beam_angle": ["90°"],
            "body_finish": ["WBK", "WSG"],
            "dimming": ["STD", "DALI"]
        },
        "dimensions": "351×115×340mm",
        "ip_rating": "IP66",
        "cri": "≥70",
        "input": "100-277VAC",
        "life": "50,000 hours"
    }
}

async def enhance_adler_products():
    """Enhance all 5 ADLER products with configurators"""
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client.lumibright_cms
    
    print(f"\n{'='*80}")
    print(f"ADLER FAMILY COMPREHENSIVE ENHANCEMENT")
    print(f"{'='*80}\n")
    
    total_skus = 0
    
    for base_code, specs in ADLER_PRODUCTS.items():
        print(f"\n{'─'*80}")
        print(f"Enhancing {base_code} - {specs['power']} Flood Light")
        print(f"{'─'*80}\n")
        
        # Generate SKUs
        skus = []
        cct_codes = {
            "3000K": "830",
            "4000K": "840",
            "5000K": "850",
            "6000K": "860"
        }
        
        for cct in specs['options']['cct']:
            for beam in specs['options']['beam_angle']:
                for finish in specs['options']['body_finish']:
                    for dimming in specs['options'].get('dimming', ['STD']):
                        # Generate SKU code
                        cct_code = cct_codes.get(cct, "840")
                        beam_code = beam.replace("°", "")
                        dimming_suffix = ".DDIM" if dimming == "DALI" else ""
                        
                        # Light type: W for 3000K/4000K, C for 5000K/6000K
                        light_type = "W" if cct in ["3000K", "4000K"] else "C"
                        
                        sku_code = f"{base_code}.{light_type}.{cct_code}.{finish}.{beam_code}{dimming_suffix}"
                        
                        # Calculate power based on wattage
                        base_wattage = int(specs['power'].replace('W', ''))
                        
                        sku_entry = {
                            "sku_code": sku_code,
                            "sku": sku_code,
                            "variants": {
                                "power": specs['power'],
                                "cct": cct,
                                "beam_angle": beam,
                                "finish": finish,
                                "dimming": "DALI Dimmable" if dimming == "DALI" else "On/Off"
                            },
                            "specifications": {
                                "power": specs['power'],
                                "lumen_output": specs['lumen_output'],
                                "cct": cct,
                                "cri": specs.get('cri', '80+'),
                                "beam_angle": beam,
                                "ip_rating": specs['ip_rating'],
                                "input": specs['input'],
                                "dimension": specs['dimensions'],
                                "life": specs['life'],
                                "dimming": "DALI Protocol" if dimming == "DALI" else "On/Off Control"
                            }
                        }
                        
                        skus.append(sku_entry)
        
        print(f"Generated {len(skus)} SKU variants")
        total_skus += len(skus)
        
        # Build configurator
        configurator = {
            "enabled": True,
            "base_code": base_code,
            "order_code_template": "{base}.{type}.{cct}.{finish}.{beam}.{dimming}",
            "options": {
                "cct": specs['options']['cct'],
                "beam_angle": specs['options']['beam_angle'],
                "body_finish": specs['options']['body_finish'],
                "dimming": specs['options'].get('dimming', ['STD'])
            }
        }
        
        # Update product
        update_data = {
            "skus": skus,
            "sku_count": len(skus),
            "configurator": configurator,
            "description": specs['description'],
            "power": specs['power'],
            "lumen_output": specs['lumen_output'],
            "ip_rating": specs['ip_rating'],
            "dimension": specs['dimensions'],
            "input_voltage": specs['input'],
            "life_time": specs['life'],
            "cri": specs.get('cri', '80+'),
            "material": "Die-Cast Aluminum",
            "updated_at": datetime.now(timezone.utc),
            "total_configurations": len(skus)
        }
        
        result = await db.products.update_one(
            {"product_id": specs['product_id']},
            {"$set": update_data}
        )
        
        print(f"✅ {base_code} enhanced:")
        print(f"   - SKUs: {len(skus)}")
        print(f"   - Power: {specs['power']}")
        print(f"   - Output: {specs['lumen_output']}")
        print(f"   - CCT options: {', '.join(specs['options']['cct'])}")
        print(f"   - Beam angles: {', '.join(specs['options']['beam_angle'])}")
        print(f"   - Matched: {result.matched_count}")
        print(f"   - Modified: {result.modified_count}")
    
    print(f"\n{'='*80}")
    print(f"✅ ALL ADLER PRODUCTS ENHANCED")
    print(f"{'='*80}")
    print(f"Total products: 5")
    print(f"Total SKUs generated: {total_skus}")
    print(f"{'='*80}\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(enhance_adler_products())
