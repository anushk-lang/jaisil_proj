"""
Split LP children into proper parent products by profile type.
Each distinct profile model (LP.1313.DECO, LP.2013.DECO1, etc.) becomes its own parent.
"""
import asyncio, re, os, uuid
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]

    # Get all LP children
    children = await db.products.find(
        {"base_code": "LP", "parent_id": {"$exists": True}},
        {"_id": 1, "sku": 1, "name": 1, "category": 1, "family": 1,
         "primary_image": 1, "images": 1, "structured_specs": 1,
         "collection_slug": 1, "application_slugs": 1}
    ).to_list(2000)
    print(f"Total LP children: {len(children)}")

    # Group by profile model base
    groups = {}
    for child in children:
        sku = child.get("sku", "")
        # Extract base model: LP.1313.DECO, LP.1707.S, LP.5035.R, etc.
        m = re.match(r'(LP\.\d{3,5}\.\w+?)(?:\d)?(?:\.[ABWX]|$)', sku)
        if not m:
            m = re.match(r'(LP\.\d{3,5}\.\w+)', sku)
        if m:
            base = m.group(1)
            # Further clean: LP.1313.DECO1 vs LP.1313.DECO
            m2 = re.match(r'(LP\.\d{3,5}\.\w+?)(\d)(?:\.|$)', base)
            if m2:
                base = m2.group(1) + m2.group(2)
            groups.setdefault(base, []).append(child)
        else:
            groups.setdefault("OTHER", []).append(child)

    print(f"Profile groups: {len(groups)}")

    # Classify profile types
    def classify(base_model):
        if 'DECO' in base_model: return 'TRIMLESS BENDABLE PROFILE'
        if 'WALL' in base_model: return 'WALL PROFILE'
        if 'TUBE' in base_model: return 'TUBE PROFILE'
        if '.SP' in base_model: return 'SURFACE PENDANT PROFILE'
        if '.R' in base_model: return 'RECESSED PROFILE'
        if '.S' in base_model: return 'SURFACE PROFILE'
        return 'ALUMINUM PROFILE'

    def get_dimension_from_code(base_model):
        m = re.search(r'LP\.(\d{2,5})\.', base_model)
        if m:
            dim = m.group(1)
            if len(dim) == 4:
                return f"{dim[:2]}x{dim[2:]}mm"
            elif len(dim) == 5:
                return f"{dim[:3]}x{dim[3:]}mm" if int(dim[:3]) < 200 else f"{dim[:2]}x{dim[2:]}mm"
        return None

    # Find the best image for each group
    def best_image(children_list, base_model):
        safe = base_model.replace('.', '_')
        catalog_img = f"/product-images/{safe}_A_1M.jpg"
        if os.path.exists(f"/app/frontend/public{catalog_img}"):
            return catalog_img
        # Check children for images
        for c in children_list:
            img = c.get("primary_image", "")
            if img and not img.endswith("placeholder") and "erp.ihgind" not in img:
                return img
        # Check child image_url from variants
        for c in children_list:
            for img_path in (c.get("images") or []):
                if img_path and not img_path.endswith("placeholder"):
                    return img_path
        return f"/product-images/{safe}.jpg"

    # Create new parent products
    created = 0
    child_reassigned = 0

    for base_model, group_children in sorted(groups.items()):
        if base_model == "OTHER" or len(base_model) < 5:
            continue

        cat = classify(base_model)
        dim = get_dimension_from_code(base_model)
        img = best_image(group_children, base_model)

        # Build name
        dim_str = f" {dim}" if dim else ""
        name = f"LUMIPRO{dim_str} {cat} {base_model}"

        # Build SKUs list
        skus = []
        for c in group_children:
            sku_entry = {
                "sku_code": c.get("sku", ""),
                "name": c.get("name", ""),
            }
            skus.append(sku_entry)

        new_parent = {
            "product_id": str(uuid.uuid4()),
            "base_code": base_model,
            "name": name,
            "family": cat.replace(" ", "_").upper() if 'DECO' in base_model else (group_children[0].get("family") or "ALUMINUM PROFILES"),
            "category": cat,
            "category_slug": cat.lower().replace(" ", "-"),
            "collection_slug": "lumi-pro",
            "primary_image": img,
            "images": [img],
            "description": f"LUMIPRO {base_model}{dim_str} - {cat.title()}. Professional aluminum profile for LED strip lighting.",
            "skus": skus,
            "sku_count": len(skus),
            "structured_specs": {
                "Physical": {
                    "Material": "Aluminum + Silicone" if "DECO" in base_model else "Aluminum",
                    "Dimensions": dim or "",
                    "Diffuser": "Soft Silicon" if "DECO" in base_model else "PC",
                }
            },
            "is_parent": True,
            "public_visible": True,
            "status": "published",
            "mounting_types": ["trimless"] if "DECO" in base_model else ["surface"] if "SP" in base_model or ".S" in base_model else ["recessed"],
            "application_slugs": group_children[0].get("application_slugs", []),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "lp_profile_split",
        }

        # Insert parent
        result = await db.products.insert_one(new_parent)
        new_parent_id = str(result.inserted_id)
        created += 1

        # Reassign children to new parent
        child_ids = [c["_id"] for c in group_children]
        await db.products.update_many(
            {"_id": {"$in": child_ids}},
            {"$set": {
                "parent_id": new_parent_id,
                "base_code": base_model,
                "family": new_parent["family"],
                "category": cat,
                "category_slug": new_parent["category_slug"],
                "collection_slug": "lumi-pro",
            }}
        )
        child_reassigned += len(child_ids)

    print(f"\nCreated {created} new parent products")
    print(f"Reassigned {child_reassigned} children")

    # Remove the old monolithic LP parent (it's now empty)
    old_lp = await db.products.find_one({"base_code": "LP", "is_parent": True})
    if old_lp:
        remaining = await db.products.count_documents({"parent_id": str(old_lp["_id"])})
        if remaining == 0:
            await db.products.delete_one({"_id": old_lp["_id"]})
            print("Deleted old monolithic LP parent (no children remaining)")
        else:
            print(f"Old LP parent still has {remaining} children - keeping it")

asyncio.run(main())
