"""
Extract all ESPADA products from the catalogue PDF and insert into MongoDB.
Also extracts application images for the family gallery.
"""
import asyncio
import os
import re
import fitz
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
PDF_PATH = "/tmp/espada_catalogue.pdf"
IMG_DIR = "/app/frontend/public/families/espada"

def parse_products_from_pdf():
    """Extract all products with specs from the PDF text."""
    doc = fitz.open(PDF_PATH)
    products = []
    
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        text = page.get_text()
        
        # Find all LBTS article codes on the page
        codes = re.findall(r'(LBTS\d{3,4})', text)
        if not codes:
            continue
        
        # Determine product sub-type from page context
        page_num = page_idx + 1
        if page_num <= 15:
            sub_type = "panel-light"
            mounting = "ceiling-recessed"
            category_slug = "panel-light"
        elif page_num <= 17:
            sub_type = "micro-downlight"
            mounting = "ceiling-recessed"
            category_slug = "down-light"
        elif page_num <= 25:
            sub_type = "linear-module"
            mounting = "recessed"
            category_slug = "linear-light"
        elif page_num <= 29:
            sub_type = "square-spot"
            mounting = "ceiling-recessed"
            category_slug = "spot-light"
        elif page_num <= 32:
            sub_type = "round-spot"
            mounting = "ceiling-recessed"
            category_slug = "spot-light"
        elif page_num <= 38:
            sub_type = "trimless-recessed"
            mounting = "ceiling-recessed"
            category_slug = "ceiling-recessed-light"
        elif page_num <= 50:
            sub_type = "magnetic-spot"
            mounting = "magnetic-track"
            category_slug = "magnetic-light"
        elif page_num <= 65:
            sub_type = "linear-system"
            mounting = "suspended"
            category_slug = "linear-light"
        elif page_num <= 70:
            sub_type = "spot-module"
            mounting = "recessed"
            category_slug = "spot-light"
        elif page_num <= 73:
            sub_type = "linear-profile"
            mounting = "surface"
            category_slug = "linear-light"
        else:
            sub_type = "micro-linear"
            mounting = "ceiling-recessed"
            category_slug = "linear-light"
        
        # Parse specs for each code on this page
        # Split text by article codes to get specs per product
        for code in set(codes):
            product = {
                "base_code": code,
                "sub_type": sub_type,
                "mounting": mounting,
                "category_slug": category_slug,
                "page": page_num,
            }
            
            # Find the section of text for this code
            code_pos = text.find(code)
            if code_pos == -1:
                continue
            
            # Get text after the code until next code or end
            remaining = text[code_pos:]
            next_code = re.search(r'LBTS\d{3,4}', remaining[len(code):])
            if next_code:
                section = remaining[:len(code) + next_code.start()]
            else:
                section = remaining
            
            # Parse specs
            power_match = re.search(r'POWER\s*:\s*([\d.]+(?:Wx\d+)?W?)', section)
            if power_match:
                pval = power_match.group(1)
                # Handle "1Wx3" format
                if 'x' in pval.lower():
                    parts = re.match(r'(\d+)Wx(\d+)', pval)
                    if parts:
                        product["wattage"] = int(parts.group(1)) * int(parts.group(2))
                        product["wattage_raw"] = pval
                    else:
                        product["wattage"] = float(re.sub(r'[^\d.]', '', pval))
                else:
                    product["wattage"] = float(re.sub(r'[^\d.]', '', pval))
            
            cri_match = re.search(r'CRI\s*:\s*[>]?(\d+)\+?', section)
            if cri_match:
                product["cri"] = int(cri_match.group(1))
            
            ugr_match = re.search(r'UGR\s*:\s*<(\d+)', section)
            if ugr_match:
                product["ugr"] = int(ugr_match.group(1))
            
            output_match = re.search(r'OUTPUT\s*:\s*(\d+)\s*l?m', section)
            if output_match:
                product["lumen_output"] = int(output_match.group(1))
            
            dim_match = re.search(r'DIMENSION\s*:\s*([\d.x×X]+)\s*mm', section)
            if dim_match:
                product["dimensions"] = dim_match.group(1) + "mm"
            
            cutout_match = re.search(r'CUTOUT\s*:\s*([\d.x×X]+)\s*mm', section)
            if cutout_match:
                product["cutout"] = cutout_match.group(1) + "mm"
            
            ip_match = re.search(r'(IP\d{2})', section)
            if ip_match:
                product["ip_rating"] = ip_match.group(1)
            
            mat_match = re.search(r'Materials?\s*:\s*(.+?)(?:\n|$)', section)
            if mat_match:
                product["materials"] = mat_match.group(1).strip()
            
            products.append(product)
    
    doc.close()
    
    # Deduplicate by base_code (keep first occurrence with most specs)
    seen = {}
    for p in products:
        code = p["base_code"]
        if code not in seen or len(p) > len(seen[code]):
            seen[code] = p
    
    return list(seen.values())


def extract_application_images():
    """Extract key application/lifestyle images from the PDF."""
    os.makedirs(IMG_DIR, exist_ok=True)
    
    doc = fitz.open(PDF_PATH)
    
    # Key pages for application/product images
    image_pages = {
        "hero": 0,           # Cover page
        "panel-application": 7,   # Lifestyle panel install
        "linear-intro": 13,  # LINEAR section divider
        "recessed-spot": 24, # Square spots lifestyle
        "spotlight-intro": 29,  # Spotlights intro
        "trimless": 32,      # Trimless section
        "magnetic-intro": 38,  # Magnetic section
        "magnetic-lifestyle": 41, # Magnetic lifestyle
        "linear-system-1": 50,  # Linear system lifestyle
        "linear-system-2": 51,  # Linear system lifestyle
        "linear-system-3": 52,  # Linear system lifestyle
        "linear-profile": 62,  # Profile application
    }
    
    for name, page_idx in image_pages.items():
        if page_idx < len(doc):
            page = doc[page_idx]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            path = f"{IMG_DIR}/{name}.jpg"
            pix.save(path)
            print(f"  Extracted: {name} (page {page_idx+1})")
    
    doc.close()


async def insert_products(products):
    """Insert all ESPADA products into MongoDB."""
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    now = datetime.now(timezone.utc).isoformat()
    
    # Determine category descriptions
    SUB_TYPE_NAMES = {
        "panel-light": "ESPADA Panel Light",
        "micro-downlight": "ESPADA Micro Downlight",
        "linear-module": "ESPADA Linear Module",
        "square-spot": "ESPADA Square Recessed Spot",
        "round-spot": "ESPADA Round Recessed Spot",
        "trimless-recessed": "ESPADA Trimless Recessed",
        "magnetic-spot": "ESPADA Magnetic Spot",
        "linear-system": "ESPADA Linear System",
        "spot-module": "ESPADA Spot Module",
        "linear-profile": "ESPADA Linear Profile",
        "micro-linear": "ESPADA Micro Linear Recessed",
    }
    
    MOUNTING_MAP = {
        "ceiling-recessed": "recessed",
        "magnetic-track": "track-mounted",
        "suspended": "suspended",
        "surface": "surface-mounted",
        "recessed": "recessed",
    }
    
    docs = []
    for p in products:
        wattage = p.get("wattage", 0)
        lumen = p.get("lumen_output", 0)
        efficacy = round(lumen / wattage, 1) if wattage and lumen else None
        
        name = f"{SUB_TYPE_NAMES.get(p['sub_type'], 'ESPADA')} {p['base_code']}"
        if wattage:
            name += f" {int(wattage) if wattage == int(wattage) else wattage}W"
        
        doc = {
            "product_id": f"espada-{p['base_code'].lower()}",
            "name": name,
            "base_code": p["base_code"],
            "family": "ESPADA",
            "family_slug": "espada",
            "collection": "LUMI INDOOR",
            "collection_slug": "lumi-indoor",
            "brand_slug": "lumibright",
            "category": p["category_slug"].replace("-", " ").title(),
            "category_slug": p["category_slug"],
            "sub_type": p["sub_type"],
            "mounting_type": MOUNTING_MAP.get(p["mounting"], p["mounting"]),
            "mounting_type_slug": MOUNTING_MAP.get(p["mounting"], p["mounting"]),
            "system_type": "standalone",
            "description": f"ESPADA {p['sub_type'].replace('-', ' ').title()} — architectural LED luminaire with ultra-low glare (UGR<{p.get('ugr',17)}) and high visual comfort for modern commercial and residential interiors.",
            "short_description": f"{int(wattage) if wattage == int(wattage) else wattage}W, {lumen}lm, CRI {p.get('cri','80')}+" if wattage else f"ESPADA {p['sub_type'].replace('-',' ')}",
            "wattage": wattage if wattage else None,
            "lumen_output": lumen if lumen else None,
            "efficacy": efficacy,
            "cri": p.get("cri"),
            "ugr": p.get("ugr"),
            "ip_rating": p.get("ip_rating", "IP20"),
            "dimensions": p.get("dimensions"),
            "cutout": p.get("cutout"),
            "materials": p.get("materials"),
            "input_voltage": "220-240VAC",
            "cct_options": ["3000K", "4000K", "6500K"],
            "beam_angle": None,
            "dimmable": True,
            "driver_included": True,
            "application_slugs": ["office", "retail", "hospitality", "residential", "jewellery-display"],
            "image": f"/families/espada/{p['sub_type']}.jpg",
            "catalogue_page": p.get("page"),
            "catalogue_source": "ESPADA Vol:01",
            "status": "active",
            "created_at": now,
            "updated_at": now,
            "specs": {
                "wattage": f"{wattage}W" if wattage else None,
                "lumen_output": f"{lumen}lm" if lumen else None,
                "cri": f"{p.get('cri', 80)}+" if p.get("cri") else None,
                "ugr": f"<{p.get('ugr', 17)}" if p.get("ugr") else None,
                "ip_rating": p.get("ip_rating", "IP20"),
                "input_voltage": "220-240VAC",
                "materials": p.get("materials"),
                "dimensions": p.get("dimensions"),
                "cutout": p.get("cutout"),
            },
            "structured_specs": {
                "Electrical": {
                    "Power": f"{wattage}W" if wattage else None,
                    "Input Voltage": "220-240VAC",
                    "Dimmable": "Yes (DALI / 0-10V / Triac)",
                },
                "Optical": {
                    "Lumen Output": f"{lumen}lm" if lumen else None,
                    "Efficacy": f"{efficacy} lm/W" if efficacy else None,
                    "CRI": f"{p.get('cri', 80)}+",
                    "UGR": f"<{p.get('ugr', 17)}",
                    "CCT": "3000K / 4000K / 6500K",
                },
                "Physical": {
                    "Dimensions": p.get("dimensions"),
                    "Cutout": p.get("cutout"),
                    "Materials": p.get("materials"),
                    "IP Rating": p.get("ip_rating", "IP20"),
                },
            },
        }
        docs.append(doc)
    
    # Remove existing ESPADA products first
    deleted = await db.products.delete_many({"family": "ESPADA"})
    print(f"Removed {deleted.deleted_count} existing ESPADA products")
    
    # Insert all
    if docs:
        result = await db.products.insert_many(docs)
        print(f"Inserted {len(result.inserted_ids)} ESPADA products")
    
    # Verify
    count = await db.products.count_documents({"family": "ESPADA"})
    print(f"Total ESPADA products in DB: {count}")
    
    # Category breakdown
    pipeline = [
        {"$match": {"family": "ESPADA"}},
        {"$group": {"_id": "$sub_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    breakdown = await db.products.aggregate(pipeline).to_list(20)
    print("\nSub-type breakdown:")
    for item in breakdown:
        print(f"  {item['_id']}: {item['count']}")
    
    # Also update search_documents
    search_docs = []
    for d in docs:
        sdoc = {
            "product_id": d["product_id"],
            "base_code": d["base_code"],
            "name": d["name"],
            "family": d["family"],
            "family_slug": d["family_slug"],
            "collection": d["collection"],
            "collection_slug": d["collection_slug"],
            "primary_category": d["category_slug"],
            "mounting_type": d["mounting_type"],
            "wattage": d["wattage"],
            "lumen_output": d["lumen_output"],
            "cri": d["cri"],
            "ip_rating": d["ip_rating"],
            "image": d["image"],
            "application_slugs": d["application_slugs"],
            "description": d["short_description"],
            "status": "active",
        }
        search_docs.append(sdoc)
    
    await db.search_documents.delete_many({"family": "ESPADA"})
    if search_docs:
        await db.search_documents.insert_many(search_docs)
        print(f"Inserted {len(search_docs)} ESPADA search documents")
    
    client.close()


async def main():
    print("=== ESPADA Catalogue Extraction ===\n")
    
    # Step 1: Parse products
    print("Step 1: Parsing products from PDF...")
    products = parse_products_from_pdf()
    print(f"Found {len(products)} unique products\n")
    
    # Show sample
    for p in products[:5]:
        print(f"  {p['base_code']}: {p.get('wattage','?')}W, {p.get('lumen_output','?')}lm, CRI {p.get('cri','?')}, {p['sub_type']}")
    print(f"  ... and {len(products)-5} more\n")
    
    # Step 2: Extract images
    print("Step 2: Extracting application images...")
    extract_application_images()
    print()
    
    # Step 3: Insert into MongoDB
    print("Step 3: Inserting products into MongoDB...")
    await insert_products(products)
    print("\n=== Done! ===")


if __name__ == "__main__":
    asyncio.run(main())
