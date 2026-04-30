import asyncio, json
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    
    sd = await db.search_documents.find_one({"family": "EDMOND"}, {"_id": 0})
    if sd:
        print(f"Search doc: base_code={sd.get('base_code')}, variant_count={sd.get('variant_count')}")
        print(f"power_range: {sd.get('power_range')}")
        print(f"power_numeric: {sd.get('power_numeric')}")
        print(f"beam_angle_range: {sd.get('beam_angle_range')}")
        print(f"cri_range: {sd.get('cri_range')}")
        print(f"body_finish_options: {sd.get('body_finish_options')}")
        print(f"cct_values: {sd.get('cct_values')}")
        print(f"ip_rating_options: {sd.get('ip_rating_options')}")
    else:
        print("No EDMOND in search_documents")

    # Now check the family API response
    # Also check how FamilyListingPage fetches data
    # It uses /api/search/family/{slug}
    import httpx
    async with httpx.AsyncClient() as client2:
        r = await client2.get("http://localhost:8001/api/search/family/edmond")
        data = r.json()
        print(f"\n=== /api/search/family/edmond ===")
        print(f"family: {data.get('family')}")
        print(f"variant_count: {data.get('variant_count')}")
        variants = data.get("variants", [])
        print(f"variants returned: {len(variants)}")
        if variants:
            print(f"First variant: {json.dumps(variants[0], indent=2)[:500]}")

asyncio.run(check())
