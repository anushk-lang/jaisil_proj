"""
Lumiflex Strip Products Migration Script
- Reads enriched data from Excel
- Groups variants by Art No (base_code)
- Updates existing products OR creates new ones
- Builds proper SKU arrays with full specs
- Cleans up flat variant duplicates
"""
import openpyxl
import pymongo
from datetime import datetime, timezone
import uuid
import re

client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["lumibright_cms"]
products = db["products"]

def parse_excel():
    wb = openpyxl.load_workbook('/app/lumiflex_v2.xlsx')
    ws = wb['Sheet1']
    headers = [cell.value for cell in ws[1]]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(headers, row))
        # Skip empty rows
        if not d.get('SKU'):
            continue
        rows.append(d)
    return rows

def is_multi_value_row(row):
    """Check if this is the 'parent' row with comma-separated color temps"""
    ct = str(row.get('Current_Color_Temp') or '')
    return ',' in ct or '/' in ct

def clean_str(val):
    if val is None:
        return None
    s = str(val).strip()
    return s if s and s.lower() not in ('na', 'n/a', 'none', '-') else None

def build_sku(row):
    """Build a SKU entry from an Excel row"""
    return {
        "sku_code": clean_str(row.get('SKU')),
        "color_temperature": clean_str(row.get('Current_Color_Temp')),
        "beam_angle": clean_str(row.get('Current_Beam_Angle')),
        "body_finish": clean_str(row.get('Current_Body_Finish')),
        "cri": clean_str(row.get('Current_CRI')),
        "ip_rating": clean_str(row.get('Current_IP_Rate')),
        "dimension": clean_str(row.get('Current_Dimension')),
        "wattage": clean_str(row.get('Current_Power')),
        "wattage_per_meter": clean_str(row.get('Current_Wattage_Per_Meter')),
        "lumen_output": clean_str(row.get('Current_Lumen Output')),
        "input_voltage": clean_str(row.get('Current_Input')),
        "price": None,
    }

def get_category_slug(series_name):
    """Map series name to a proper category slug"""
    mapping = {
        'COB STRIP': 'cob-strip-light',
        'SMD 2835': 'smd-2835-strip-light',
        'SMD 3528': 'smd-3528-strip-light',
        'SMD 5050': 'smd-5050-strip-light',
    }
    return mapping.get(series_name, 'strip-light')

def get_flex_category(series_name, color_temps):
    """Determine the flex category based on series and color options"""
    all_temps = ' '.join(str(t) for t in color_temps if t)
    has_rgb = any(c in all_temps.upper() for c in ['RGB', 'RGBW', 'RGBCW'])
    has_tunable = any(c in all_temps.upper() for c in ['TUNABLE', '+'])
    
    if has_rgb:
        return "RGB FLEX STRIP", "rgb-flex-strip"
    elif has_tunable:
        return "TUNABLE WHITE FLEX STRIP", "tunable-white-flex-strip"
    else:
        return "SINGLE COLOR FLEX STRIP", "single-color-flex-strip"

def build_product(art_no, variant_rows):
    """Build a complete product document from grouped Excel rows"""
    # Separate multi-value (parent) rows from individual variant rows
    parent_rows = [r for r in variant_rows if is_multi_value_row(r)]
    individual_rows = [r for r in variant_rows if not is_multi_value_row(r)]
    
    # Use the first row as the source for base product info
    base_row = parent_rows[0] if parent_rows else variant_rows[0]
    
    # Build SKUs only from individual variant rows (not the multi-value summary rows)
    skus = []
    seen_skus = set()
    for row in individual_rows:
        sku = build_sku(row)
        if sku['sku_code'] and sku['sku_code'] not in seen_skus:
            skus.append(sku)
            seen_skus.add(sku['sku_code'])
    
    # If no individual rows, use all rows as SKUs
    if not skus:
        for row in variant_rows:
            sku = build_sku(row)
            if sku['sku_code'] and sku['sku_code'] not in seen_skus:
                skus.append(sku)
                seen_skus.add(sku['sku_code'])

    # Extract color temps from variants
    color_temps = list(set(
        clean_str(r.get('Current_Color_Temp'))
        for r in individual_rows
        if clean_str(r.get('Current_Color_Temp'))
    ))
    
    series_name = clean_str(base_row.get('Series Name')) or 'STRIP LIGHT'
    category_slug = get_category_slug(series_name)
    flex_cat_name, flex_cat_slug = get_flex_category(series_name, color_temps)
    
    # Build configurator options
    configurator = None
    if len(color_temps) > 1:
        configurator = {
            "options": {"color_temperature": sorted(color_temps)},
            "option_labels": {"color_temperature": "Color Temperature"}
        }
    
    # Build description
    desc = clean_str(base_row.get('Description'))
    short_desc = clean_str(base_row.get('Short Description'))
    item_name = clean_str(base_row.get('Item Name'))
    applications = clean_str(base_row.get('Applications'))
    suggested_drivers = clean_str(base_row.get('Suggested Drivers'))
    
    # Use a clean description
    if desc and not desc.startswith('Category'):
        final_desc = desc
    elif applications:
        final_desc = applications
    elif short_desc:
        final_desc = short_desc
    else:
        final_desc = f"LUMIFLEX {series_name} LED Strip Light - {art_no}"
    
    name = item_name or short_desc or f"LUMIFLEX {art_no} - {series_name} STRIP LIGHT"
    # Clean up name
    name = re.sub(r'\s+', ' ', name).strip()
    
    ip_rating = clean_str(base_row.get('Current_IP_Rate'))
    range_val = clean_str(base_row.get('Range'))
    
    product = {
        "base_code": art_no,
        "sku": art_no,
        "name": name,
        "short_description": (short_desc or '').strip(),
        "description": final_desc,
        "brand": clean_str(base_row.get('Brand')) or "LUMIFLEX",
        "series": series_name,
        "family": series_name,
        "category": clean_str(base_row.get('Category List')) or "STRIP LIGHT",
        "category_slug": category_slug,
        "collection_slug": "lumi-flex",
        "collection_name": "LUMI FLEX",
        "sub_category": clean_str(base_row.get('Sub Category (Sub Category multiselect)')),
        "product_type": clean_str(base_row.get('Product Type')) or "Listed",
        
        # Specifications
        "power": clean_str(base_row.get('Power')) or clean_str(base_row.get('Current_Power')),
        "wattage_per_meter": clean_str(base_row.get('Current_Wattage_Per_Meter')),
        "lumen_output": clean_str(base_row.get('Current_Lumen Output')),
        "color_temp": None,  # Multiple options via configurator
        "cri": clean_str(base_row.get('Current_CRI')),
        "beam_angle": clean_str(base_row.get('Current_Beam_Angle')),
        "ip_rating": ip_rating,
        "input_voltage": clean_str(base_row.get('Current_Input')),
        "output_voltage": clean_str(base_row.get('Output Voltage')),
        "output_current": clean_str(base_row.get('Output Current')),
        "light_source": clean_str(base_row.get('Light Source')),
        "life_time": clean_str(base_row.get('Life Time')),
        "power_factor": clean_str(base_row.get('Power Factor')),
        "working_temp": clean_str(base_row.get('Working Temp')),
        "dimension": clean_str(base_row.get('Current_Dimension')),
        "material": clean_str(base_row.get('Current_Material')),
        "body_finish": clean_str(base_row.get('Current_Body_Finish')),
        "operating_frequency": clean_str(base_row.get('Operating Frequency')),
        
        # Warranty
        "warranty": clean_str(base_row.get('Warranty ')),
        "warranty_type": clean_str(base_row.get('Warranty Type ')),
        
        # Image
        "image_url": clean_str(base_row.get('Image')),
        "primary_image": clean_str(base_row.get('Image')),
        "display_image": clean_str(base_row.get('Image')),
        "images": [clean_str(base_row.get('Image'))] if clean_str(base_row.get('Image')) else [],
        
        # Mounting & applications
        "mounting_type": clean_str(base_row.get('Current_Mounting')),
        "mounting_type_slug": "surface-mounted",
        "applications": applications,
        "suggested_drivers": suggested_drivers,
        "range": range_val,
        
        # SKUs and configurator
        "skus": skus,
        "sku_count": len(skus),
        "configurator": configurator,
        "cct_options": sorted(color_temps),
        "colors": [],
        
        # Base specifications (structured)
        "base_specifications": {
            "category": clean_str(base_row.get('Category List')) or "STRIP LIGHT",
            "series": series_name,
            "ip_rating": ip_rating,
            "dimension": clean_str(base_row.get('Current_Dimension')),
            "input": clean_str(base_row.get('Current_Input')),
            "wattage_per_meter": clean_str(base_row.get('Current_Wattage_Per_Meter')),
            "cri": clean_str(base_row.get('Current_CRI')),
            "beam_angle": clean_str(base_row.get('Current_Beam_Angle')),
            "light_source": clean_str(base_row.get('Light Source')),
        },
        "strip_specs": {
            "voltage": clean_str(base_row.get('Current_Input')),
            "ip_rating": ip_rating,
            "wattage_per_meter": clean_str(base_row.get('Current_Wattage_Per_Meter')),
            "lumen_per_meter": clean_str(base_row.get('Current_Lumen Output')),
            "cri": clean_str(base_row.get('Current_CRI')),
        },
        
        # Categorization
        "flex_category_name": flex_cat_name,
        "flex_category_slug": flex_cat_slug,
        "is_active": True,
        "is_accessory": False,
        
        # Searchable
        "searchable_name": f"lumiflex {art_no} {series_name} {name} strip light".lower(),
        
        # Metadata
        "merged_flat_products": True,
        "excel_import_date": datetime.now(timezone.utc).isoformat(),
    }
    
    return product

def run_migration():
    rows = parse_excel()
    print(f"Loaded {len(rows)} rows from Excel")
    
    # Group by Art No
    from collections import defaultdict
    groups = defaultdict(list)
    for row in rows:
        art_no = clean_str(row.get('Art No'))
        if art_no:
            groups[art_no].append(row)
    
    print(f"Found {len(groups)} unique Art Nos (product groups)")
    
    created = 0
    updated = 0
    skus_added = 0
    flat_deleted = 0
    
    for art_no, variant_rows in sorted(groups.items()):
        product_data = build_product(art_no, variant_rows)
        
        # Check if parent product exists
        existing = products.find_one(
            {"base_code": art_no, "collection_slug": "lumi-flex"},
            {"_id": 1, "product_id": 1, "created_at": 1, "ai_enriched_at": 1, "ai_short_description": 1}
        )
        
        if existing:
            # Preserve existing fields
            product_data["product_id"] = existing.get("product_id", str(uuid.uuid4()))
            product_data["created_at"] = existing.get("created_at", datetime.now(timezone.utc).isoformat())
            # Preserve AI enrichment if it exists
            if existing.get("ai_enriched_at"):
                product_data["ai_enriched_at"] = existing["ai_enriched_at"]
                product_data["ai_enrichment_source"] = "openai"
                product_data["ai_enrichment_version"] = "v1.0"
            if existing.get("ai_short_description"):
                product_data["ai_short_description"] = existing["ai_short_description"]
            
            product_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            
            products.replace_one({"_id": existing["_id"]}, product_data)
            updated += 1
        else:
            product_data["product_id"] = str(uuid.uuid4())
            product_data["created_at"] = datetime.now(timezone.utc).isoformat()
            product_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            products.insert_one(product_data)
            created += 1
        
        skus_added += len(product_data["skus"])
        
        # Delete flat variant documents (e.g., LF1032.W.824.48.WP)
        # These are separate product docs for each variant that should be consolidated
        del_result = products.delete_many({
            "collection_slug": "lumi-flex",
            "base_code": {"$regex": f"^{re.escape(art_no)}\\.", "$options": ""},
        })
        flat_deleted += del_result.deleted_count
    
    print(f"\n=== MIGRATION COMPLETE ===")
    print(f"Products updated: {updated}")
    print(f"Products created: {created}")
    print(f"Total SKUs added: {skus_added}")
    print(f"Flat variants deleted: {flat_deleted}")
    
    # Verify
    total_lf_strips = products.count_documents({
        "collection_slug": "lumi-flex",
        "base_code": {"$regex": "^LF1"},
        "excel_import_date": {"$exists": True}
    })
    print(f"\nVerification: {total_lf_strips} enriched strip products now in DB")

if __name__ == "__main__":
    run_migration()
