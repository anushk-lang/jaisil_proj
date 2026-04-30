import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    master_families = [
        "Aiken","Alyssa","Arcos","Artita-RD","Artita-SQ","Atrani","Beynac","Brasov",
        "Callejon","Edmond","Essen","Filone","Garnet","Hames","Hassa","IRIS","LAZIO",
        "Lucca","Miseno","Naples","Palermo","Regolare","Rustavi-AD","Rustavi-ADT","Rustavi-FXT",
        "STELLO","Sentido","Siena","Soria","Spiga","TIEF","TURIN","Toledo","Verona",
        "Volsci","WERDER","Ziri"
    ]

    # Deduplicate case-insensitively
    seen = {}
    for f in master_families:
        key = f.upper()
        if key not in seen:
            seen[key] = f

    print("=== Database Match Report ===")
    found_total = 0
    missing_families = []
    found_families = {}
    for key in sorted(seen.keys()):
        fam = seen[key]
        regex = {"$regex": f"^{fam}$", "$options": "i"}
        count = await db.products.count_documents({"family": regex})
        if count > 0:
            found_total += count
            found_families[fam] = count
            print(f"  FOUND: {fam} = {count} products")
        else:
            # Also try name contains
            name_count = await db.products.count_documents({"name": {"$regex": fam, "$options": "i"}})
            if name_count > 0:
                found_total += name_count
                found_families[fam] = name_count
                print(f"  FOUND (by name): {fam} = {name_count} products")
            else:
                missing_families.append(fam)
                print(f"  MISSING: {fam} = 0 products")

    print(f"\nTotal products matched in DB: {found_total}")
    print(f"Missing families ({len(missing_families)}): {missing_families}")

    # Check by SKU prefix L01
    l01_count = await db.products.count_documents({"sku": {"$regex": "^L01"}})
    print(f"\nTotal L01* (ceiling recessed) SKUs in DB: {l01_count}")

    # Sample existing product to see data structure
    sample = await db.products.find_one(
        {"sku": {"$regex": "^L01"}},
        {"_id": 0, "name": 1, "sku": 1, "family": 1, "category": 1, "subcategory": 1}
    )
    if sample:
        print(f"\nSample L01 product: {sample}")
    
    # Check total products in DB
    total = await db.products.count_documents({})
    print(f"\nTotal products in entire DB: {total}")

    # Check all categories
    cats = await db.products.distinct("category")
    print(f"\nAll categories: {cats}")

    # Check ceiling-related
    ceiling = await db.products.count_documents({"category": {"$regex": "ceiling|recessed|downlight", "$options": "i"}})
    print(f"Ceiling/recessed/downlight products: {ceiling}")

asyncio.run(check())
