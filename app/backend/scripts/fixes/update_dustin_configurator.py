#!/usr/bin/env python3
"""
Update DUSTIN LA1163 product with complete configurator options and SKUs
Color options: 3000K, 4000K, RGB, RGBW, Tunable White
"""
import asyncio
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def main():
    """Add comprehensive configurator and SKU variants for DUSTIN LA1163"""
    
    mongo_url = os.getenv('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    product_id = "68813923-06c4-4b93-9eba-8e286826a488"
    base_code = "LA1163"
    
    # Define all configuration options
    configurator = {
        "order_code_template": "{base}.{type}.{cct}.{finish}.{length}",
        "options": {
            "light_type": ["W", "RGB", "RGBW", "TW"],  # W=White, RGB, RGBW, TW=Tunable White
            "color_temperature": ["3000K", "4000K", "TW", "RGB", "RGBW"],
            "body_finish": ["SSS", "WWH", "WBK"],  # Stainless Steel, White, Black
            "length": ["1000mm", "500mm", "1500mm"]
        },
        "option_labels": {
            "light_type": "Light Type",
            "color_temperature": "Color Temperature / Mode",
            "body_finish": "Body Finish",
            "length": "Length"
        },
        "option_descriptions": {
            "W": "Single White LED (3000K or 4000K)",
            "RGB": "RGB Color Changing",
            "RGBW": "RGBW with White + Colors",
            "TW": "Tunable White (2700K-6500K)",
            "SSS": "Stainless Steel (Marine Grade)",
            "WWH": "Powder Coated White",
            "WBK": "Powder Coated Black"
        }
    }
    
    # Generate comprehensive SKU list
    skus = []
    
    # White light variants (3000K, 4000K)
    for cct in ["830", "840"]:  # 830 = 3000K CRI 80, 840 = 4000K CRI 80
        for finish in ["SSS", "WWH", "WBK"]:
            for length in ["050", "100", "150"]:  # 500mm, 1000mm, 1500mm
                sku_code = f"{base_code}.W.{cct}.{finish}.{length}"
                skus.append({
                    "sku_code": sku_code,
                    "sku": sku_code,
                    "variants": {
                        "type": "White LED",
                        "cct": f"{cct[1:]}00K",
                        "cri": "80+",
                        "finish": finish,
                        "length": f"{int(length)*10}mm"
                    },
                    "specifications": {
                        "cct": f"{cct[1:]}00K",
                        "cri": "80+",
                        "beam_angle": "110°",
                        "finish": finish,
                        "dimension": f"L{int(length)*10}xW36x60mm",
                        "input": "24VDC",
                        "ip_rating": "IP67",
                        "power": f"{int(length)*10//100}W"
                    }
                })
    
    # RGB variants
    for finish in ["SSS", "WWH", "WBK"]:
        for length in ["050", "100", "150"]:
            sku_code = f"{base_code}.RGB.000.{finish}.{length}"
            skus.append({
                "sku_code": sku_code,
                "sku": sku_code,
                "variants": {
                    "type": "RGB Color Changing",
                    "cct": "RGB",
                    "finish": finish,
                    "length": f"{int(length)*10}mm"
                },
                "specifications": {
                    "cct": "RGB (16.7M Colors)",
                    "cri": "N/A",
                    "beam_angle": "110°",
                    "finish": finish,
                    "dimension": f"L{int(length)*10}xW36x60mm",
                    "input": "24VDC",
                    "ip_rating": "IP67",
                    "power": f"{int(length)*10//100}W"
                }
            })
    
    # RGBW variants
    for finish in ["SSS", "WWH", "WBK"]:
        for length in ["050", "100", "150"]:
            sku_code = f"{base_code}.RGBW.000.{finish}.{length}"
            skus.append({
                "sku_code": sku_code,
                "sku": sku_code,
                "variants": {
                    "type": "RGBW + White",
                    "cct": "RGBW",
                    "finish": finish,
                    "length": f"{int(length)*10}mm"
                },
                "specifications": {
                    "cct": "RGBW + 3000K White",
                    "cri": "80+ (White mode)",
                    "beam_angle": "110°",
                    "finish": finish,
                    "dimension": f"L{int(length)*10}xW36x60mm",
                    "input": "24VDC",
                    "ip_rating": "IP67",
                    "power": f"{int(length)*10//100 + 2}W"
                }
            })
    
    # Tunable White variants
    for finish in ["SSS", "WWH", "WBK"]:
        for length in ["050", "100", "150"]:
            sku_code = f"{base_code}.TW.000.{finish}.{length}"
            skus.append({
                "sku_code": sku_code,
                "sku": sku_code,
                "variants": {
                    "type": "Tunable White",
                    "cct": "2700K-6500K",
                    "finish": finish,
                    "length": f"{int(length)*10}mm"
                },
                "specifications": {
                    "cct": "Tunable White (2700K-6500K)",
                    "cri": "90+",
                    "beam_angle": "110°",
                    "finish": finish,
                    "dimension": f"L{int(length)*10}xW36x60mm",
                    "input": "24VDC",
                    "ip_rating": "IP67",
                    "power": f"{int(length)*10//100 + 1}W"
                }
            })
    
    print(f"Generated {len(skus)} SKU variants")
    
    # Update product in database
    update_data = {
        "configurator": configurator,
        "skus": skus,
        "sku_count": len(skus),
        "total_configurations": len(skus),
        "available_skus": [sku["sku_code"] for sku in skus],
        # Update base specifications to reflect full capabilities
        "color_temp": "3000K / 4000K / RGB / RGBW / Tunable White",
        "cri": "80+ / 90+ (depending on type)"
    }
    
    result = await db.products.update_one(
        {"product_id": product_id},
        {"$set": update_data}
    )
    
    print(f"\n✅ Product updated:")
    print(f"   - Matched: {result.matched_count}")
    print(f"   - Modified: {result.modified_count}")
    print(f"   - Total SKUs: {len(skus)}")
    print(f"   - Color options: 3000K, 4000K, RGB, RGBW, Tunable White")
    print(f"   - Finishes: Stainless Steel, White, Black")
    print(f"   - Lengths: 500mm, 1000mm, 1500mm")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(main())
