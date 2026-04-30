"""
Lumi-Ville Catalogue Image Extraction Script
Extracts product cutouts and application images from the 455-page PDF,
assigns them to specific LV product codes in MongoDB.
"""
import fitz
import re
import os
import hashlib
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

# Config
PDF_PATH = "/tmp/lumiville-catalogue.pdf"
OUTPUT_DIR = "/app/backend/static/product-images"
MIN_PRODUCT_IMG_SIZE = 100  # Min dimension for product cutouts
MIN_APP_IMG_SIZE = 500      # Min dimension for application/hero images
LV_PATTERN = re.compile(r'LV[LUA]\d{4}', re.IGNORECASE)

# MongoDB
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
client = MongoClient(MONGO_URL)
db = client[DB_NAME]

print("=" * 70)
print("LUMI-VILLE CATALOGUE IMAGE EXTRACTION")
print("=" * 70)

doc = fitz.open(PDF_PATH)
print(f"PDF loaded: {doc.page_count} pages")

# ============================================
# STEP 1: Scan all pages and classify them
# ============================================
print("\n--- Step 1: Scanning pages ---")

page_data = {}  # page_num -> {codes: set, images: list, is_product_page: bool}
seen_hashes = set()  # Track duplicate images

for page_num in range(doc.page_count):
    page = doc[page_num]
    text = page.get_text().upper()
    codes = set(LV_PATTERN.findall(text))
    images = page.get_images(full=True)
    
    page_data[page_num] = {
        "codes": codes,
        "images": images,
        "is_product_page": len(codes) > 0,
        "text_snippet": text[:200]
    }

product_pages = [p for p, d in page_data.items() if d["is_product_page"]]
print(f"Product pages: {len(product_pages)}")
print(f"Non-product pages: {doc.page_count - len(product_pages)}")

# ============================================
# STEP 2: Extract product cutout images
# ============================================
print("\n--- Step 2: Extracting product images ---")

product_images_saved = 0
product_image_map = defaultdict(list)  # base_code -> [image_paths]

for page_num in product_pages:
    data = page_data[page_num]
    codes = sorted(data["codes"])
    page = doc[page_num]
    
    # Get images sorted by size (largest first)
    img_list = []
    for img_info in data["images"]:
        xref = img_info[0]
        w, h = img_info[2], img_info[3]
        if w >= MIN_PRODUCT_IMG_SIZE and h >= MIN_PRODUCT_IMG_SIZE:
            img_list.append((xref, w, h, w * h))
    
    img_list.sort(key=lambda x: x[3], reverse=True)
    
    if not img_list or not codes:
        continue
    
    # Extract up to top N images (skip common logos/headers)
    extracted_for_page = 0
    for xref, w, h, area in img_list:
        # Skip very small images (likely icons/logos)
        if w < 120 or h < 120:
            continue
        # Skip the lumiville logo (146x185 appears on every page)
        if (w == 146 and h == 185) or (w == 63 and h == 23):
            continue
            
        try:
            base_image = doc.extract_image(xref)
            if not base_image:
                continue
            
            img_bytes = base_image["image"]
            img_ext = base_image["ext"]
            
            # Skip duplicates via hash
            img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
            if img_hash in seen_hashes:
                continue
            seen_hashes.add(img_hash)
            
            # Determine which code this image belongs to
            # If single code on page, assign to it
            # If multiple codes, assign to first code (usually the main product)
            if len(codes) == 1:
                target_code = codes[0]
            else:
                # Assign to each code if it's a product cutout (smaller images)
                # Large images are shared across all codes on the page
                if area > 200000:  # Large image = likely shared
                    target_code = codes[0]  # Assign to first
                else:
                    # Try to assign based on position order
                    idx = min(extracted_for_page, len(codes) - 1)
                    target_code = codes[idx]
            
            filename = f"{target_code}_p{page_num}.{img_ext}"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, "wb") as f:
                f.write(img_bytes)
            
            product_image_map[target_code].append(f"/product-images/{filename}")
            product_images_saved += 1
            extracted_for_page += 1
            
        except Exception as e:
            continue

print(f"Product images extracted: {product_images_saved}")
print(f"Products with new images: {len(product_image_map)}")

# ============================================
# STEP 3: Extract application/hero images
# ============================================
print("\n--- Step 3: Extracting application images ---")

app_images_saved = 0
app_image_map = defaultdict(list)  # base_code -> [app_image_paths]

for page_num in range(doc.page_count):
    data = page_data[page_num]
    
    # Only process non-product pages with large images
    if data["is_product_page"]:
        continue
    
    page = doc[page_num]
    
    # Find large images on this page
    large_images = []
    for img_info in data["images"]:
        xref = img_info[0]
        w, h = img_info[2], img_info[3]
        if w >= MIN_APP_IMG_SIZE and h >= MIN_APP_IMG_SIZE:
            large_images.append((xref, w, h))
    
    if not large_images:
        continue
    
    # Find the nearest product page (before or after) to assign this image
    nearest_codes = set()
    
    # Look forward for product codes
    for look in range(page_num + 1, min(page_num + 5, doc.page_count)):
        if look in page_data and page_data[look]["is_product_page"]:
            nearest_codes.update(page_data[look]["codes"])
            break
    
    # Look backward for product codes
    for look in range(page_num - 1, max(page_num - 5, -1), -1):
        if look in page_data and page_data[look]["is_product_page"]:
            nearest_codes.update(page_data[look]["codes"])
            break
    
    if not nearest_codes:
        continue
    
    for xref, w, h in large_images:
        try:
            base_image = doc.extract_image(xref)
            if not base_image:
                continue
            
            img_bytes = base_image["image"]
            img_ext = base_image["ext"]
            
            img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
            if img_hash in seen_hashes:
                continue
            seen_hashes.add(img_hash)
            
            # Save with "app" prefix
            first_code = sorted(nearest_codes)[0]
            filename = f"{first_code}_app_p{page_num}.{img_ext}"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, "wb") as f:
                f.write(img_bytes)
            
            # Assign to ALL nearby codes (they share the application scene)
            for code in nearest_codes:
                app_image_map[code].append(f"/product-images/{filename}")
            
            app_images_saved += 1
            
        except Exception as e:
            continue

print(f"Application images extracted: {app_images_saved}")
print(f"Products with app images: {len(app_image_map)}")

doc.close()

# ============================================
# STEP 4: Update MongoDB
# ============================================
print("\n--- Step 4: Updating MongoDB ---")

# Get all LV product codes from DB
all_lv = list(db.products.find(
    {"base_code": {"$regex": "^LV", "$options": "i"}},
    {"_id": 1, "base_code": 1, "images": 1, "primary_image": 1, "hero_image": 1, "is_parent": 1}
))

code_to_docs = defaultdict(list)
for doc_item in all_lv:
    code_to_docs[doc_item["base_code"].upper()].append(doc_item)

updated_count = 0
images_added = 0

for code, new_product_imgs in product_image_map.items():
    code_upper = code.upper()
    docs = code_to_docs.get(code_upper, [])
    
    if not docs:
        continue
    
    for doc_item in docs:
        existing_images = doc_item.get("images", [])
        existing_primary = doc_item.get("primary_image")
        
        # Build new images list: product images first, then existing, then app images
        # Filter out the generic placeholder
        cleaned_existing = [
            img for img in existing_images 
            if img and img != "/product-images/LUMIVILLE.jpg" 
            and img not in new_product_imgs
        ]
        
        app_imgs = app_image_map.get(code_upper, [])
        
        # Product cutouts first, then existing specific images, then app scenes
        final_images = list(dict.fromkeys(
            new_product_imgs + cleaned_existing + app_imgs
        ))
        
        # Set primary_image to the first product cutout
        new_primary = new_product_imgs[0] if new_product_imgs else (
            cleaned_existing[0] if cleaned_existing else existing_primary
        )
        
        update = {
            "$set": {
                "images": final_images,
                "primary_image": new_primary,
            }
        }
        
        # If this is a parent and we have a good product image, set hero too
        if doc_item.get("is_parent") and new_product_imgs:
            update["$set"]["hero_image"] = new_product_imgs[0]
        
        db.products.update_one({"_id": doc_item["_id"]}, update)
        updated_count += 1
        images_added += len(final_images) - len(existing_images)

# Also handle products that only got app images (no product cutouts)
for code, app_imgs in app_image_map.items():
    code_upper = code.upper()
    if code_upper in product_image_map:
        continue  # Already handled above
    
    docs = code_to_docs.get(code_upper, [])
    for doc_item in docs:
        existing_images = doc_item.get("images", [])
        cleaned_existing = [
            img for img in existing_images 
            if img and img != "/product-images/LUMIVILLE.jpg"
            and img not in app_imgs
        ]
        
        final_images = list(dict.fromkeys(cleaned_existing + app_imgs))
        
        if final_images != existing_images:
            db.products.update_one(
                {"_id": doc_item["_id"]},
                {"$set": {"images": final_images}}
            )
            updated_count += 1

print(f"Products updated: {updated_count}")
print(f"Net images added: {images_added}")

# ============================================
# STEP 5: Summary
# ============================================
print("\n" + "=" * 70)
print("EXTRACTION SUMMARY")
print("=" * 70)

# Recheck stats
with_placeholder = db.products.count_documents({
    "base_code": {"$regex": "^LV", "$options": "i"},
    "images": "/product-images/LUMIVILLE.jpg"
})
with_specific = db.products.count_documents({
    "base_code": {"$regex": "^LV", "$options": "i"},
    "images": {"$not": {"$in": ["/product-images/LUMIVILLE.jpg"]}, "$ne": []}
})
total_lv = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}})

print(f"Total LV products: {total_lv}")
print(f"With specific images: {with_specific}")
print(f"Still using placeholder: {with_placeholder}")
print(f"Product cutout images saved: {product_images_saved}")
print(f"Application images saved: {app_images_saved}")
print(f"DB records updated: {updated_count}")
print("DONE!")
