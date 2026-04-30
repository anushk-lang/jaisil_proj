"""
Enrich LP Trimless Bendable Aluminum Profile products from catalogue PDF.
These products exist as SKU variants under parent base_code='LP'.
- Extract high-quality images from each page
- Map PDF product codes (LP.XXXX.DECO.A.1M) to DB SKUs (LP.XXXX.DECO.A.3M etc)
- Update variant image_url and product images
"""
import asyncio, re, os, fitz
from motor.motor_asyncio import AsyncIOMotorClient
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
os.makedirs(OUTPUT_DIR, exist_ok=True)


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


def get_base_pattern(code):
    """Strip length suffix to get the base pattern for matching.
    LP.1313.DECO.A.1M -> LP.1313.DECO
    LP.3013.R1 -> LP.3013.R1
    """
    parts = code.split('.')
    # Remove last part if it's a length like '1M', '2M', '3M'
    clean = []
    for p in parts:
        if re.match(r'^\d+M$', p):
            continue
        if p == 'A':  # finish indicator, keep
            continue
        clean.append(p)
    return '.'.join(clean)


async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]
    doc = fitz.open("/app/backend/lumipro_trimless_quickbook.pdf")

    # Step 1: Parse PDF for product codes and their page positions
    print("=== STEP 1: Parsing PDF ===")
    page_products = {}  # page_num -> [codes]
    all_codes = []

    for page_num in range(len(doc)):
        text = doc[page_num].get_text()
        codes = re.findall(r'(LP\.\d{4}\.\w+(?:\.\w+)*)', text)
        unique_codes = list(dict.fromkeys(codes))
        if unique_codes:
            page_products[page_num] = unique_codes
            all_codes.extend(unique_codes)

    all_codes = list(dict.fromkeys(all_codes))
    print(f"Found {len(all_codes)} unique product codes across {len(page_products)} pages")

    # Step 2: Find matching SKUs in DB
    print("\n=== STEP 2: Matching DB SKUs ===")
    # Get all LP parent product(s)
    lp_parents = []
    async for p in db.products.find({"base_code": "LP", "is_parent": True}, {"_id": 1, "skus": 1, "variants": 1, "images": 1}):
        lp_parents.append(p)
    print(f"LP parent products: {len(lp_parents)}")

    # Build SKU lookup: base_pattern -> [(parent_id, sku_index, sku_code)]
    sku_lookup = {}
    for parent in lp_parents:
        for i, sku in enumerate(parent.get("skus", [])):
            sku_code = sku.get("sku_code") or sku.get("sku", "")
            if "DECO" in sku_code or ".R1" in sku_code:
                # Get base pattern
                base = get_base_pattern(sku_code)
                sku_lookup.setdefault(base, []).append((parent["_id"], i, sku_code))

    # Match PDF codes to DB SKUs
    matched = {}
    for pdf_code in all_codes:
        pdf_base = get_base_pattern(pdf_code)
        if pdf_base in sku_lookup:
            matched[pdf_code] = sku_lookup[pdf_base]
        else:
            # Try partial matching
            for db_base, entries in sku_lookup.items():
                if pdf_base in db_base or db_base in pdf_base:
                    matched[pdf_code] = entries
                    break

    print(f"Matched {len(matched)}/{len(all_codes)} PDF codes to DB SKUs")
    for pdf_code, entries in matched.items():
        print(f"  {pdf_code} -> {[e[2] for e in entries[:3]]}")

    unmatched = [c for c in all_codes if c not in matched]
    if unmatched:
        print(f"Unmatched: {unmatched}")

    # Step 3: Extract images and map to products
    print("\n=== STEP 3: Extracting images ===")
    img_saved = 0
    code_to_image = {}

    for page_num, codes in page_products.items():
        page = doc[page_num]
        imgs = page.get_images(full=True)
        # Sort by area, largest first
        img_list = []
        for img_info in imgs:
            xref = img_info[0]
            w, h = img_info[2], img_info[3]
            if w * h > 50000:  # decent size
                pil = extract_image(doc, xref)
                if pil:
                    img_list.append((pil, pil.width * pil.height))

        if not img_list:
            continue

        img_list.sort(key=lambda x: x[1], reverse=True)

        # Map images to codes on this page
        for i, code in enumerate(codes):
            if i < len(img_list):
                if code not in code_to_image or img_list[i][1] > code_to_image[code][1]:
                    code_to_image[code] = img_list[i]

    # Save images
    for code, (pil_img, area) in code_to_image.items():
        # Use sanitized filename
        safe_name = code.replace('.', '_')
        out_path = os.path.join(OUTPUT_DIR, f"{safe_name}.jpg")
        save_jpg(pil_img, out_path)
        img_saved += 1

    print(f"Saved {img_saved} product images")

    # Step 4: Update DB with new images
    print("\n=== STEP 4: Updating DB ===")
    db_updated = 0

    for parent in lp_parents:
        parent_id = parent["_id"]
        skus = parent.get("skus", [])
        variants = parent.get("variants", [])
        images = parent.get("images", [])
        changed = False

        for pdf_code in all_codes:
            if pdf_code not in code_to_image:
                continue
            safe_name = pdf_code.replace('.', '_')
            img_path = f"/product-images/{safe_name}.jpg"

            # Update matching SKUs
            for i, sku in enumerate(skus):
                sku_code = sku.get("sku_code") or sku.get("sku", "")
                pdf_base = get_base_pattern(pdf_code)
                sku_base = get_base_pattern(sku_code)
                if pdf_base == sku_base or pdf_base in sku_base or sku_base in pdf_base:
                    skus[i]["image_url"] = img_path
                    changed = True

            # Update matching variants
            for i, var in enumerate(variants):
                var_sku = var.get("sku", "")
                pdf_base = get_base_pattern(pdf_code)
                var_base = get_base_pattern(var_sku)
                if pdf_base == var_base or pdf_base in var_base or var_base in pdf_base:
                    variants[i]["image_url"] = img_path
                    changed = True

            # Add to parent images if not already there
            if img_path not in images:
                images.append(img_path)
                changed = True

        if changed:
            upd = {"skus": skus, "images": images}
            if variants:
                upd["variants"] = variants
            await db.products.update_one({"_id": parent_id}, {"$set": upd})
            db_updated += 1

    # Also update child products that match
    child_updated = 0
    for pdf_code in all_codes:
        if pdf_code not in code_to_image:
            continue
        safe_name = pdf_code.replace('.', '_')
        img_path = f"/product-images/{safe_name}.jpg"
        pdf_base = get_base_pattern(pdf_code)

        # Find children with matching SKU patterns
        pattern = pdf_base.replace('.', r'\.')
        query = {
            "parent_id": {"$exists": True},
            "$or": [
                {"base_code": {"$regex": pattern, "$options": "i"}},
                {"sku": {"$regex": pattern, "$options": "i"}},
                {"skus.sku_code": {"$regex": pattern, "$options": "i"}}
            ]
        }
        cursor = db.products.find(query, {"_id": 1, "images": 1})
        async for child in cursor:
            child_imgs = child.get("images", [])
            if img_path not in child_imgs:
                child_imgs = [img_path] + child_imgs
            await db.products.update_one({"_id": child["_id"]}, {"$set": {"primary_image": img_path, "images": child_imgs}})
            child_updated += 1

    print(f"Parent products updated: {db_updated}")
    print(f"Child products updated: {child_updated}")

    # Step 5: Also extract lifestyle/application images
    print("\n=== STEP 5: Extracting scene images ===")
    scene_dir = "/app/frontend/public/images/scenes"
    os.makedirs(scene_dir, exist_ok=True)
    scene_count = 0

    for page_num in range(len(doc)):
        if page_num in page_products:
            continue  # Skip product pages
        page = doc[page_num]
        imgs = page.get_images(full=True)
        for img_info in imgs:
            xref = img_info[0]
            w, h = img_info[2], img_info[3]
            if w * h > 500000:
                pil = extract_image(doc, xref)
                if pil:
                    out_path = os.path.join(scene_dir, f"scene-trimless-profile-{scene_count+1}.jpg")
                    save_jpg(pil, out_path, quality=85)
                    scene_count += 1

    print(f"Extracted {scene_count} scene/lifestyle images")

    print(f"\n=== SUMMARY ===")
    print(f"Products in PDF: {len(all_codes)}")
    print(f"Matched to DB: {len(matched)}")
    print(f"Images saved: {img_saved}")
    print(f"Parent updates: {db_updated}, Child updates: {child_updated}")
    print(f"Scene images: {scene_count}")

asyncio.run(main())
