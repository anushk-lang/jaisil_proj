"""
Catalogue #8 Deep Extraction — Magnetic_Modular_Lighting_System.pdf
Extracts:
1. Missing products → MongoDB
2. Application/lifestyle images → /product-images/ 
3. Product images → /product-images/
"""
import fitz
import re
import os
import uuid
from datetime import datetime, timezone
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["lumibright_cms"]

doc = fitz.open("/tmp/cat8.pdf")
output_dir = "/app/frontend/public/product-images"

# ─── 1. ADD MISSING PRODUCTS ───────────────────────────────────────

missing_products = [
    # CURVED MAGNETO / MAGNETO COMBO accessories (page 11)
    {"name": "MAGNETO COMBO LB0860 - FULL CIRCLE TRACK", "family": "MAGNETO COMBO", "sku": "LB0860",
     "component_type": "track", "sub_category": "FULL CIRCLE TRACK",
     "dimensions": "Ø900x39x76mm", "material": "Aluminium"},
    {"name": "MAGNETO COMBO LB0861 - 1/2 CURVED TRACK", "family": "MAGNETO COMBO", "sku": "LB0861",
     "component_type": "track", "sub_category": "1/2 CURVED TRACK",
     "dimensions": "Ø900x39x76mm", "material": "Aluminium"},
    {"name": "MAGNETO COMBO LB0862 - 1/4 CURVED TRACK", "family": "MAGNETO COMBO", "sku": "LB0862",
     "component_type": "track", "sub_category": "1/4 CURVED TRACK",
     "dimensions": "Ø900x39x76mm", "material": "Aluminium"},
    {"name": "MAGNETO COMBO LB0863 - CURVED CORNER CONNECTOR 1/8", "family": "MAGNETO COMBO", "sku": "LB0863",
     "component_type": "connector", "sub_category": "CURVED CORNER CONNECTOR",
     "dimensions": "Ø900x39x76mm", "material": "Aluminium"},
    {"name": "MAGNETO COMBO LB0864 - PENDANT MOUNTING KIT", "family": "MAGNETO COMBO", "sku": "LB0864",
     "component_type": "accessory", "sub_category": "PENDANT MOUNTING KIT",
     "dimensions": "Ø80mm", "material": "Aluminium"},

    # OMNIA magnetic lights (pages 21-34)
    {"name": "OMNIA LBMG341 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG341",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG342 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG342",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "wattage": "7W", "input_voltage": "48VDC", "beam_angle": "15°,24°,36°",
     "cct": "2700K,3000K,4000K,6000K", "finish": "Black,White,Grey,Brown",
     "dimensions": "Ø300mm", "cri": ">80", "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG343 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG343",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG344 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG344",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "wattage": "5W", "input_voltage": "48VDC", "beam_angle": "15°,24°,36°",
     "cct": "3000K", "finish": "Red,Black", "dimensions": "Ø79x120mm",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG345 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG345",
     "component_type": "linear_light", "sub_category": "MAGNETIC LINEAR",
     "wattage": "10W", "input_voltage": "48VDC", "beam_angle": "100°",
     "cct": "3000K", "finish": "Gold", "dimensions": "Ø100mm",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG347 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG347",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum"},
    {"name": "OMNIA LBMG361 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG361",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "wattage": "6W", "input_voltage": "48VDC", "beam_angle": "40°",
     "cct": "3000K", "finish": "Black,White,Grey", "dimensions": "Ø75xH90mm",
     "cri": ">90", "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG362 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG362",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG363 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG363",
     "component_type": "pendant_light", "sub_category": "MAGNETIC PENDANT",
     "wattage": "5W", "input_voltage": "48VDC", "cct": "3000K",
     "lumens": "700lm", "finish": "Black,Golden", "dimensions": "Ø117x103",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG364 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG364",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "wattage": "6W", "input_voltage": "48VDC", "beam_angle": "40°",
     "cct": "3000K", "finish": "Black,White,Grey", "dimensions": "Ø80xH98mm",
     "cri": ">90", "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG365 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG365",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG366 - MAGNETIC PENDANT", "family": "OMNIA", "sku": "LBMG366",
     "component_type": "pendant_light", "sub_category": "MAGNETIC PENDANT",
     "wattage": "9W", "input_voltage": "220-240V", "lumens": "700lm",
     "beam_angle": "15°,24°,36°", "cct": "2700K,3000K,4000K,6000K",
     "finish": "Black,White", "shade_finish": "Clear,Smoky,Grey",
     "material": "Die-casting aluminum+Glass", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG367 - MAGNETIC PENDANT", "family": "OMNIA", "sku": "LBMG367",
     "component_type": "pendant_light", "sub_category": "MAGNETIC PENDANT",
     "wattage": "5W", "input_voltage": "48VDC", "cct": "3000K",
     "finish": "Black,Golden", "dimensions": "Ø100x130",
     "cri": ">90", "material": "Die-casting aluminum+Glass", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG368 - MAGNETIC PENDANT", "family": "OMNIA", "sku": "LBMG368",
     "component_type": "pendant_light", "sub_category": "MAGNETIC PENDANT",
     "wattage": "5W", "input_voltage": "220-240V", "lumens": "450lm",
     "beam_angle": "15°,24°,36°", "cct": "2700K,3000K,4000K,6000K",
     "finish": "Black,White", "shade_finish": "Clear,Smoky,Grey,Amber",
     "material": "Die-casting aluminum+Glass", "led_source": "CREE LED"},
    {"name": "OMNIA LBMG370 - MAGNETIC LIGHT", "family": "OMNIA", "sku": "LBMG370",
     "component_type": "spot_light", "sub_category": "MAGNETIC SPOT",
     "material": "Die-casting aluminum", "led_source": "CREE LED"},
]

inserted = 0
for prod in missing_products:
    existing = db.products.find_one({"name": {"$regex": prod["sku"], "$options": "i"}})
    if not existing:
        prod["product_id"] = str(uuid.uuid4())
        prod["created_at"] = datetime.now(timezone.utc).isoformat()
        prod["source"] = "catalogue_8_extraction"
        prod["category"] = "Systems"
        prod["sub_object_class"] = "Magnetic Systems"
        db.products.insert_one(prod)
        inserted += 1
        print(f"  INSERTED: {prod['name']}")
    else:
        print(f"  EXISTS: {prod['name']}")

print(f"\nTotal inserted: {inserted}")

# ─── 2. FIX MAGNETO COMBO CLASSIFICATION ──────────────────────────

print("\n=== Fixing MAGNETO COMBO component_type ===")
unclassified = list(db.products.find(
    {"family": "MAGNETO COMBO", "component_type": None},
    {"_id": 1, "name": 1}
))
for p in unclassified:
    name = p.get("name", "").upper()
    comp_type = "accessory"
    if "TRACK" in name:
        comp_type = "track"
    elif "CONNECTOR" in name:
        comp_type = "connector"
    elif "DRIVER" in name:
        comp_type = "driver"
    elif "LIGHT" in name or "SPOT" in name or "LED" in name:
        comp_type = "spot_light"
    db.products.update_one({"_id": p["_id"]}, {"$set": {"component_type": comp_type}})
    print(f"  Fixed: {p['name'][:50]} -> {comp_type}")

# ─── 3. FIX SLIMPSY CLASSIFICATION ────────────────────────────────

print("\n=== Fixing SLIMPSY component_type ===")
unclassified = list(db.products.find(
    {"family": "SLIMPSY", "component_type": None},
    {"_id": 1, "name": 1}
))
fixed_slim = 0
for p in unclassified:
    name = p.get("name", "").upper()
    comp_type = "spot_light"  # default for magnetic lights
    if "TRACK" in name:
        comp_type = "track"
    elif "CONNECTOR" in name or "JOINT" in name:
        comp_type = "connector"
    elif "DRIVER" in name or "POWER" in name:
        comp_type = "driver"
    elif "ACCESSORY" in name or "ACCESSORIES" in name:
        comp_type = "accessory"
    elif "END CAP" in name:
        comp_type = "end_cap"
    elif "LINEAR" in name:
        comp_type = "linear_light"
    elif "PENDANT" in name:
        comp_type = "pendant_light"
    db.products.update_one({"_id": p["_id"]}, {"$set": {"component_type": comp_type}})
    fixed_slim += 1
print(f"  Fixed {fixed_slim} SLIMPSY products")

# ─── 4. EXTRACT APPLICATION IMAGES ────────────────────────────────

print("\n=== Extracting Application Images ===")

# Lifestyle/application pages per family section
app_pages = {
    "CURVED_MAGNETO": [3, 10, 12, 13],
    "MAGNETO_COMBO": [12, 13],
    "OMNIA": [16, 20, 23, 26, 30, 35],
    "SLIMPSY": [41, 42, 43],
    "TAZYIN": [53, 54, 55, 56, 65, 69, 71],
}

for section, pages in app_pages.items():
    img_num = 1
    for page_idx in pages:
        if page_idx > doc.page_count:
            continue
        page = doc[page_idx - 1]
        images = page.get_images(full=True)
        
        for img_idx, img_info in enumerate(images):
            xref = img_info[0]
            try:
                pix = fitz.Pixmap(doc, xref)
                # Only large images (application photos)
                if pix.width >= 500 and pix.height >= 400:
                    if pix.n > 4 or pix.n == 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    
                    filename = f"{section}_app_{img_num}.jpeg"
                    filepath = os.path.join(output_dir, filename)
                    pix.save(filepath)
                    size_kb = os.path.getsize(filepath) // 1024
                    print(f"  {section} p{page_idx}: {pix.width}x{pix.height} ({size_kb}KB) -> {filename}")
                    img_num += 1
                pix = None
            except:
                pass

# ─── 5. EXTRACT PRODUCT IMAGES ────────────────────────────────────

print("\n=== Extracting Product Images for Missing Products ===")

# Pages with missing product specs
product_pages = {
    11: "MAGNETO_COMBO",
    21: "OMNIA", 22: "OMNIA", 24: "OMNIA",
    31: "OMNIA", 33: "OMNIA", 34: "OMNIA",
}

for page_num, family in product_pages.items():
    page = doc[page_num - 1]
    images = page.get_images(full=True)
    
    for img_idx, img_info in enumerate(images):
        xref = img_info[0]
        try:
            pix = fitz.Pixmap(doc, xref)
            if pix.width >= 100 and pix.height >= 100:
                if pix.n > 4 or pix.n == 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                filename = f"{family}_p{page_num}_{img_idx}.png"
                filepath = os.path.join(output_dir, filename)
                pix.save(filepath)
                size_kb = os.path.getsize(filepath) // 1024
                if size_kb > 5:  # Skip tiny icons
                    print(f"  {family} p{page_num}: {pix.width}x{pix.height} ({size_kb}KB) -> {filename}")
                else:
                    os.remove(filepath)
            pix = None
        except:
            pass

doc.close()
print("\n=== EXTRACTION COMPLETE ===")
