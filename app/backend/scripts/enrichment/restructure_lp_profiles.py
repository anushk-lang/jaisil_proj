"""
Complete restructure of LUMIPRO profile products.
Based on LUMIPRO QuickBook Vol 5.1 order code logic:
  LP.{DIM}.{TYPE}.{FINISH}.{DIFFUSER}
  FINISH: B=Black, W=White, A=Aluminum
  DIFFUSER: C=Clear, F=Frosted, M=Milky

Profile types become families:
  SP=Surface Pendant, R=Recessed, S=Surface, TUBE=Tube,
  WALL=Wall, J=Corner, STEP=Step, RAIL=Handrail, V=V-Shape,
  S.S=Surface Square, R.S=Recessed Square, DECO=Trimless Bendable

End caps (CAP_LP.xxxx) and clips (MC_LP.xxxx) are accessories
UNDER each profile, not separate products.
"""
import asyncio, re, os, uuid, fitz
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

FINISH_MAP = {"B": "Black", "W": "White", "A": "Aluminum"}
DIFFUSER_MAP = {"C": "Clear", "F": "Frosted", "M": "Milky"}

TYPE_NAMES = {
    "SP": "Surface Pendant Profile",
    "R": "Recessed Profile",
    "S": "Surface Profile",
    "S.S": "Surface Square Profile",
    "R.S": "Recessed Square Profile",
    "TUBE": "Tube Profile",
    "WALL": "Wall Profile",
    "J": "Corner Profile",
    "STEP": "Step Profile",
    "RAIL": "Handrail Profile",
    "V": "V-Shape Profile",
    "DECO": "Trimless Bendable Profile",
    "DECO1": "Trimless Bendable Profile Type 1",
    "DECO2": "Trimless Bendable Profile Type 2",
    "DECO3": "Trimless Bendable Profile Type 3",
}

TYPE_FAMILY = {
    "SP": "SURFACE PENDANT",
    "R": "RECESSED",
    "S": "SURFACE",
    "S.S": "SURFACE",
    "R.S": "RECESSED",
    "TUBE": "TUBE",
    "WALL": "WALL",
    "J": "CORNER",
    "STEP": "STEP",
    "RAIL": "HANDRAIL",
    "V": "V-SHAPE",
    "DECO": "TRIMLESS BENDABLE",
    "DECO1": "TRIMLESS BENDABLE",
    "DECO2": "TRIMLESS BENDABLE",
    "DECO3": "TRIMLESS BENDABLE",
}


def get_dim_display(dim_code):
    """Convert dimension code to readable dimensions"""
    d = str(dim_code)
    if len(d) == 4:
        return f"{d[:2]}x{d[2:]}mm"
    elif len(d) == 5:
        return f"{d[:2]}x{d[2:]}mm" if int(d[:2]) < 100 else f"{d[:3]}x{d[3:]}mm"
    elif len(d) <= 3:
        return f"Ø{d}mm"
    return f"{d}mm"


def extract_image_from_pdf(doc, xref):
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


def save_jpg(pil_img, path, quality=90):
    if pil_img.mode in ('RGBA', 'P', 'LA'):
        bg = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P':
            pil_img = pil_img.convert('RGBA')
        bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
        pil_img = bg
    elif pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')
    pil_img.save(path, 'JPEG', quality=quality, optimize=True)


async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]

    # ============================================================
    # STEP 1: Parse QuickBook PDF for complete profile data
    # ============================================================
    print("=== STEP 1: Parsing QuickBook PDF ===")
    doc = fitz.open("/app/backend/lumipro_quickbook_v5.1.pdf")
    
    profiles = {}  # key=LP.{DIM}.{TYPE} -> profile data
    page_profiles = {}  # page_num -> [profile_keys]

    for page_num in range(len(doc)):
        text = doc[page_num].get_text()
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        # Find all full order codes: LP.{DIM}.{TYPE}.{FINISH}.{DIFFUSER}
        full_codes = re.findall(r'(LP\.(\d{2,5})\.(\w+(?:\.\w+)?)\.([BWAG])\.([CFM]))', text)
        endcaps = re.findall(r'(?:Art\.\s*)(CAP_LP\.[\w.]+)', text)
        clips = re.findall(r'(?:Art\.\s*)(MC_LP\.[\w.]+)', text)
        
        # Extract dimension data
        dims_on_page = set()
        for full, dim, ptype, finish, diffuser in full_codes:
            key = f"LP.{dim}.{ptype}"
            dims_on_page.add(key)
            
            if key not in profiles:
                profiles[key] = {
                    'dimension': dim,
                    'type': ptype,
                    'finishes': set(),
                    'diffusers': set(),
                    'endcap': None,
                    'clip': None,
                    'sku_codes': [],
                    'page': page_num,
                    'dimensions_text': [],
                }
            profiles[key]['finishes'].add(finish)
            profiles[key]['diffusers'].add(diffuser)
            profiles[key]['sku_codes'].append(full)
        
        # Parse dimension values from text
        for key in dims_on_page:
            dim_vals = re.findall(r'(\d+)mm', text)
            profiles[key]['dimensions_text'] = dim_vals[:6]
        
        # Map end caps and clips
        for ec in endcaps:
            m = re.match(r'CAP_LP\.(\d{2,5})\.(\w+(?:\.\w+)?)', ec)
            if m:
                k = f"LP.{m.group(1)}.{m.group(2)}"
                if k in profiles:
                    profiles[k]['endcap'] = ec
        for cl in clips:
            m = re.match(r'MC_LP\.(\d{2,5})\.(\w+(?:\.\w+)?)', cl)
            if m:
                k = f"LP.{m.group(1)}.{m.group(2)}"
                if k in profiles:
                    profiles[k]['clip'] = cl
        
        if dims_on_page:
            page_profiles[page_num] = list(dims_on_page)

    print(f"Parsed {len(profiles)} profile types from QuickBook")

    # ============================================================
    # STEP 2: Extract images from PDF
    # ============================================================
    print("\n=== STEP 2: Extracting images from PDF ===")
    img_count = 0
    for page_num, keys in page_profiles.items():
        page = doc[page_num]
        imgs = page.get_images(full=True)
        # Get largest product image (not logos/icons)
        best = None
        best_area = 0
        for img_info in imgs:
            xref, w, h = img_info[0], img_info[2], img_info[3]
            if w * h > best_area and w * h > 100000:
                pil = extract_image_from_pdf(doc, xref)
                if pil:
                    best = pil
                    best_area = w * h
        
        if best:
            for key in keys:
                safe = key.replace('.', '_')
                out_path = os.path.join(OUTPUT_DIR, f"{safe}.jpg")
                if not os.path.exists(out_path) or os.path.getsize(out_path) < 5000:
                    save_jpg(best, out_path)
                    img_count += 1
    
    # Also extract scene/application images (pages 37-42)
    scene_dir = "/app/frontend/public/images/scenes"
    os.makedirs(scene_dir, exist_ok=True)
    scene_count = 0
    for pn in range(36, min(42, len(doc))):
        page = doc[pn]
        imgs = page.get_images(full=True)
        for img_info in imgs:
            xref, w, h = img_info[0], img_info[2], img_info[3]
            if w * h > 500000:
                pil = extract_image_from_pdf(doc, xref)
                if pil:
                    save_jpg(pil, os.path.join(scene_dir, f"scene-lumipro-{scene_count+1}.jpg"), 85)
                    scene_count += 1
    
    print(f"Extracted {img_count} profile images, {scene_count} scene images")

    # ============================================================
    # STEP 3: Clean up old LP products - delete all, rebuild fresh
    # ============================================================
    print("\n=== STEP 3: Rebuilding LP product structure ===")
    
    # Delete ALL existing LP products (parents and children)
    del_result = await db.products.delete_many({"collection_slug": "lumi-pro", "family": {"$in": [
        "ALUMINUM PROFILES", "ALUMINUM PROFILE KIT", "DIFFUSER",
        "TRIMLESS BENDABLE PROFILE", "TRIMLESS_BENDABLE_PROFILE",
        "SURFACE PROFILE", "RECESSED PROFILE", "TUBE PROFILE",
        "WALL PROFILE", "SURFACE PENDANT PROFILE", "HAND RAIL",
        "HAND_RAIL_PROFILE", "SURFACE_PENDANT_PROFILE",
        "RECESSED_PROFILE", "V-SHAPE_PROFILE", "STEP_PROFILE",
        "CORNER_PROFILE",
    ]}})
    print(f"Deleted {del_result.deleted_count} old LP family products")
    
    # Also delete any products with base_code starting with LP. that aren't office/linear
    del2 = await db.products.delete_many({
        "base_code": {"$regex": r"^LP\.\d"},
        "family": {"$nin": ["OFFICE LIGHT", "LINEAR LIGHT", "LUMIPRO"]}
    })
    print(f"Deleted {del2.deleted_count} additional LP profile products")

    # ============================================================
    # STEP 4: Create new parent products for each profile type
    # ============================================================
    print("\n=== STEP 4: Creating profile products ===")
    created = 0
    
    for key, prof in sorted(profiles.items()):
        dim = prof['dimension']
        ptype = prof['type']
        dim_display = get_dim_display(dim)
        type_name = TYPE_NAMES.get(ptype, f"{ptype} Profile")
        family = TYPE_FAMILY.get(ptype, "PROFILE")
        
        # Build name
        name = f"LP {dim_display} {type_name}"
        
        # Build SKU variants (Finish x Diffuser = up to 9 variants)
        skus = []
        for finish_code in sorted(prof['finishes']):
            for diff_code in sorted(prof['diffusers']):
                sku_code = f"{key}.{finish_code}.{diff_code}"
                finish_name = FINISH_MAP.get(finish_code, finish_code)
                diff_name = DIFFUSER_MAP.get(diff_code, diff_code)
                skus.append({
                    "sku_code": sku_code,
                    "body_finish": finish_name,
                    "diffuser_type": diff_name,
                    "name": f"{key} - {finish_name} / {diff_name} Diffuser",
                })
        
        # Build accessories list (end caps, clips)
        accessories = []
        if prof['endcap']:
            accessories.append({
                "type": "end_cap",
                "article_code": prof['endcap'],
                "name": f"End Cap for {key}",
                "material": "Aluminum",
            })
        if prof['clip']:
            accessories.append({
                "type": "mounting_clip",
                "article_code": prof['clip'],
                "name": f"Mounting Clip for {key}",
                "material": "Aluminum",
            })
        
        # Image paths
        safe = key.replace('.', '_')
        img_path = f"/product-images/{safe}.jpg"
        if not os.path.exists(os.path.join(OUTPUT_DIR, f"{safe}.jpg")):
            # Try DECO image naming
            deco_safe = key.replace('.', '_') + "_A_1M"
            if os.path.exists(os.path.join(OUTPUT_DIR, f"{deco_safe}.jpg")):
                img_path = f"/product-images/{deco_safe}.jpg"
        
        # Configurator options
        config = {
            "options": {
                "body_finish": ["Black", "White", "Aluminum"],
                "diffuser_type": ["Clear", "Frosted", "Milky"],
            },
            "order_code_format": f"{key}.{{finish}}.{{diffuser}}",
            "order_code_map": {
                "finish": {"Black": "B", "White": "W", "Aluminum": "A"},
                "diffuser": {"Clear": "C", "Frosted": "F", "Milky": "M"},
            }
        }
        
        # Structured specs
        mounting = "recessed" if ptype in ("R", "R.S") else "surface" if ptype in ("S", "S.S", "SP") else "wall" if ptype == "WALL" else "step" if ptype == "STEP" else "tube" if ptype == "TUBE" else "trimless" if "DECO" in ptype else "surface"
        
        new_product = {
            "product_id": str(uuid.uuid4()),
            "base_code": key,
            "name": name,
            "family": family,
            "category": type_name.upper(),
            "category_slug": type_name.lower().replace(' ', '-'),
            "collection_slug": "lumi-pro",
            "primary_image": img_path,
            "images": [img_path],
            "description": f"LUMIPRO {dim_display} {type_name}. Professional aluminum LED profile with {len(skus)} finish/diffuser combinations. Order code: {key}.{{Finish}}.{{Diffuser}}",
            "skus": skus,
            "sku_count": len(skus),
            "configurator": config,
            "structured_specs": {
                "Physical": {
                    "Material": "Aluminum" if "DECO" not in ptype else "Aluminum + Silicone",
                    "Dimensions": dim_display,
                    "Profile Type": type_name,
                    "Available Finishes": "Black, White, Aluminum",
                    "Diffuser Options": "Clear, Frosted, Milky",
                },
            },
            "accessories": accessories,
            "mounting_types": [mounting],
            "is_parent": True,
            "public_visible": True,
            "is_accessory": False,
            "status": "published",
            "application_slugs": ["retail-commercial", "hotel-hospitality", "residential", "office"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "lumipro_quickbook_v5.1",
        }
        
        await db.products.insert_one(new_product)
        created += 1
    
    print(f"Created {created} profile products")

    # ============================================================
    # STEP 5: Keep existing office/linear products untouched
    # ============================================================
    office = await db.products.count_documents({"collection_slug": "lumi-pro", "family": "OFFICE LIGHT", "is_parent": True})
    linear = await db.products.count_documents({"collection_slug": "lumi-pro", "family": "LINEAR LIGHT", "is_parent": True})
    print(f"\nKept existing: OFFICE LIGHT ({office}), LINEAR LIGHT ({linear})")
    
    total = await db.products.count_documents({"collection_slug": "lumi-pro", "is_parent": True})
    print(f"Total LUMI PRO products: {total}")

    # Summary
    print(f"\n=== SUMMARY ===")
    print(f"Profile types created: {created}")
    print(f"Profile images: {img_count}")
    print(f"Scene images: {scene_count}")
    
    # Show family breakdown
    pipeline = [
        {"$match": {"collection_slug": "lumi-pro", "is_parent": True}},
        {"$group": {"_id": "$family", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    print("\nFamily breakdown:")
    async for d in db.products.aggregate(pipeline):
        print(f"  {d['_id']}: {d['count']}")

asyncio.run(main())
