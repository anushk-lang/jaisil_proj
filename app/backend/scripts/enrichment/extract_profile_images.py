"""
Extract unique profile cross-section images from QuickBook PDF.
Each product gets its OWN cross-section diagram - no duplicates.
The ~189x161 square/landscape images on each page are the profile drawings.
They appear in the same order as products listed on that page.
"""
import fitz, re, os
from PIL import Image
from io import BytesIO
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

OUTPUT = "/app/frontend/public/product-images"

def save_jpg(pil_img, path, quality=95):
    # Upscale small images to look better on web
    if pil_img.width < 400:
        scale = 3
        pil_img = pil_img.resize((pil_img.width * scale, pil_img.height * scale), Image.LANCZOS)
    if pil_img.mode in ('RGBA', 'P', 'LA'):
        bg = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P': pil_img = pil_img.convert('RGBA')
        bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
        pil_img = bg
    elif pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')
    pil_img.save(path, 'JPEG', quality=quality, optimize=True)


async def main():
    client = AsyncIOMotorClient(os.environ.get('MONGO_URL', 'mongodb://localhost:27017'))
    db = client[os.environ.get('DB_NAME', 'lumibright_cms')]
    doc = fitz.open('/app/backend/lumipro_quickbook_v5.1.pdf')

    assigned = {}  # base_code -> image_path (track to avoid duplicates)
    
    for pn in range(2, 37):
        page = doc[pn]
        text = page.get_text()
        
        # Find profile codes on this page
        codes = re.findall(r'(LP\.(\d{2,5})\.(\w+(?:\.\w+)?))\.[BWAG]\.[CFM]', text)
        unique_bases = list(dict.fromkeys([c[0] for c in codes]))
        if not unique_bases:
            continue
        
        # Extract cross-section images (square/landscape, 100-300px, NOT wide panoramic shots)
        imgs = page.get_images(full=True)
        cross_sections = []
        
        for img_info in imgs:
            xref, w, h = img_info[0], img_info[2], img_info[3]
            area = w * h
            aspect = w / h if h > 0 else 0
            
            # Cross-section profiles are ~150-200px square/landscape images
            # Skip tiny icons (<80px), skip wide panoramic shots (aspect > 2.5)
            # Skip very large scene images (>500px wide)
            if w < 100 or h < 40:
                continue
            if w > 500 and aspect > 1.8:  # Wide panoramic shot
                continue
            if area < 8000:
                continue
            
            try:
                base = doc.extract_image(xref)
                if not base or len(base["image"]) < 800:
                    continue
                pil = Image.open(BytesIO(base["image"]))
                if pil.width < 100 or pil.height < 40:
                    continue
                cross_sections.append((pil, pil.width * pil.height, xref))
            except:
                continue
        
        # Sort by area descending (biggest cross-section first)
        cross_sections.sort(key=lambda x: x[1], reverse=True)
        
        # Assign one unique cross-section to each product
        for i, base_code in enumerate(unique_bases):
            if base_code in assigned:
                continue  # Already has an image
            
            if i < len(cross_sections):
                pil = cross_sections[i][0]
                safe = base_code.replace('.', '_')
                out_path = os.path.join(OUTPUT, f"{safe}.jpg")
                save_jpg(pil, out_path)
                img_path = f"/product-images/{safe}.jpg"
                assigned[base_code] = img_path
                
                # Update DB
                await db.products.update_one(
                    {"base_code": base_code, "is_parent": True},
                    {"$set": {"primary_image": img_path, "images": [img_path]}}
                )
    
    # Also handle Trimless Bendable profiles from separate PDF
    doc2 = fitz.open('/app/backend/lumipro_trimless_quickbook.pdf')
    for pn in range(len(doc2)):
        page = doc2[pn]
        text = page.get_text()
        codes = re.findall(r'(LP\.\d{4}\.DECO\d*)', text)
        unique = list(dict.fromkeys(codes))
        
        if not unique:
            continue
        
        imgs = page.get_images(full=True)
        product_imgs = []
        for img_info in imgs:
            xref, w, h = img_info[0], img_info[2], img_info[3]
            if w < 100 or h < 100 or w * h < 15000:
                continue
            if w > 600 and w / h > 2:
                continue
            try:
                base = doc2.extract_image(xref)
                if base and len(base["image"]) > 1000:
                    pil = Image.open(BytesIO(base["image"]))
                    if pil.width >= 100 and pil.height >= 100:
                        product_imgs.append((pil, pil.width * pil.height))
            except:
                continue
        
        product_imgs.sort(key=lambda x: x[1], reverse=True)
        
        for i, base_code in enumerate(unique):
            if base_code in assigned:
                continue
            # Strip .A.1M suffix to get base
            base_clean = re.match(r'(LP\.\d{4}\.DECO\d*)', base_code)
            if not base_clean:
                continue
            bc = base_clean.group(1)
            if bc in assigned:
                continue
            
            if i < len(product_imgs):
                pil = product_imgs[i][0]
                safe = bc.replace('.', '_')
                out_path = os.path.join(OUTPUT, f"{safe}.jpg")
                save_jpg(pil, out_path)
                img_path = f"/product-images/{safe}.jpg"
                assigned[bc] = img_path
                
                await db.products.update_one(
                    {"base_code": bc, "is_parent": True},
                    {"$set": {"primary_image": img_path, "images": [img_path]}}
                )
    
    # Report
    print(f"Assigned {len(assigned)} unique profile images")
    
    # Check for any products still without proper image
    cursor = db.products.find(
        {"collection_slug": "lumi-pro", "is_parent": True,
         "family": {"$nin": ["OFFICE LIGHT"]},
         "public_visible": True},
        {"_id": 0, "base_code": 1, "primary_image": 1, "family": 1}
    )
    missing = []
    async for d in cursor:
        bc = d['base_code']
        if bc not in assigned:
            missing.append(f"{bc} ({d['family']})")
    
    if missing:
        print(f"\nProducts without unique image ({len(missing)}):")
        for m in missing:
            print(f"  {m}")
    else:
        print("All profile products have unique images!")

asyncio.run(main())
