"""
FINAL Lumi-Ville Image Extraction - v3
KEY INSIGHT: The actual product cutout images on spec pages are SMALL (100-400px native).
The LARGE images are always application/scene photos used as page backgrounds.
Strategy:
1. Only extract from PRODUCT SPEC PAGES (pages with LV codes)
2. Skip the largest image on each page (always application/background)
3. Take medium-sized images that are fully visible on the page
4. Render at very high DPI (8x) to get clean product cutouts
5. Hero/application images go as SECONDARY only
"""
import fitz
import re
import os
import hashlib
from PIL import Image
import io
from pymongo import MongoClient
from collections import defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
client = MongoClient(MONGO_URL)
db = client[DB_NAME]

PDF_PATH = "/tmp/lumiville-catalogue.pdf"
IMG_DIR = "/app/frontend/public/product-images"
SKIP_XREFS = {1471, 1287}

doc = fitz.open(PDF_PATH)
LV_CODE = re.compile(r'(LV[LBUATR]+\d{4})', re.IGNORECASE)

print("=" * 60)
print("FINAL IMAGE EXTRACTION v3")
print("=" * 60)

# Step 1: Clean up previous extractions
for f in os.listdir(IMG_DIR):
    if f.startswith("LV") and ("_cutout." in f or "_prod_" in f or "_app_p" in f or "_clean." in f or "_hq_" in f):
        os.remove(os.path.join(IMG_DIR, f))
print("Cleaned previous extractions")

# Step 2: Scan all product pages
page_data = {}
for pg in range(doc.page_count):
    text = doc[pg].get_text().upper()
    codes = list(set(LV_CODE.findall(text)))
    if codes:
        page_data[pg] = codes

# Build family lookup
code_family = {}
for d in db.products.find({"base_code": {"$regex": "^LV"}, "is_parent": True}, {"_id": 0, "base_code": 1, "family": 1}):
    code_family[d["base_code"].upper()] = d["family"]

# Step 3: For each product page, extract the RIGHT product image
seen = set()
family_product_images = defaultdict(list)  # family -> [(code, path)]
family_app_images = defaultdict(list)

for pg, codes in sorted(page_data.items()):
    page = doc[pg]
    raw_images = page.get_images(full=True)
    
    # Get all non-logo images with their positions
    candidates = []
    for img_info in raw_images:
        xref = img_info[0]
        nw, nh = img_info[2], img_info[3]
        
        if xref in SKIP_XREFS or nw < 30 or nh < 30:
            continue
        
        rects = page.get_image_rects(xref)
        rect = rects[0] if rects else None
        
        candidates.append({
            "xref": xref, "nw": nw, "nh": nh, "rect": rect,
            "area": nw * nh,
            "aspect": nw / nh if nh > 0 else 0,
        })
    
    if not candidates:
        continue
    
    # Sort by area
    candidates.sort(key=lambda x: x["area"], reverse=True)
    
    # The LARGEST image is almost always the application/background photo
    # The product cutouts are medium-sized images
    # Key heuristic: product cutout is typically:
    #   - NOT the largest image (unless page only has 1-2 images)
    #   - Has reasonable aspect ratio (0.3 - 3.0)
    #   - Is positioned within the visible page area (y0 >= 0)
    
    # Separate into categories
    bg_images = []  # Background/application images (largest)
    product_candidates = []  # Potential product cutouts
    
    for cand in candidates:
        rect = cand["rect"]
        is_offpage = rect and (rect.y0 < -100 or rect.x0 < -100) if rect else False
        is_very_large = cand["area"] > 800000  # >800K pixels likely background
        is_extreme_ratio = cand["aspect"] < 0.15 or cand["aspect"] > 6.0
        
        if is_extreme_ratio:
            continue  # Skip extremely narrow/wide
        
        if is_offpage or (is_very_large and len(candidates) > 2):
            bg_images.append(cand)
        else:
            product_candidates.append(cand)
    
    # If no product candidates found (page only has bg images), take the largest as product
    if not product_candidates and bg_images:
        product_candidates = [bg_images[0]]
    
    # Take the best product candidate (largest with good aspect ratio)
    for pc_idx, pc in enumerate(product_candidates):
        if pc_idx >= 2:  # Max 2 product images per page
            break
        
        xref = pc["xref"]
        nw, nh = pc["nw"], pc["nh"]
        rect = pc["rect"]
        
        # Determine target code
        target_code = codes[min(pc_idx, len(codes) - 1)].upper()
        family = code_family.get(target_code, "")
        
        try:
            # Extract or render the image
            if nw >= 300 and nh >= 300:
                # Direct extraction - good enough native resolution
                base_img = doc.extract_image(xref)
                if not base_img:
                    continue
                img_bytes = base_img["image"]
                ihash = hashlib.md5(img_bytes).hexdigest()[:12]
                if ihash in seen:
                    continue
                seen.add(ihash)
                
                pil_img = Image.open(io.BytesIO(img_bytes))
                if pil_img.mode == 'CMYK':
                    pil_img = pil_img.convert('RGB')
                
                filename = f"{target_code}_product.png"
                filepath = os.path.join(IMG_DIR, filename)
                pil_img.save(filepath, "PNG")
                
                family_product_images[family].append((target_code, f"/product-images/{filename}"))
                
            elif rect and not rect.is_empty:
                # Render page region at high DPI
                clip = rect & page.rect
                if clip.is_empty or clip.width < 5 or clip.height < 5:
                    clip = fitz.Rect(max(0, rect.x0), max(0, rect.y0), 
                                     min(page.rect.width, rect.x1), min(page.rect.height, rect.y1))
                    if clip.is_empty or clip.width < 5:
                        continue
                
                target_px = 600
                zoom = max(target_px / clip.width, target_px / clip.height, 6.0)
                zoom = min(zoom, 12.0)
                
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat, clip=clip)
                
                if pix.width < 80 or pix.height < 80:
                    continue
                
                phash = hashlib.md5(pix.tobytes()[:500]).hexdigest()[:12]
                if phash in seen:
                    continue
                seen.add(phash)
                
                filename = f"{target_code}_product.png"
                filepath = os.path.join(IMG_DIR, filename)
                pix.save(filepath)
                
                family_product_images[family].append((target_code, f"/product-images/{filename}"))
            
        except Exception as e:
            continue

# Step 4: Extract application images from hero pages (pages before product pages)
for pg in sorted(page_data.keys()):
    hero_pg = pg - 1
    if hero_pg < 0 or hero_pg in page_data:
        continue  # Skip if hero page is also a product page
    
    hero_page = doc[hero_pg]
    hero_images = hero_page.get_images(full=True)
    
    codes = page_data[pg]
    
    for img_info in hero_images:
        xref = img_info[0]
        nw, nh = img_info[2], img_info[3]
        
        if xref in SKIP_XREFS or nw < 400 or nh < 400:
            continue
        
        try:
            base_img = doc.extract_image(xref)
            if not base_img:
                continue
            img_bytes = base_img["image"]
            ihash = hashlib.md5(img_bytes).hexdigest()[:12]
            if ihash in seen:
                continue
            seen.add(ihash)
            
            first_code = sorted(codes)[0].upper()
            family = code_family.get(first_code, "")
            
            filename = f"{first_code}_scene.png"
            filepath = os.path.join(IMG_DIR, filename)
            
            pil_img = Image.open(io.BytesIO(img_bytes))
            if pil_img.mode == 'CMYK':
                pil_img = pil_img.convert('RGB')
            pil_img.save(filepath, "PNG")
            
            for code in codes:
                fam = code_family.get(code.upper(), family)
                family_app_images[fam].append(f"/product-images/{filename}")
            
        except:
            continue
        
        break  # Only 1 app image per hero page

doc.close()

print(f"Families with product images: {len(family_product_images)}")
print(f"Families with app images: {len(family_app_images)}")
print(f"Total product images: {sum(len(v) for v in family_product_images.values())}")

# Step 5: Update MongoDB
print("\n--- Updating MongoDB ---")
updated = 0

# Get all LV products
all_products = list(db.products.find(
    {"base_code": {"$regex": "^LV"}},
    {"_id": 1, "base_code": 1, "family": 1, "is_parent": 1, "images": 1}
))

for prod in all_products:
    fam = prod["family"]
    code = prod["base_code"].upper()
    
    prod_imgs = family_product_images.get(fam, [])
    app_imgs = family_app_images.get(fam, [])
    
    # Get existing original images (pre-extraction .jpg files)
    existing = prod.get("images", [])
    originals = [i for i in existing if i.endswith(".jpg") or i.endswith(".JPG")]
    originals = [i for i in originals if os.path.exists(f"/app/frontend/public{i}") and "LUMIVILLE" not in i]
    
    # Build final image list: product cutouts first, then originals, then app images
    product_paths = [path for _, path in prod_imgs]
    app_paths = list(dict.fromkeys(app_imgs))
    
    final = list(dict.fromkeys(product_paths + originals + app_paths))
    
    if not final:
        # No images at all - skip (user says keep without image)
        continue
    
    update = {
        "images": final,
        "primary_image": final[0],
    }
    if prod.get("is_parent"):
        update["hero_image"] = final[0]
    
    db.products.update_one({"_id": prod["_id"]}, {"$set": update})
    updated += 1

print(f"Products updated: {updated}")

# Step 6: Stats
no_image_parents = list(db.products.find(
    {"base_code": {"$regex": "^LV"}, "is_parent": True,
     "$or": [{"images": []}, {"images": {"$exists": False}}]},
    {"_id": 0, "base_code": 1, "family": 1}
))

print(f"\nParents with NO images: {len(no_image_parents)}")
for p in no_image_parents:
    print(f"  {p['family']} ({p['base_code']})")

# Step 7: Rebuild search index
print("\nRebuilding search index...")
import subprocess
result = subprocess.run(["python3", "/app/backend/pim/phase2b_index.py"], capture_output=True, text=True, cwd="/app/backend")
print("Search index rebuilt" if result.returncode == 0 else f"Error: {result.stderr[-200:]}")

print("\nDONE!")
