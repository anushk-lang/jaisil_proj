"""
DEFINITIVE Lumi-Ville image extraction.
- Skips known logos (xref 1471, 1287)
- Renders product images at 5x DPI from page regions
- For large embedded images (>400px), extracts directly
- Uses hero pages as application images
- Assigns to specific product codes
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

# Known logo/reference xrefs to ALWAYS skip
SKIP_XREFS = {1471, 1287}

doc = fitz.open(PDF_PATH)
LV_CODE = re.compile(r'(LV[LBUATR]+\d{4})', re.IGNORECASE)

print("=" * 70)
print("DEFINITIVE LUMI-VILLE IMAGE EXTRACTION")
print("=" * 70)

# First, clean up ALL old extracted images
old_count = 0
for f in os.listdir(IMG_DIR):
    if f.startswith("LV") and ("_clean." in f or "_hq_" in f or "_p" in f or "_app_" in f):
        os.remove(os.path.join(IMG_DIR, f))
        old_count += 1
print(f"Cleaned up {old_count} old extracted images")

# ============================================
# PASS 1: Map pages to product codes and classify
# ============================================
print("\n--- Pass 1: Mapping pages ---")

page_info = {}
for pg in range(doc.page_count):
    text = doc[pg].get_text()
    codes = list(set(LV_CODE.findall(text.upper())))
    page_info[pg] = {
        "codes": codes,
        "is_product_page": len(codes) > 0,
        "text": text
    }

# ============================================
# PASS 2: Extract product images from spec pages
# ============================================
print("\n--- Pass 2: Extracting product images ---")

seen_hashes = set()
family_images = defaultdict(dict)  # family -> {"product": [paths], "app": [paths]}
code_to_family = {}

# Build code->family lookup
for doc_item in db.products.find({"base_code": {"$regex": "^LV"}, "is_parent": True}, {"_id": 0, "base_code": 1, "family": 1}):
    code_to_family[doc_item["base_code"].upper()] = doc_item["family"]

product_imgs_saved = 0
app_imgs_saved = 0

for pg in range(doc.page_count):
    info = page_info[pg]
    page = doc[pg]
    raw_images = page.get_images(full=True)
    
    # Get all non-logo images with their bounding boxes
    candidates = []
    for img_info in raw_images:
        xref = img_info[0]
        native_w, native_h = img_info[2], img_info[3]
        
        if xref in SKIP_XREFS:
            continue
        if native_w < 30 or native_h < 30:
            continue
        
        rects = page.get_image_rects(xref)
        if not rects:
            continue
        
        rect = rects[0]
        candidates.append({
            "xref": xref,
            "native_w": native_w,
            "native_h": native_h,
            "rect": rect,
            "page_w": rect.width,
            "page_h": rect.height,
            "area": native_w * native_h,
        })
    
    if not candidates:
        continue
    
    # Sort by native resolution (largest first)
    candidates.sort(key=lambda x: x["area"], reverse=True)
    
    if info["is_product_page"]:
        # PRODUCT PAGE: Extract the best product cutout image(s)
        codes = info["codes"]
        
        for ci, cand in enumerate(candidates):
            xref = cand["xref"]
            native_w = cand["native_w"]
            native_h = cand["native_h"]
            rect = cand["rect"]
            
            # Determine target code
            if ci < len(codes):
                target_code = codes[ci].upper()
            else:
                target_code = codes[0].upper()
            
            family = code_to_family.get(target_code, "")
            
            try:
                if native_w >= 400 and native_h >= 400:
                    # Large enough - extract directly
                    base_img = doc.extract_image(xref)
                    if not base_img:
                        continue
                    img_bytes = base_img["image"]
                    img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
                    if img_hash in seen_hashes:
                        continue
                    seen_hashes.add(img_hash)
                    
                    filename = f"{target_code}_prod_p{pg}.png"
                    filepath = os.path.join(IMG_DIR, filename)
                    
                    # Convert to PNG if needed
                    pil_img = Image.open(io.BytesIO(img_bytes))
                    pil_img.save(filepath, "PNG")
                    
                    img_path = f"/product-images/{filename}"
                    if family not in family_images:
                        family_images[family] = {"product": [], "app": [], "code": target_code}
                    family_images[family]["product"].append(img_path)
                    product_imgs_saved += 1
                    
                else:
                    # Small native - render from page at high DPI
                    clip = rect
                    # Ensure clip is within page bounds (some images extend off-page)
                    page_rect = page.rect
                    clip = clip & page_rect  # intersection
                    
                    if clip.is_empty or clip.width < 10 or clip.height < 10:
                        continue
                    
                    # Calculate zoom to get at least 400px output
                    target_size = 600
                    zoom = max(target_size / clip.width, target_size / clip.height, 5.0)
                    zoom = min(zoom, 10.0)  # Cap at 10x
                    
                    mat = fitz.Matrix(zoom, zoom)
                    pix = page.get_pixmap(matrix=mat, clip=clip)
                    
                    if pix.width < 100 or pix.height < 100:
                        continue
                    
                    pix_hash = hashlib.md5(pix.tobytes()[:500]).hexdigest()[:12]
                    if pix_hash in seen_hashes:
                        continue
                    seen_hashes.add(pix_hash)
                    
                    filename = f"{target_code}_prod_p{pg}.png"
                    filepath = os.path.join(IMG_DIR, filename)
                    pix.save(filepath)
                    
                    img_path = f"/product-images/{filename}"
                    if family not in family_images:
                        family_images[family] = {"product": [], "app": [], "code": target_code}
                    family_images[family]["product"].append(img_path)
                    product_imgs_saved += 1
                
            except Exception as e:
                continue
            
            # Only take the best 2 product images per page
            if ci >= 1:
                break
    
    else:
        # NON-PRODUCT PAGE: Check for hero/application images
        # Only take large, high-quality images
        for cand in candidates:
            if cand["native_w"] < 500 or cand["native_h"] < 400:
                continue
            
            xref = cand["xref"]
            
            # Find nearest product codes
            target_codes = []
            for look in range(pg + 1, min(pg + 4, doc.page_count)):
                if page_info[look]["is_product_page"]:
                    target_codes = page_info[look]["codes"]
                    break
            if not target_codes:
                for look in range(pg - 1, max(pg - 3, -1), -1):
                    if page_info[look]["is_product_page"]:
                        target_codes = page_info[look]["codes"]
                        break
            if not target_codes:
                continue
            
            try:
                base_img = doc.extract_image(xref)
                if not base_img:
                    continue
                img_bytes = base_img["image"]
                img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
                if img_hash in seen_hashes:
                    continue
                seen_hashes.add(img_hash)
                
                first_code = sorted(target_codes)[0].upper()
                family = code_to_family.get(first_code, "")
                
                filename = f"{first_code}_app_p{pg}.png"
                filepath = os.path.join(IMG_DIR, filename)
                
                pil_img = Image.open(io.BytesIO(img_bytes))
                if pil_img.mode == 'CMYK':
                    pil_img = pil_img.convert('RGB')
                pil_img.save(filepath, "PNG")
                
                img_path = f"/product-images/{filename}"
                # Assign to ALL codes on the nearest product page
                for code in target_codes:
                    c = code.upper()
                    fam = code_to_family.get(c, family)
                    if fam not in family_images:
                        family_images[fam] = {"product": [], "app": [], "code": c}
                    family_images[fam]["app"].append(img_path)
                
                app_imgs_saved += 1
                
            except Exception as e:
                continue
            
            break  # Only take the best application image per page

doc.close()

print(f"Product images saved: {product_imgs_saved}")
print(f"Application images saved: {app_imgs_saved}")
print(f"Families with images: {len(family_images)}")

# ============================================
# PASS 3: Update MongoDB
# ============================================
print("\n--- Pass 3: Updating MongoDB ---")

updated_count = 0
for family, imgs in family_images.items():
    product_imgs = imgs.get("product", [])
    app_imgs = imgs.get("app", [])
    
    if not product_imgs and not app_imgs:
        continue
    
    # Get all products in this family
    products = list(db.products.find(
        {"family": family, "base_code": {"$regex": "^LV"}},
        {"_id": 1, "base_code": 1, "is_parent": 1, "images": 1}
    ))
    
    for prod in products:
        existing = prod.get("images", [])
        # Keep original .jpg images that exist on disk
        kept = []
        for img in existing:
            if "_ai." in img:
                continue  # Remove AI images
            if "LUMIVILLE.jpg" in img:
                continue  # Remove placeholder
            full_path = f"/app/frontend/public{img}"
            if os.path.exists(full_path):
                kept.append(img)
        
        # Build final: product cutouts first, then kept originals (dedup), then app images
        final = list(dict.fromkeys(product_imgs + kept + app_imgs))
        
        update = {"images": final}
        if final:
            update["primary_image"] = final[0]
        if prod.get("is_parent") and product_imgs:
            update["hero_image"] = product_imgs[0]
        
        db.products.update_one({"_id": prod["_id"]}, {"$set": update})
        updated_count += 1

print(f"Products updated: {updated_count}")

# ============================================
# PASS 4: Handle products with no images
# ============================================
print("\n--- Pass 4: Fixing remaining gaps ---")

# Find products still with no valid images
empty_products = list(db.products.find(
    {"base_code": {"$regex": "^LV"}, "is_parent": True,
     "$or": [{"images": []}, {"images": {"$size": 0}}, {"images": {"$exists": False}}, {"primary_image": None}]},
    {"_id": 1, "base_code": 1, "family": 1, "parent_id": 1}
))

# Also check for broken image paths
broken_parents = []
for prod in db.products.find({"base_code": {"$regex": "^LV"}, "is_parent": True}, 
                              {"_id": 1, "base_code": 1, "family": 1, "images": 1, "primary_image": 1}):
    primary = prod.get("primary_image")
    if primary:
        full_path = f"/app/frontend/public{primary}"
        if not os.path.exists(full_path):
            broken_parents.append(prod)
    elif not prod.get("images"):
        broken_parents.append(prod)

print(f"Parents with no/broken primary image: {len(broken_parents)}")

# Try to fix from siblings
fixed = 0
for prod in broken_parents:
    family = prod["family"]
    # Find a sibling with a working image
    sibling = db.products.find_one(
        {"family": family, "base_code": {"$regex": "^LV"}, 
         "primary_image": {"$exists": True, "$ne": None}},
        {"_id": 0, "images": 1, "primary_image": 1}
    )
    if sibling and sibling.get("primary_image"):
        full_path = f"/app/frontend/public{sibling['primary_image']}"
        if os.path.exists(full_path):
            db.products.update_one(
                {"_id": prod["_id"]},
                {"$set": {"images": sibling["images"], "primary_image": sibling["primary_image"], "hero_image": sibling["primary_image"]}}
            )
            fixed += 1
            continue
    
    # If no sibling, keep empty (user said "keep without image if not available")
    print(f"  NO IMAGE: {prod['family']} ({prod['base_code']})")

print(f"Fixed from siblings: {fixed}")

# Propagate to variants
print("\n--- Propagating to variants ---")
parents_with_imgs = list(db.products.find(
    {"base_code": {"$regex": "^LV"}, "is_parent": True, "images": {"$exists": True, "$ne": []}},
    {"_id": 0, "product_id": 1, "images": 1, "primary_image": 1}
))

variant_updated = 0
for parent in parents_with_imgs:
    result = db.products.update_many(
        {"parent_id": parent["product_id"],
         "$or": [{"images": []}, {"primary_image": None}, 
                 {"images": {"$elemMatch": {"$regex": "_ai\\."}}}]},
        {"$set": {"images": parent["images"], "primary_image": parent.get("primary_image")}}
    )
    variant_updated += result.modified_count

print(f"Variants updated: {variant_updated}")

# ============================================
# FINAL STATS
# ============================================
print(f"\n{'='*70}")
print("FINAL STATS")
print(f"{'='*70}")

total = db.products.count_documents({"base_code": {"$regex": "^LV"}})
with_imgs = db.products.count_documents({"base_code": {"$regex": "^LV"}, "images": {"$ne": [], "$exists": True}})
with_primary = db.products.count_documents({"base_code": {"$regex": "^LV"}, "primary_image": {"$exists": True, "$ne": None}})
parents_no_img = db.products.count_documents({"base_code": {"$regex": "^LV"}, "is_parent": True, "$or": [{"images": []}, {"images": {"$exists": False}}]})

print(f"Total LV products: {total}")
print(f"With images: {with_imgs}")
print(f"With primary image: {with_primary}")
print(f"Parents with NO image: {parents_no_img}")
print(f"Product images extracted: {product_imgs_saved}")
print(f"Application images extracted: {app_imgs_saved}")
print("DONE!")
