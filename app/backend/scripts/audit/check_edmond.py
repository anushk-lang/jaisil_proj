import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

async def check():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    
    regex = {"$regex": "^EDMOND$", "$options": "i"}
    
    total = await db.products.count_documents({"family": regex})
    print(f"Total EDMOND products in DB: {total}")
    
    parents = await db.products.count_documents({"family": regex, "is_parent": True})
    with_pid = await db.products.count_documents({"family": regex, "parent_id": {"$exists": True}})
    no_flag = await db.products.count_documents({"family": regex, "is_parent": {"$exists": False}})
    
    print(f"Parents (is_parent=True): {parents}")
    print(f"With parent_id: {with_pid}")
    print(f"No is_parent flag: {no_flag}")
    
    cursor = db.products.find(
        {"family": regex},
        {"_id": 0, "base_code": 1, "name": 1, "is_parent": 1, "parent_id": 1, "sku_count": 1}
    ).limit(10)
    async for doc in cursor:
        print(f"  {doc.get('base_code')}: parent={doc.get('is_parent')}, parent_id={doc.get('parent_id','none')}, sku_count={doc.get('sku_count',0)}")
    
    sd_count = await db.search_documents.count_documents({"family": {"$regex": "EDMOND", "$options": "i"}})
    print(f"\nEdmond in search_documents: {sd_count}")
    
    # Check the parent's sku_count and skus
    parent = await db.products.find_one(
        {"family": regex, "is_parent": True},
        {"_id": 0, "base_code": 1, "sku_count": 1, "skus": 1, "configurator": 1}
    )
    if parent:
        print(f"\nParent {parent['base_code']}: sku_count={parent.get('sku_count')}, actual skus={len(parent.get('skus', []))}")
        if parent.get("configurator"):
            print(f"  Configurator options: {json.dumps(parent['configurator'], indent=2)[:500]}")

asyncio.run(check())
