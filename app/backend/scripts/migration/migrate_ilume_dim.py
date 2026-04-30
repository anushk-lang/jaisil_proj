"""
ILUME-DIM Magnetic System Migration
- Normalizes all ILUME family names to "ILUME-DIM"
- Updates/creates products from Excel with proper categorization
- Sets mounting types, sub-categories, component types for configurator
"""
import openpyxl
import pymongo
from datetime import datetime, timezone
import uuid
import re
from collections import defaultdict

client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["lumibright_cms"]
products = db["products"]

def clean(val):
    if val is None: return None
    s = str(val).strip()
    return s if s and s.lower() not in ('na', 'n/a', 'none', '-', '') else None

def parse_excel():
    wb = openpyxl.load_workbook('/app/magnetic_ilume.xlsx')
    ws = wb['Sheet1']
    headers = [cell.value for cell in ws[1]]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(headers, row))
        if d.get('ID'):
            rows.append(d)
    return rows

def get_component_type(cat, sub_cat, name):
    """Map Excel category to configurator component type"""
    cat_upper = (cat or '').upper()
    sub_upper = (sub_cat or '').upper()
    name_upper = (name or '').upper()
    
    if 'DRIVER' in cat_upper or 'POWER SUPPLY' in name_upper:
        return 'driver'
    if cat_upper == 'MAGNETIC LIGHT':
        if 'SPOT' in sub_upper:
            return 'spot_light'
        return 'linear_light'
    if 'TRACK' == cat_upper.replace('MAGNETIC ', '').strip():
        return 'track'
    if 'ACCESSOR' in cat_upper:
        if 'END CAP' in sub_upper: return 'end_cap'
        if 'CORNER' in sub_upper or 'CONNECTOR' in sub_upper:
            return 'connector'
        if 'SUSPENSION' in sub_upper: return 'suspension_kit'
        if 'FEEDER' in sub_upper: return 'feeder'
        if 'TRACK CONNECTOR' in sub_upper: return 'track_connector'
        return 'accessory'
    return 'other'

def get_mounting_slug(mounting):
    m = (mounting or '').lower()
    if 'recessed' in m: return 'magnetic-recessed'
    if 'surface' in m: return 'magnetic-surface'
    if 'suspended' in m: return 'magnetic-suspended'
    if 'track mounted' in m: return 'magnetic-track-mounted'
    return 'magnetic'

def build_product_from_group(art_no, parent_row, variant_rows, all_rows_for_art):
    """Build a properly structured product from parent + variants"""
    
    cat = clean(parent_row.get('Category List')) or 'MAGNETIC LIGHT'
    sub_cat = clean(parent_row.get('Sub Category List'))
    short_desc = clean(parent_row.get('Short Description'))
    name = short_desc or f"ILUME-DIM {art_no}"
    mounting = clean(parent_row.get('Mounting'))
    component_type = get_component_type(cat, sub_cat, name)
    
    # Build SKUs from variants
    skus = []
    body_finishes = set()
    color_temps = set()
    beam_angles = set()
    
    for v in variant_rows:
        bf = clean(v.get('Body Finish'))
        ct = clean(v.get('Color Temp'))
        ba = clean(v.get('Beam Angle'))
        
        sku = {
            "sku_code": v['ID'],
            "color_temperature": ct,
            "beam_angle": ba,
            "body_finish": bf,
            "cri": clean(v.get('CRI')),
            "ip_rating": clean(v.get('IP Rate')),
            "dimension": clean(v.get('Dimension')),
            "wattage": clean(v.get('Power')),
            "lumen_output": clean(v.get('Lumen Output')),
            "input_voltage": clean(v.get('Input')),
            "price": None,
        }
        skus.append(sku)
        if bf: body_finishes.add(bf)
        if ct: color_temps.add(ct)
        if ba: beam_angles.add(ba)
    
    # If no variants, add parent as single SKU
    if not skus:
        skus.append({
            "sku_code": art_no,
            "color_temperature": clean(parent_row.get('Color Temp')),
            "beam_angle": clean(parent_row.get('Beam Angle')),
            "body_finish": clean(parent_row.get('Body Finish')),
            "cri": clean(parent_row.get('CRI')),
            "ip_rating": clean(parent_row.get('IP Rate')),
            "dimension": clean(parent_row.get('Dimension')),
            "wattage": clean(parent_row.get('Power')),
            "lumen_output": clean(parent_row.get('Lumen Output')),
            "input_voltage": clean(parent_row.get('Input')),
            "price": None,
        })
    
    # Build configurator options
    configurator = {"options": {}, "option_labels": {}}
    if len(body_finishes) > 1:
        configurator["options"]["body_finish"] = sorted(body_finishes)
        configurator["option_labels"]["body_finish"] = "Body Finish"
    if len(color_temps) > 1:
        configurator["options"]["color_temperature"] = sorted(color_temps)
        configurator["option_labels"]["color_temperature"] = "Color Temperature"
    if len(beam_angles) > 1:
        configurator["options"]["beam_angle"] = sorted(beam_angles)
        configurator["option_labels"]["beam_angle"] = "Beam Angle"
    
    if not configurator["options"]:
        configurator = None
    
    # Get image from ERP
    image = clean(parent_row.get('Image'))
    
    # Determine product_type for systems API
    if component_type in ('linear_light', 'spot_light'):
        product_type = 'luminaire'
    elif component_type == 'track':
        product_type = 'track'
    elif component_type == 'driver':
        product_type = 'driver'
    elif component_type in ('connector', 'end_cap', 'track_connector'):
        product_type = 'connector'
    else:
        product_type = 'accessory'
    
    product = {
        "base_code": art_no,
        "sku": art_no,
        "name": name,
        "short_description": short_desc,
        "description": clean(parent_row.get('Description')) or short_desc,
        "brand": clean(parent_row.get('Brand')) or "LUMIBRIGHT",
        "series": "ILUME-DIM",
        "family": "ILUME-DIM",
        "category": cat,
        "category_slug": cat.lower().replace(' ', '-'),
        "sub_category": sub_cat,
        "sub_category_slug": (sub_cat or '').lower().replace(' ', '-').replace('°', '').replace('+', 'plus'),
        "collection_slug": "lumi-indoor",
        "collection_name": "LUMI INDOOR",
        "sub_brand": clean(parent_row.get('Sub Brand')) or "LUMIINDOOR",
        
        # Component classification for configurator
        "component_type": component_type,
        "product_type": product_type,
        
        # Mounting
        "mounting_type": mounting,
        "mounting_type_slug": get_mounting_slug(mounting),
        "mounting_types": [get_mounting_slug(mounting)] if mounting else ["magnetic"],
        
        # Specs
        "power": clean(parent_row.get('Power')),
        "ip_rating": clean(parent_row.get('IP Rate')),
        "dimension": clean(parent_row.get('Dimension')),
        "material": clean(parent_row.get('Material')),
        "cri": clean(parent_row.get('CRI')),
        "beam_angle": clean(parent_row.get('Beam Angle')),
        "input_voltage": clean(parent_row.get('Input')),
        "output_voltage": clean(parent_row.get('Output Voltage')),
        "output_current": clean(parent_row.get('Output Current')),
        "light_source": clean(parent_row.get('Light Source')),
        "lumen_output": clean(parent_row.get('Lumen Output')),
        "life_time": clean(parent_row.get('Life Time')),
        "power_factor": clean(parent_row.get('Power Factor')),
        "working_temp": clean(parent_row.get('Working Temp')),
        "warranty": clean(parent_row.get('Warranty ')),
        "warranty_type": clean(parent_row.get('Warranty Type ')),
        "remarks": clean(parent_row.get('Remarks')),
        "range": clean(parent_row.get('Range')) or "INDOOR",
        "suspended_length": clean(parent_row.get('Suspended Length')),
        
        # Images
        "image_url": image,
        "primary_image": image,
        "display_image": image,
        "images": [image] if image else [],
        
        # SKUs & configurator
        "skus": skus,
        "sku_count": len(skus),
        "configurator": configurator,
        "cct_options": sorted(color_temps) if color_temps else [],
        "body_finish_options": sorted(body_finishes) if body_finishes else [],
        "total_configurations": max(1, len(body_finishes)) * max(1, len(color_temps)) * max(1, len(beam_angles)),
        
        # Specs for API
        "base_specifications": {
            "category": cat,
            "series": "ILUME-DIM",
            "ip_rating": clean(parent_row.get('IP Rate')),
            "dimension": clean(parent_row.get('Dimension')),
            "material": clean(parent_row.get('Material')),
            "power": clean(parent_row.get('Power')),
        },
        
        # Searchable
        "searchable_name": f"ilume-dim {art_no} {name} {sub_cat or ''} {component_type}".lower(),
        
        # Flags
        "is_active": True,
        "is_accessory": component_type in ('connector', 'end_cap', 'track_connector', 'feeder', 'suspension_kit', 'accessory'),
        "merged_flat_products": True,
        "excel_import_date": datetime.now(timezone.utc).isoformat(),
        "system_name": "ILUME-DIM",
    }
    
    return product


def run_migration():
    rows = parse_excel()
    print(f"Loaded {len(rows)} rows from Excel")
    
    # Step 1: Normalize all existing ILUME family names
    ilume_variants = ["ILLUME", "ILLUME DIM", "ILLUME-DIM", "ILUME", "ILUME DIM", "ILUME-DIM"]
    normalized = 0
    for variant in ilume_variants:
        if variant == "ILUME-DIM":
            continue
        result = products.update_many(
            {"family": variant},
            {"$set": {"family": "ILUME-DIM"}}
        )
        normalized += result.modified_count
    print(f"Step 1: Normalized {normalized} products to family='ILUME-DIM'")
    
    # Step 2: Group Excel rows by parent (Art No / Variant Of)
    parents = {}
    variants_map = defaultdict(list)
    
    for row in rows:
        variant_of = row.get('Variant Of')
        if variant_of:
            variants_map[variant_of].append(row)
        else:
            parents[row['ID']] = row
    
    print(f"Step 2: Found {len(parents)} parents, {sum(len(v) for v in variants_map.values())} variants")
    
    # Step 3: Process each parent product
    created = 0
    updated = 0
    flat_deleted = 0
    
    for art_no, parent_row in parents.items():
        variant_rows = variants_map.get(art_no, [])
        product_data = build_product_from_group(art_no, parent_row, variant_rows, rows)
        
        # Check if product exists
        existing = products.find_one(
            {"base_code": art_no},
            {"_id": 1, "product_id": 1, "created_at": 1, "primary_image": 1, "display_image": 1, 
             "processed_image": 1, "image_processed_at": 1, "ai_enriched_at": 1}
        )
        
        if existing:
            # Preserve existing fields
            product_data["product_id"] = existing.get("product_id", str(uuid.uuid4()))
            product_data["created_at"] = existing.get("created_at", datetime.now(timezone.utc).isoformat())
            
            # Preserve local images if they exist (don't overwrite with ERP URLs)
            if existing.get("primary_image") and not existing["primary_image"].startswith("http"):
                product_data["primary_image"] = existing["primary_image"]
                product_data["display_image"] = existing.get("display_image", existing["primary_image"])
                product_data["image_url"] = existing["primary_image"]
                product_data["images"] = existing.get("images", [existing["primary_image"]])
            if existing.get("processed_image"):
                product_data["processed_image"] = existing["processed_image"]
                product_data["image_processed_at"] = existing.get("image_processed_at")
            if existing.get("ai_enriched_at"):
                product_data["ai_enriched_at"] = existing["ai_enriched_at"]
            
            product_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            products.replace_one({"_id": existing["_id"]}, product_data)
            updated += 1
        else:
            product_data["product_id"] = str(uuid.uuid4())
            product_data["created_at"] = datetime.now(timezone.utc).isoformat()
            product_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            products.insert_one(product_data)
            created += 1
        
        # Delete flat variant documents (e.g., LBTMGA17.PAB stored as separate products)
        del_result = products.delete_many({
            "base_code": {"$regex": f"^{re.escape(art_no)}\\.", "$options": ""},
        })
        flat_deleted += del_result.deleted_count
    
    # Step 4: Update category for tracks/accessories/drivers to be findable by systems API
    # The systems API queries by family, but also by category for component type detection
    # Set a unified system_category field
    products.update_many(
        {"family": "ILUME-DIM"},
        {"$set": {"system_name": "ILUME-DIM"}}
    )
    
    print(f"\n=== MIGRATION COMPLETE ===")
    print(f"Products created: {created}")
    print(f"Products updated: {updated}")
    print(f"Flat variants deleted: {flat_deleted}")
    
    # Verify
    by_component = list(products.aggregate([
        {"$match": {"family": "ILUME-DIM", "excel_import_date": {"$exists": True}}},
        {"$group": {"_id": "$component_type", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]))
    print(f"\nComponent breakdown:")
    for c in by_component:
        print(f"  {c['_id']}: {c['count']}")
    
    total = products.count_documents({"family": "ILUME-DIM"})
    print(f"\nTotal ILUME-DIM products: {total}")


if __name__ == "__main__":
    run_migration()
