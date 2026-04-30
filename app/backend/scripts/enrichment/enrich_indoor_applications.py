"""
Deep enrichment from Indoor Quickbook 2023 PDF:
1. Extract large lifestyle/application scene images
2. Parse per-family application text (use cases, CCT, finishes)
3. Update products with application_slugs, CCT values, finish options
4. Save scene images for application pages
"""
import asyncio, re, os, fitz
from motor.motor_asyncio import AsyncIOMotorClient
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
APP_IMG_DIR = "/app/frontend/public/images/applications"
SCENE_IMG_DIR = "/app/frontend/public/images/scenes"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(APP_IMG_DIR, exist_ok=True)
os.makedirs(SCENE_IMG_DIR, exist_ok=True)

# Map text keywords to application slugs
APP_SLUG_MAP = {
    'hotel': 'hotel-hospitality', 'retail': 'retail-commercial', 'museum': 'museum-gallery',
    'restaurant': 'restaurant-dining', 'gallery': 'museum-gallery', 'showroom': 'retail-commercial',
    'commercial': 'retail-commercial', 'residential': 'residential', 'office': 'office',
    'shop': 'retail-commercial', 'mall': 'retail-commercial', 'supermarket': 'retail-commercial',
    'exhibition': 'museum-gallery', 'lobby': 'hotel-hospitality', 'corridor': 'retail-commercial',
    'warehouse': 'industrial', 'hospital': 'healthcare', 'school': 'education',
    'villa': 'residential', 'bedroom': 'residential', 'livingroom': 'residential',
    'diningroom': 'residential', 'kitchen': 'residential', 'bathroom': 'residential',
    'closet': 'residential', 'wine cabinet': 'hotel-hospitality',
}

MIN_CCT = {3000, 4000, 5000}


def save_jpg(pil_img, path, quality=90):
    if pil_img.mode in ('RGBA', 'P', 'LA'):
        bg = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P': pil_img = pil_img.convert('RGBA')
        bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
        pil_img = bg
    elif pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')
    pil_img.save(path, 'JPEG', quality=quality, optimize=True)
    return path


def extract_image(doc, xref):
    try:
        base = doc.extract_image(xref)
        if not base or len(base["image"]) < 2000:
            return None
        pil = Image.open(BytesIO(base["image"]))
        if pil.width < 100 or pil.height < 100:
            return None
        return pil
    except:
        return None


async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]
    doc = fitz.open("/app/backend/indoor_quickbook_2023.pdf")

    # ====== PHASE 1: Parse per-family application data ======
    print("=== PHASE 1: Parsing family application data ===")
    family_data = {}  # family -> {applications, cct, finishes, scene_pages}
    current_family = None

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        text_lower = text.lower()

        # Detect family heading
        for l in lines[:5]:
            if (l.isupper() and 2 < len(l) < 30
                and not any(kw in l for kw in ['POWER','INPUT','LUMEN','DIM:','BEAM','CRI','IP ','RATING','FINISH','AVAILABLE','APPLICATION','CCT','BLACK','WHITE','GOLD'])
                and not any(c.isdigit() for c in l)):
                current_family = l.strip()

        if not current_family:
            continue

        if current_family not in family_data:
            family_data[current_family] = {
                'applications': set(), 'cct': set(), 'finishes': set(),
                'scene_pages': [], 'app_text': ''
            }

        fd = family_data[current_family]

        # Extract application keywords
        for kw, slug in APP_SLUG_MAP.items():
            if kw in text_lower:
                fd['applications'].add(slug)

        # Extract CCT values from "Available CCT" lines
        cct_match = re.search(r'(?:Available\s+CCT|CCT)[:\s]*([\d\s,/K]+)', text, re.I)
        if cct_match:
            ccts = re.findall(r'(\d{4,5})K?', cct_match.group(1))
            fd['cct'].update(int(c) for c in ccts)

        # Extract finishes from "Available Finishes" lines
        finish_match = re.search(r'Available\s+Finishes?[:\s]*([^\n]+)', text, re.I)
        if finish_match:
            finishes = [f.strip().title() for f in re.split(r'[,/|]+', finish_match.group(1)) if f.strip() and len(f.strip()) < 30]
            fd['finishes'].update(finishes)

        # Extract application description text
        app_match = re.search(r'Application[:\s]*([^\n]+)', text, re.I)
        if app_match and len(app_match.group(1)) > 10:
            fd['app_text'] = app_match.group(1).strip()

        # Track pages with large scene images
        imgs = page.get_images(full=True)
        for img_info in imgs:
            if img_info[2] * img_info[3] > 2000000:  # >2M pixels = scene image
                fd['scene_pages'].append((page_num, img_info[0], img_info[2], img_info[3]))

    print(f"Parsed {len(family_data)} families with application data")
    for fam, fd in sorted(family_data.items()):
        if fd['applications']:
            print(f"  {fam}: apps={fd['applications']}, cct={sorted(fd['cct']) if fd['cct'] else 'none'}, finishes={fd['finishes'] or 'none'}, scenes={len(fd['scene_pages'])}")

    # ====== PHASE 2: Extract scene/lifestyle images ======
    print("\n=== PHASE 2: Extracting scene/lifestyle images ===")
    scene_extracted = 0
    family_scene_images = {}  # family -> [image_paths]

    for fam, fd in family_data.items():
        if not fd['scene_pages']:
            continue
        # Pick the best (largest) scene image for this family
        best = max(fd['scene_pages'], key=lambda x: x[2] * x[3])
        pil = extract_image(doc, best[1])
        if not pil:
            continue

        fam_slug = fam.lower().replace(' ', '-').replace('_', '-')
        scene_path = os.path.join(SCENE_IMG_DIR, f"scene-{fam_slug}.jpg")
        save_jpg(pil, scene_path, quality=85)
        scene_extracted += 1
        family_scene_images[fam] = f"/images/scenes/scene-{fam_slug}.jpg"

        # Also save a second scene if available for variety
        if len(fd['scene_pages']) >= 3:
            sorted_scenes = sorted(fd['scene_pages'], key=lambda x: x[2]*x[3], reverse=True)
            second = sorted_scenes[1]
            pil2 = extract_image(doc, second[1])
            if pil2:
                scene_path2 = os.path.join(SCENE_IMG_DIR, f"scene-{fam_slug}-2.jpg")
                save_jpg(pil2, scene_path2, quality=85)
                scene_extracted += 1

    print(f"Extracted {scene_extracted} scene/lifestyle images")

    # ====== PHASE 3: Update products in DB ======
    print("\n=== PHASE 3: Updating products with application data ===")
    products_updated = 0
    families_updated = 0

    for fam, fd in family_data.items():
        if not fd['applications'] and not fd['cct'] and not fd['finishes']:
            continue

        app_slugs = sorted(fd['applications'])
        cct_values = sorted(fd['cct'] | MIN_CCT) if fd['cct'] else None
        finishes = sorted(fd['finishes']) if fd['finishes'] else None

        # Find all parent products in this family
        query = {"family": {"$regex": f"^{re.escape(fam)}$", "$options": "i"}, "is_parent": True}
        cursor = db.products.find(query, {"_id": 1, "application_slugs": 1, "cct_values": 1, "body_finish_normalized": 1, "images": 1, "configurator": 1, "structured_specs": 1})
        
        fam_count = 0
        async for prod in cursor:
            upd = {}

            # Merge application slugs
            existing_apps = set(prod.get("application_slugs") or [])
            new_apps = existing_apps | set(app_slugs)
            if new_apps != existing_apps:
                upd["application_slugs"] = sorted(new_apps)

            # Merge CCT values
            if cct_values:
                existing_cct = set(prod.get("cct_values") or [])
                merged_cct = sorted(existing_cct | set(cct_values))
                if set(merged_cct) != existing_cct:
                    upd["cct_values"] = merged_cct

            # Update configurator finishes
            if finishes:
                config = prod.get("configurator") or {}
                opts = config.get("options") or {}
                existing_finishes = set(opts.get("body_finish") or [])
                merged_finishes = sorted(existing_finishes | set(finishes))
                if merged_finishes != sorted(existing_finishes):
                    opts["body_finish"] = merged_finishes
                    config["options"] = opts
                    upd["configurator"] = config

            # Add scene image to product's image gallery
            scene_img = family_scene_images.get(fam)
            if scene_img:
                existing_imgs = prod.get("images") or []
                if scene_img not in existing_imgs:
                    upd["images"] = existing_imgs + [scene_img]

            # Update structured_specs with CCT and finish info
            if cct_values or finishes:
                ss = prod.get("structured_specs") or {}
                opt = ss.get("Optical", {})
                phys = ss.get("Physical", {})
                if cct_values and not opt.get("CCT Options"):
                    opt["CCT Options"] = ", ".join(f"{c}K" for c in cct_values)
                    ss["Optical"] = opt
                    upd["structured_specs"] = ss
                if finishes and not phys.get("Finish Options"):
                    phys["Finish Options"] = ", ".join(finishes)
                    ss["Physical"] = phys
                    upd["structured_specs"] = ss

            if upd:
                await db.products.update_one({"_id": prod["_id"]}, {"$set": upd})
                fam_count += 1

        if fam_count > 0:
            products_updated += fam_count
            families_updated += 1

    print(f"Updated {products_updated} products across {families_updated} families")

    # ====== PHASE 4: Update child variants too ======
    print("\n=== PHASE 4: Updating child variants ===")
    child_updated = 0
    for fam, fd in family_data.items():
        if not fd['applications']:
            continue
        app_slugs = sorted(fd['applications'])
        child_query = {"family": {"$regex": f"^{re.escape(fam)}$", "$options": "i"}, "parent_id": {"$exists": True}}
        cursor = db.products.find(child_query, {"_id": 1, "application_slugs": 1})
        async for cdoc in cursor:
            existing = set(cdoc.get("application_slugs") or [])
            merged = existing | set(app_slugs)
            if merged != existing:
                await db.products.update_one({"_id": cdoc["_id"]}, {"$set": {"application_slugs": sorted(merged)}})
                child_updated += 1
    print(f"Updated {child_updated} child variants with application slugs")

    # ====== SUMMARY ======
    print(f"\n=== SUMMARY ===")
    print(f"Families parsed: {len(family_data)}")
    print(f"Scene images extracted: {scene_extracted}")
    print(f"Products updated (parents): {products_updated}")
    print(f"Families updated: {families_updated}")
    print(f"Children updated: {child_updated}")

asyncio.run(main())
