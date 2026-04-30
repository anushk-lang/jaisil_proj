"""
Extract embedded images from all master Excel files, map to product base_codes,
save to /app/frontend/public/product-images/ and update MongoDB.
"""
import asyncio
import os
import openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

MASTERS = [
    ("master_ceiling.xlsx", "Sheet1"),
    ("master_surface.xlsx", "Surface Mounted"),
    ("master_suspended.xlsx", "Sheet1"),
    ("master_panel.xlsx", "Sheet1"),
]

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    total_extracted = 0
    total_updated = 0

    for fname, sheet in MASTERS:
        print(f"\n=== {fname} ({sheet}) ===")
        wb = openpyxl.load_workbook(fname)
        ws = wb[sheet]

        # Build row -> base_code mapping
        row_to_code = {}
        cur_fam = None
        for r in range(2, ws.max_row + 1):
            art = ws.cell(r, 1).value
            if art:
                art = str(art).strip()
                if art.startswith("L"):
                    row_to_code[r] = art

        # Process embedded images
        images = ws._images
        print(f"  Embedded images: {len(images)}, Products: {len(row_to_code)}")

        extracted = 0
        for img in images:
            try:
                anchor = img.anchor
                if not hasattr(anchor, '_from'):
                    continue
                row = anchor._from.row  # 0-indexed in anchor, but maps to Excel row
                # Excel row = anchor row + 1 (anchor is 0-indexed)
                excel_row = row + 1

                # Skip header row images
                if excel_row < 2:
                    continue

                # Find the closest product row (image might span rows)
                base_code = row_to_code.get(excel_row)
                if not base_code:
                    # Try the row above (image anchored slightly off)
                    base_code = row_to_code.get(excel_row - 1)
                if not base_code:
                    base_code = row_to_code.get(excel_row + 1)
                if not base_code:
                    continue

                # Extract image data
                data = img._data()
                if not data or len(data) < 500:
                    continue

                # Convert to JPEG for web
                try:
                    pil_img = Image.open(BytesIO(data))
                    # Skip tiny images (likely icons/logos)
                    if pil_img.width < 50 or pil_img.height < 50:
                        continue

                    out_path = os.path.join(OUTPUT_DIR, f"{base_code}.jpg")

                    # Check if we already have a better image (larger file)
                    if os.path.exists(out_path):
                        existing_size = os.path.getsize(out_path)
                        if existing_size > len(data) * 0.8:
                            continue  # Keep existing if it's comparable or larger

                    # Save as JPEG
                    if pil_img.mode in ('RGBA', 'P', 'LA'):
                        bg = Image.new('RGB', pil_img.size, (255, 255, 255))
                        if pil_img.mode == 'P':
                            pil_img = pil_img.convert('RGBA')
                        bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
                        pil_img = bg
                    elif pil_img.mode != 'RGB':
                        pil_img = pil_img.convert('RGB')

                    pil_img.save(out_path, 'JPEG', quality=85, optimize=True)
                    extracted += 1
                except Exception as e:
                    continue

            except Exception as e:
                continue

        print(f"  Extracted: {extracted} images")
        total_extracted += extracted

    # Now update MongoDB with the correct image paths
    print(f"\n=== Updating MongoDB ===")
    img_files = {f.replace('.jpg', ''): f for f in os.listdir(OUTPUT_DIR) if f.endswith('.jpg') and f.startswith('L')}
    print(f"Total product images on disk: {len(img_files)}")

    for base_code, filename in img_files.items():
        img_path = f"/product-images/{filename}"
        prod = await db.products.find_one({"base_code": base_code}, {"_id": 1, "primary_image": 1, "images": 1})
        if not prod:
            continue

        current_primary = prod.get("primary_image", "")
        current_images = prod.get("images", [])

        # Only update if current image is missing/placeholder
        needs_update = (
            not current_primary or
            "placeholder" in str(current_primary).lower() or
            current_primary == f"/product-images/{base_code}.jpg"  # same path, just ensure it's set
        )

        update = {}
        if img_path not in current_images:
            # Add our extracted image to the front of images list
            new_images = [img_path] + [i for i in current_images if i != img_path]
            update["images"] = new_images
        if needs_update or not current_primary:
            update["primary_image"] = img_path

        if update:
            await db.products.update_one({"_id": prod["_id"]}, {"$set": update})
            total_updated += 1

    print(f"Updated {total_updated} products with image paths")
    print(f"\nTOTAL: {total_extracted} images extracted, {total_updated} DB records updated")

asyncio.run(main())
