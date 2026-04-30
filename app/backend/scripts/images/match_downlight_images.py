"""
Match downlight images from RAR to products in DB.
- Image filenames: LB3276.jpg, LBE3000.jpg, LBP3001.jpg etc.
- DB products may use base_code or sku fields with these codes.
"""
import asyncio, os, shutil, json
from motor.motor_asyncio import AsyncIOMotorClient

IMG_DIR = "/tmp/downlight_imgs"
OUT_DIR = "/app/frontend/public/product-images"

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    files = sorted([f for f in os.listdir(IMG_DIR) if f.endswith('.jpg')])
    print(f"Total images in RAR: {len(files)}")

    matched = []
    not_found = []

    for fname in files:
        code = fname.replace('.jpg', '')

        # Try matching by base_code directly
        prod = await db.products.find_one({"base_code": code}, {"_id": 1, "base_code": 1, "name": 1, "family": 1})

        # Try by sku field
        if not prod:
            prod = await db.products.find_one({"sku": code}, {"_id": 1, "base_code": 1, "name": 1, "family": 1})

        # Try by SKU code inside skus array
        if not prod:
            prod = await db.products.find_one({"skus.sku_code": {"$regex": f"^{code}", "$options": "i"}}, {"_id": 1, "base_code": 1, "name": 1, "family": 1})

        # Try matching by order_code
        if not prod:
            prod = await db.products.find_one({"order_code": code}, {"_id": 1, "base_code": 1, "name": 1, "family": 1})

        # Try matching name contains
        if not prod:
            prod = await db.products.find_one({"name": {"$regex": code, "$options": "i"}}, {"_id": 1, "base_code": 1, "name": 1, "family": 1})

        if prod:
            matched.append({"file": fname, "code": code, "base_code": prod.get("base_code"), "name": prod.get("name"), "family": prod.get("family"), "_id": prod["_id"]})
        else:
            not_found.append(code)

    print(f"\nMATCHED: {len(matched)} products")
    print(f"NOT FOUND: {len(not_found)} images have no product in DB")

    if not_found:
        print(f"\n=== Images with NO matching product ({len(not_found)}) ===")
        for code in not_found:
            print(f"  {code}")

    # Copy matched images and update DB
    updated = 0
    for m in matched:
        src = os.path.join(IMG_DIR, m["file"])
        # Save using base_code as filename for consistency
        base = m["base_code"] or m["code"]
        dst = os.path.join(OUT_DIR, f"{base}.jpg")
        shutil.copy2(src, dst)

        img_path = f"/product-images/{base}.jpg"
        prod = await db.products.find_one({"_id": m["_id"]}, {"images": 1, "primary_image": 1})
        current_images = prod.get("images", [])
        new_images = [img_path] + [i for i in current_images if i != img_path]

        await db.products.update_one(
            {"_id": m["_id"]},
            {"$set": {"primary_image": img_path, "images": new_images}}
        )
        updated += 1

    print(f"\nUpdated {updated} products with new images")

asyncio.run(main())
