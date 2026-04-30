import asyncio, json
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    parent = await db.products.find_one({"family": "STUART", "is_parent": True}, {"_id": 0, "product_id": 1, "base_code": 1})
    print(f"Parent: {parent}")

    children = await db.products.count_documents({"family": "STUART", "parent_id": {"$exists": True}})
    print(f"Child variants in products: {children}")

    child = await db.products.find_one(
        {"family": "STUART", "parent_id": {"$exists": True}},
        {"_id": 0, "base_code": 1, "skus": {"$slice": 1}, "cct_values": 1}
    )
    if child:
        print(f"Sample child: {json.dumps(child, default=str)[:500]}")

    # Check search_documents
    sd_total = await db.search_documents.count_documents({"family": "STUART"})
    sd_variants = await db.search_documents.count_documents({"family": "STUART", "doc_type": "variant"})
    print(f"\nSearch docs total: {sd_total}, variants: {sd_variants}")

    # Check how variant table gets CCT - look at the API response
    cursor = db.search_documents.find({"family": "STUART"}, {"_id": 0}).limit(2)
    async for sv in cursor:
        print(f"\nSearch doc: doc_type={sv.get('doc_type')}")
        print(f"  cct_values={sv.get('cct_values')}")
        print(f"  variants sample: {json.dumps(sv.get('variants', [])[:1], default=str)[:300]}")

asyncio.run(check())
