"""
Targeted fix for Lumi-Ville product images.
Strategy: For product spec pages, the product cutout is typically NOT the largest image
(which is the application background). Instead, pick the most square-shaped medium image.
For hero pages, pick the largest square-shaped image.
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

print("TARGETED IMAGE FIX")
print("=" * 60)

# Get ALL LV parent products
parents = list(db.products.find(
    {"base_code": {"$regex": "^LV", "$options": "i"}, "is_parent": True},
    {"_id": 1, "base_code": 1, "family": 1, "primary_image": 1, "images": 1}
).sort("family", 1))

# Check which parents have bad images
bad_parents = []
for p in parents:
    primary = p.get("primary_image")
    if not primary:
        bad_parents.append(p)
        continue
    
    filepath = f"/app/frontend/public{primary}"
    if not os.path.exists(filepath):
        bad_parents.append(p)
        continue
    
    try:
        img = Image.open(filepath)
        w, h = img.size
        # Bad if too narrow, too small, or extreme aspect
        aspect = w / h if h > 0 else 0
        if w < 150 or h < 150 or aspect < 0.25 or aspect > 4.0:
            bad_parents.append(p)
    except:
        bad_parents.append(p)

print(f"Parents needing image fix: {len(bad_parents)}")

# Map pages to codes
code_pages = defaultdict(list)
for pg in range(doc.page_count):
    text = doc[pg].get_text().upper()
    codes = LV_CODE.findall(text)
    for code in codes:
        code_pages[code.upper()].append(pg)

def score_product_image(xref, native_w, native_h, rect, page):
    """Score an image based on how likely it is a product cutout (not application/logo)."""
    if xref in SKIP_XREFS:
        return -1
    if native_w < 50 or native_h < 50:
        return -1
    
    aspect = native_w / native_h
    
    # Ideal product cutout: moderate size, somewhat square
    # Score components:
    
    # 1. Size bonus (but not TOO large - panoramic app images are huge)
    area = native_w * native_h
    if area > 3000000:  # >3MP = likely panoramic application photo
        size_score = 0.3
    elif area > 500000:
        size_score = 1.0
    elif area > 100000:
        size_score = 0.8
    elif area > 10000:
        size_score = 0.5
    else:
        size_score = 0.2
    
    # 2. Aspect ratio bonus (product cutouts tend to be 0.4-2.5)
    if 0.5 <= aspect <= 2.0:
        aspect_score = 1.0  # Ideal for product cutout
    elif 0.3 <= aspect <= 3.0:
        aspect_score = 0.6
    else:
        aspect_score = 0.1  # Very wide/tall = not a product cutout
    
    # 3. Position bonus - product images are typically on the upper half of page
    if rect:
        # Images that are partially off-page are often actual product images
        # placed as background decorations (common in this catalogue)
        if rect.y0 < 0:
            # Off-page to the top - could be a large product hero
            pos_score = 0.8
        elif rect.y0 < 400:
            pos_score = 1.0  # Upper portion
        else:
            pos_score = 0.7  # Lower portion
    else:
        pos_score = 0.5
    
    return size_score * aspect_score * pos_score * area

def extract_best_product_image(code, family):
    """Extract the best product cutout image for a given code."""
    pages = code_pages.get(code.upper(), [])
    
    best = None
    best_score = 0
    
    # Check product spec pages
    for pg in pages:
        page = doc[pg]
        images = page.get_images(full=True)
        
        for img_info in images:
            xref = img_info[0]
            native_w, native_h = img_info[2], img_info[3]
            
            rects = page.get_image_rects(xref)
            rect = rects[0] if rects else None
            
            score = score_product_image(xref, native_w, native_h, rect, page)
            if score > best_score:
                best_score = score
                best = {"xref": xref, "w": native_w, "h": native_h, "page": pg, "rect": rect}
    
    # Also check hero page (1 page before first product page)
    if pages:
        hero_pg = min(pages) - 1
        if hero_pg >= 0:
            page = doc[hero_pg]
            images = page.get_images(full=True)
            
            for img_info in images:
                xref = img_info[0]
                native_w, native_h = img_info[2], img_info[3]
                
                if xref in SKIP_XREFS:
                    continue
                if native_w < 200 or native_h < 200:
                    continue
                
                aspect = native_w / native_h
                # On hero pages, prefer squarish images (likely product shots)
                # over panoramic ones (application scenes)
                if 0.5 <= aspect <= 2.0:
                    rects = page.get_image_rects(xref)
                    rect = rects[0] if rects else None
                    
                    # Give hero page product images a bonus
                    score = score_product_image(xref, native_w, native_h, rect, page) * 1.5
                    if score > best_score:
                        best_score = score
                        best = {"xref": xref, "w": native_w, "h": native_h, "page": hero_pg, "rect": rect, "is_hero": True}
    
    if not best:
        return None
    
    # Extract the image
    try:
        xref = best["xref"]
        native_w = best["w"]
        native_h = best["h"]
        pg = best["page"]
        rect = best.get("rect")
        
        # If native resolution is good enough (>300px both dims), extract directly
        if native_w >= 300 and native_h >= 300:
            base_img = doc.extract_image(xref)
            if base_img:
                img_bytes = base_img["image"]
                pil_img = Image.open(io.BytesIO(img_bytes))
                if pil_img.mode == 'CMYK':
                    pil_img = pil_img.convert('RGB')
                
                filename = f"{code}_cutout.png"
                filepath = os.path.join(IMG_DIR, filename)
                pil_img.save(filepath, "PNG", quality=95)
                return f"/product-images/{filename}"
        
        # Otherwise, render the page region at high DPI
        if rect:
            page = doc[pg]
            # Clip to page bounds
            clip = rect & page.rect
            if clip.is_empty or clip.width < 10 or clip.height < 10:
                # Use the full rect even if off-page
                clip = rect
            
            # Calculate zoom for ~600px output
            target = 600
            zoom = max(target / max(clip.width, 1), target / max(clip.height, 1), 4.0)
            zoom = min(zoom, 10.0)
            
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat, clip=clip)
            
            if pix.width >= 100 and pix.height >= 100:
                filename = f"{code}_cutout.png"
                filepath = os.path.join(IMG_DIR, filename)
                pix.save(filepath)
                return f"/product-images/{filename}"
        
        # Last resort: extract whatever we have
        base_img = doc.extract_image(xref)
        if base_img:
            img_bytes = base_img["image"]
            filename = f"{code}_cutout.png"
            filepath = os.path.join(IMG_DIR, filename)
            pil_img = Image.open(io.BytesIO(img_bytes))
            if pil_img.mode == 'CMYK':
                pil_img = pil_img.convert('RGB')
            pil_img.save(filepath, "PNG")
            return f"/product-images/{filename}"
    
    except Exception as e:
        print(f"  Error extracting {code}: {e}")
    
    return None

# Fix each bad parent
fixed = 0
no_image_families = []

for p in bad_parents:
    code = p["base_code"].upper()
    family = p["family"]
    
    img_path = extract_best_product_image(code, family)
    
    if img_path:
        # Verify the extracted image is good
        filepath = f"/app/frontend/public{img_path}"
        try:
            img = Image.open(filepath)
            w, h = img.size
            aspect = w / h if h > 0 else 0
            if w < 80 or h < 80 or aspect < 0.15 or aspect > 6.0:
                print(f"  BAD QUALITY {family} ({code}): {w}x{h} aspect={aspect:.2f} - skipping")
                no_image_families.append(family)
                continue
        except:
            no_image_families.append(family)
            continue
        
        # Update parent
        existing_imgs = p.get("images", [])
        # Keep existing good images, prepend new cutout
        kept = [i for i in existing_imgs if os.path.exists(f"/app/frontend/public{i}") and i != img_path]
        final = [img_path] + kept
        
        db.products.update_one(
            {"_id": p["_id"]},
            {"$set": {"primary_image": img_path, "hero_image": img_path, "images": final}}
        )
        
        # Update variants too
        db.products.update_many(
            {"family": family, "base_code": {"$regex": "^LV"}, "_id": {"$ne": p["_id"]}},
            {"$set": {"primary_image": img_path}}
        )
        # Update variant images array
        for variant in db.products.find({"family": family, "base_code": {"$regex": "^LV"}, "_id": {"$ne": p["_id"]}}, {"_id": 1, "images": 1}):
            v_imgs = variant.get("images", [])
            v_kept = [i for i in v_imgs if os.path.exists(f"/app/frontend/public{i}") and i != img_path]
            v_final = [img_path] + v_kept
            db.products.update_one({"_id": variant["_id"]}, {"$set": {"images": v_final}})
        
        fixed += 1
        print(f"  FIXED {family} ({code}): {img_path}")
    else:
        no_image_families.append(family)
        print(f"  NO IMAGE {family} ({code})")

doc.close()

print(f"\nFixed: {fixed}")
print(f"No image found: {len(no_image_families)}")
if no_image_families:
    print(f"  Families: {no_image_families}")

# Rebuild search index
print("\nRebuilding search index...")
import subprocess
result = subprocess.run(["python3", "/app/backend/pim/phase2b_index.py"], capture_output=True, text=True, cwd="/app/backend")
print("Search index rebuilt" if result.returncode == 0 else f"Index error: {result.stderr[-200:]}")

print("\nDONE!")
