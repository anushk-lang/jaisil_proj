"""
Deep extraction and enrichment of outdoor products from the LB Outdoor Series PDF.
Parses ALL product specs, body finishes, CCT, beam angles, materials, dimensions etc.
Updates existing products in MongoDB and adds any missing ones.
"""
import asyncio
import os
import re
import fitz
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
PDF_PATH = "/tmp/outdoor_catalogue.pdf"
IMG_DIR = "/app/frontend/public/families/outdoor"

# ── Order code structure ──
CODE_PREFIX_TO_CATEGORY = {
    "L14": {"category": "bollard-light", "category_name": "Bollard Light", "mounting": "floor-surface"},
    "L09": {"category": "inground-light", "category_name": "Inground Light", "mounting": "floor-recessed"},
    "L12": {"category": "garden-light", "category_name": "Garden Light", "mounting": "spike-mounted"},
    "L07": {"category": "projector-light", "category_name": "Projector Light", "mounting": "surface-mounted"},
    "L11": {"category": "flood-light", "category_name": "Flood Light", "mounting": "surface-mounted"},
    "L08": {"category": "wall-light", "category_name": "Wall Light", "mounting": "wall-mounted"},
    "L06": {"category": "linear-light", "category_name": "Linear Light", "mounting": "recessed"},
}

# ── Family page ranges (0-indexed) ──
FAMILY_PAGES = {
    "CASTLE":   (2, 2),
    "CORNWAL":  (3, 3),
    "ASENBY":   (4, 5),
    "EARL":     (6, 6),
    "ALTON":    (7, 8),
    "LOFTUS":   (9, 9),
    "MORLEY":   (10, 10),
    "PURLEY":   (11, 12),
    "RAMSEY":   (13, 16),
    "RIBE":     (17, 33),
    "VEJLE":    (34, 42),
    "CALGARY":  (42, 44),
    "ZEBALLOS": (45, 49),
    "OVIEDO":   (50, 90),
    "FERNIE":   (149, 152),
    "KENORA":   (153, 155),
    "LUBLIN":   (156, 158),
    "EIBAR":    (159, 161),
    "HUESCA":   (162, 163),
    "AROYO":    (164, 165),
    "LEGANES":  (166, 167),
    "ALISTAIR": (168, 170),
    "EGINA":    (171, 173),
    "MELFORT":  (174, 175),
    "MOOSE":    (176, 177),
    "VAUGHAN":  (178, 180),
    "OTTAWA":   (181, 183),
    "SARNIA":   (184, 185),
    "QUEBEC":   (186, 187),
    "SCOTIA":   (188, 189),
    "IRISH":    (190, 191),
    "PROVINCE": (192, 193),
    "DIKON":    (194, 200),
    "GLENORA":  (201, 203),
}


def parse_family_from_pages(doc, family_name, start_page, end_page):
    """Parse all products and shared specs from a family's page range."""
    all_text = ""
    for i in range(start_page, min(end_page + 1, len(doc))):
        all_text += doc[i].get_text() + "\n"
    
    # ── Parse shared family specs ──
    shared = {}
    
    # CRI
    cri_match = re.search(r'CRI\s*[\n\s]*(\d+)', all_text)
    if cri_match:
        shared["cri"] = int(cri_match.group(1))
    
    # CCT options
    cct_matches = re.findall(r'(\d{4}K)', all_text)
    if cct_matches:
        shared["cct_options"] = sorted(set(cct_matches))
    
    # Beam angle options
    beam_matches = re.findall(r'(\d+°(?:/\d+°)*)', all_text)
    if beam_matches:
        # Take the most comprehensive beam angle string
        best = max(beam_matches, key=len)
        shared["beam_angles"] = best
    
    # Body finish options
    finish_options = []
    finish_patterns = [
        r'(DARK\s*GREY)', r'(LIGHT\s*SANDED\s*GREY)', r'(SANDED\s*BLACK)',
        r'(MATT\s*BLACK)', r'(BLACK)', r'(WHITE)', r'(SILVER)', r'(GREY)',
        r'(GRAPHITE)', r'(BRONZE)', r'(CHAMPAGNE)'
    ]
    for pat in finish_patterns:
        if re.search(pat, all_text, re.IGNORECASE):
            finish_options.append(re.search(pat, all_text, re.IGNORECASE).group(1).title())
    if finish_options:
        shared["body_finish_options"] = list(dict.fromkeys(finish_options))  # dedupe preserving order
    
    # Materials
    mat_patterns = [
        'Die-cast Aluminum', 'Die-casting Aluminum', 'Aluminium', 'Aluminum',
        'Stainless Steel', 'ABS', 'PMMA', 'Tempered Glass', 'Frost Glass',
        'PC Lens', 'Glass Lens'
    ]
    found_materials = []
    for mat in mat_patterns:
        if mat.lower() in all_text.lower():
            found_materials.append(mat)
    if found_materials:
        shared["materials"] = ", ".join(found_materials)
    
    # Optics
    optics_match = re.search(r'OPTICS\s*[\n\s]*((?:LENS|REFLECTOR|PMMA|PC|GLASS)[\w\s]*)', all_text, re.IGNORECASE)
    if optics_match:
        shared["optics"] = optics_match.group(1).strip()
    
    # IP Rating (from specs, not from family header)
    ip_match = re.search(r'(IP\d{2})', all_text)
    if ip_match:
        shared["ip_rating"] = ip_match.group(1)
    
    # ── Parse individual products ──
    products = []
    codes = re.findall(r'(L\d{5})', all_text)
    unique_codes = list(dict.fromkeys(codes))  # preserve order, dedupe
    
    for code in unique_codes:
        # Find the text section for this code
        code_pos = all_text.find(code)
        if code_pos == -1:
            continue
        
        # Get text from this code to the next code or 500 chars
        remaining = all_text[code_pos:]
        next_code = re.search(r'L\d{5}', remaining[len(code):])
        if next_code:
            section = remaining[:len(code) + next_code.start()]
        else:
            section = remaining[:500]
        
        product = {"base_code": code}
        
        # Wattage
        power_match = re.search(r'(?:POWER|INPUT)\s*[\n\s]*(?:\d+×)?(\d+(?:\.\d+)?)\s*W', section)
        if power_match:
            product["wattage"] = float(power_match.group(1))
        else:
            # Try broader pattern
            power_match2 = re.search(r'(\d+(?:\.\d+)?)W', section)
            if power_match2:
                product["wattage"] = float(power_match2.group(1))
        
        # Input voltage
        volt_match = re.search(r'(\d+-\d+V(?:AC|DC)?|24VDC|100-240VAC|220-240VAC|AC\d+-\d+V)', section)
        if volt_match:
            product["input_voltage"] = volt_match.group(1)
        
        # IP rating (product-specific)
        ip_prod = re.search(r'(IP\d{2})', section)
        if ip_prod:
            product["ip_rating"] = ip_prod.group(1)
        
        # Beam angle (product-specific)
        beam_prod = re.search(r'BEAM\s*ANGLE\s*[\n\s]*(\d+°(?:/\d+°)*)', section)
        if beam_prod:
            product["beam_angle"] = beam_prod.group(1)
        
        # Lumen output
        lumen_match = re.search(r'(?:LUMEN|OUTPUT)\s*[\n\s]*(\d+)', section)
        if lumen_match:
            val = int(lumen_match.group(1))
            if val > 50:  # Filter out noise
                product["lumen_output"] = val
        
        # Dimensions from section
        dim_match = re.search(r'DIMENSION\s*[\n\s]*([\d.]+(?:\s*[×xX]\s*[\d.]+)*)\s*(?:mm)?', section)
        if dim_match:
            product["dimensions"] = dim_match.group(1).strip()
        
        # Product type from context
        type_match = re.search(r'(BOLLARD|INGROUND LIGHT|WALL LIGHT|GARDEN LIGHT|PROJECTOR LIGHT|FLOOD LIGHT|SPIKE MOUNTED|FLOOR SURFACE)', section, re.IGNORECASE)
        if type_match:
            product["product_type"] = type_match.group(1).upper()
        
        products.append(product)
    
    return shared, products


def extract_family_images(doc):
    """Extract hero/product images for each family from the PDF."""
    os.makedirs(IMG_DIR, exist_ok=True)
    
    for family_name, (start, end) in FAMILY_PAGES.items():
        slug = family_name.lower().replace(' ', '-')
        # Use the first page as the representative image
        if start < len(doc):
            page = doc[start]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            path = f"{IMG_DIR}/{slug}.jpg"
            pix.save(path)
    
    # Also extract application/lifestyle images from section dividers
    app_pages = {
        "bollards-hero": 1,      # Bollards section divider
        "inground-hero": 17,     # Inground section divider
        "garden-hero": 42,       # Garden lights section
        "projector-hero": 50,    # Projector section
        "wall-hero": 148,        # Wall lights section
        "linear-hero": 186,      # Linear section
    }
    for name, pg in app_pages.items():
        if pg < len(doc):
            page = doc[pg]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            path = f"{IMG_DIR}/{name}.jpg"
            pix.save(path)


async def enrich_products():
    """Update existing products and add missing ones."""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    doc = fitz.open(PDF_PATH)
    
    now = datetime.now(timezone.utc).isoformat()
    total_updated = 0
    total_added = 0
    
    for family_name, (start, end) in FAMILY_PAGES.items():
        shared, products = parse_family_from_pages(doc, family_name, start, end)
        slug = family_name.lower().replace(' ', '-')
        
        if not products:
            continue
        
        # Determine category from first product's code
        first_code = products[0]["base_code"]
        prefix = first_code[:3]
        cat_info = CODE_PREFIX_TO_CATEGORY.get(prefix, {})
        
        family_description = (
            f"{family_name} outdoor luminaire — premium architectural lighting designed for "
            f"landscape, facade and urban environments. Constructed from {shared.get('materials', 'die-cast aluminium')} "
            f"with {shared.get('ip_rating', 'IP65')} weatherproofing. "
            f"Available in {', '.join(shared.get('body_finish_options', ['Dark Grey']))} finishes "
            f"with CCT options {', '.join(shared.get('cct_options', ['3000K','4000K','6000K']))}."
        )
        
        for p in products:
            code = p["base_code"]
            wattage = p.get("wattage") or None
            
            # Build update data
            update_data = {
                "cri": shared.get("cri") or p.get("cri"),
                "body_finish_options": shared.get("body_finish_options"),
                "materials": shared.get("materials"),
                "optics": shared.get("optics"),
                "beam_angle": p.get("beam_angle") or shared.get("beam_angles"),
                "input_voltage": p.get("input_voltage", "220-240VAC"),
                "description": family_description,
                "image": f"/families/outdoor/{slug}.jpg",
                "primary_image": f"/families/outdoor/{slug}.jpg",
                "catalogue_source": "LB Outdoor Series",
                "updated_at": now,
            }
            
            # Only set non-None values
            if wattage:
                update_data["wattage"] = wattage
                update_data["power_numeric"] = wattage
            if p.get("ip_rating"):
                update_data["ip_rating"] = p["ip_rating"]
            if p.get("lumen_output"):
                update_data["lumen_output"] = p["lumen_output"]
                update_data["lumen_numeric"] = p["lumen_output"]
            if p.get("dimensions"):
                update_data["dimensions"] = p["dimensions"]
            if shared.get("cct_options"):
                update_data["cct_options"] = shared["cct_options"]
            if shared.get("cri"):
                update_data["cri_numeric"] = shared["cri"]
            
            # Build structured_specs
            update_data["structured_specs"] = {
                "Electrical": {
                    "Power": f"{wattage}W" if wattage else None,
                    "Input Voltage": p.get("input_voltage", "220-240VAC"),
                    "Dimmable": "Optional (check model)",
                },
                "Optical": {
                    "Lumen Output": f"{p.get('lumen_output')}lm" if p.get('lumen_output') else None,
                    "CRI": f"{shared.get('cri', 80)}+",
                    "CCT Options": ", ".join(shared.get("cct_options", [])),
                    "Beam Angle": p.get("beam_angle") or shared.get("beam_angles"),
                    "Optics": shared.get("optics"),
                },
                "Physical": {
                    "Dimensions": p.get("dimensions"),
                    "Materials": shared.get("materials"),
                    "IP Rating": p.get("ip_rating") or shared.get("ip_rating"),
                    "Finish Options": ", ".join(shared.get("body_finish_options", [])),
                    "Mounting": cat_info.get("mounting", "surface-mounted"),
                },
            }
            
            # Clean None values from structured_specs
            for section in update_data["structured_specs"]:
                update_data["structured_specs"][section] = {
                    k: v for k, v in update_data["structured_specs"][section].items() if v
                }
            
            # Try to update existing product
            result = await db.products.update_one(
                {"base_code": code, "family": family_name},
                {"$set": update_data}
            )
            
            if result.matched_count > 0:
                total_updated += 1
            else:
                # Product doesn't exist — add it
                new_doc = {
                    "product_id": f"outdoor-{code.lower()}",
                    "base_code": code,
                    "name": f"{family_name} {cat_info.get('category_name', 'Light')} {code}",
                    "family": family_name,
                    "family_slug": slug,
                    "collection": "LUMI OUTDOOR",
                    "collection_slug": "lumi-outdoor",
                    "brand_slug": "lumibright",
                    "category": cat_info.get("category_name", "Light"),
                    "category_slug": cat_info.get("category", "outdoor-light"),
                    "primary_category": cat_info.get("category", "outdoor-light"),
                    "mounting_type": cat_info.get("mounting", "surface-mounted"),
                    "mounting_type_slug": cat_info.get("mounting", "surface-mounted"),
                    "system_type": "standalone",
                    "object_class": "LUMINAIRE",
                    "is_parent": True,
                    "public_visible": True,
                    "sku_count": 1,
                    "application_slugs": ["outdoor"],
                    "status": "active",
                    "created_at": now,
                    **update_data,
                }
                await db.products.insert_one(new_doc)
                new_doc.pop("_id", None)
                total_added += 1
        
        print(f"  {family_name}: {len(products)} products processed")
    
    doc.close()
    
    print(f"\n=== Summary ===")
    print(f"Updated: {total_updated} products")
    print(f"Added: {total_added} new products")
    
    # Verify enrichment
    sample = await db.products.find_one({"family": "CASTLE"}, {"_id": 0, "wattage": 1, "cri": 1, "beam_angle": 1, "body_finish_options": 1, "materials": 1, "image": 1, "structured_specs": 1})
    print(f"\nSample CASTLE after enrichment:")
    for k, v in sample.items():
        print(f"  {k}: {str(v)[:100]}")
    
    client.close()


async def main():
    print("=== LB Outdoor Series — Deep Extraction & Enrichment ===\n")
    
    doc = fitz.open(PDF_PATH)
    
    print("Step 1: Extracting family images...")
    extract_family_images(doc)
    print(f"  Extracted {len(os.listdir(IMG_DIR))} images\n")
    doc.close()
    
    print("Step 2: Enriching products with specs from PDF...")
    await enrich_products()
    
    print("\n=== Done! ===")


if __name__ == "__main__":
    asyncio.run(main())
