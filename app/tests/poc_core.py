"""
POC Core Test Script - Lumibright Website Rebuild
Tests:
1. Web scraping of lumibright.co.uk products (all 12 sub-brands)
2. OpenAI document generation (datasheets, descriptions)
"""
import asyncio
import os
import sys
import json
import re
import hashlib
from pathlib import Path
from datetime import datetime, timezone

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from pymongo import MongoClient
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Load env
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "test_database")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

BASE_URL = "https://lumibright.co.uk"

# MongoDB setup
mongo_client = MongoClient(MONGO_URL)
db = mongo_client[DB_NAME]

# ============================================================
# PART 1: Web Scraping POC
# ============================================================

def get_page(url, retries=3):
    """Fetch a page with retries"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    for i in range(retries):
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code == 200:
                return resp.text
            print(f"  [WARN] Status {resp.status_code} for {url}")
        except Exception as e:
            print(f"  [WARN] Attempt {i+1} failed for {url}: {e}")
    return None


def scrape_categories():
    """Scrape all top-level categories (sub-brands) from lumibright.co.uk navigation"""
    print("\n=== SCRAPING CATEGORIES ===")
    html = get_page(f"{BASE_URL}/category")
    if not html:
        print("[ERROR] Could not fetch categories page")
        return []

    soup = BeautifulSoup(html, "lxml")
    categories = []
    
    # The nav uses full URLs like: https://lumibright.co.uk/lumi-indoor.html
    # The category page body uses relative URLs like /lumiindoor.html
    # We look for both patterns
    brand_pattern = re.compile(r'https://lumibright\.co\.uk/(lumi-\w+|lumi-brick|lumi-solar|accessories|highlight-products|lumibright-pro)\.html')
    
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        
        # Match top-level brand/category pages  
        if brand_pattern.match(href):
            # Only get top-level pages (no subcategory paths)
            path = href.replace(BASE_URL + "/", "").replace(".html", "")
            if "/" in path:
                continue  # This is a subcategory, skip
            
            name = link.get_text(strip=True)
            if not name or len(name) > 100:
                continue
            
            img = link.find("img")
            image_url = img.get("src", "") if img else ""
            
            categories.append({
                "name": name,
                "url": href,
                "slug": path,
                "image_url": image_url,
            })
    
    # Deduplicate
    seen = set()
    unique_cats = []
    for c in categories:
        if c["slug"] not in seen:
            seen.add(c["slug"])
            unique_cats.append(c)
            print(f"  Found brand: {c['name']} -> {c['url']}")
    
    print(f"  Total brands found: {len(unique_cats)}")
    return unique_cats


def scrape_subcategories(category_url, category_name):
    """Scrape subcategories from a brand page"""
    print(f"\n  Scraping subcategories for: {category_name}")
    html = get_page(category_url)
    if not html:
        print(f"  [ERROR] Could not fetch {category_url}")
        return []

    soup = BeautifulSoup(html, "lxml")
    subcategories = []
    
    # Extract brand slug from URL (e.g., lumi-indoor from /lumi-indoor.html)
    brand_slug = category_url.split("/")[-1].replace(".html", "")
    
    # Subcategory URLs follow pattern: /brand-slug/subcategory.html
    subcat_pattern = re.compile(rf'https://lumibright\.co\.uk/{re.escape(brand_slug)}/[\w-]+\.html')
    
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        
        if subcat_pattern.match(href):
            name = link.get_text(strip=True)
            if not name or len(name) > 100:
                continue
            
            # Skip nav/footer links
            if name in ["Home", "CATEGORIES", "Account", "Settings", "LB PRO", "CATALOGUE", "PROJECTS"]:
                continue
            
            img = link.find("img")
            image_url = img.get("src", "") if img else ""
            
            subcategories.append({
                "name": name,
                "url": href,
                "slug": href.split("/")[-1].replace(".html", ""),
                "image_url": image_url,
                "parent_category": category_name,
                "brand_slug": brand_slug,
            })
    
    # Deduplicate
    seen = set()
    unique = []
    for s in subcategories:
        if s["url"] not in seen:
            seen.add(s["url"])
            unique.append(s)
            print(f"    Subcategory: {s['name']}")
    
    print(f"    Total subcategories: {len(unique)}")
    return unique


def scrape_product_listing_via_search(search_term, category_name, subcategory_name="", max_pages=3):
    """Scrape product listings via Magento search API (since products are JS-rendered)"""
    print(f"\n  Searching products for: '{search_term}' (category: {category_name})")
    products = []
    
    for page in range(1, max_pages + 1):
        url = f"{BASE_URL}/catalogsearch/result/index/?q={search_term.replace(' ', '+')}&p={page}"
        html = get_page(url)
        if not html:
            break
        
        soup = BeautifulSoup(html, "lxml")
        items = soup.select(".product-item")
        
        if not items:
            break
        
        for item in items:
            try:
                # Get product link
                link = item.select_one(".product-item-link, .product-item-name a, a.product-item-link")
                if not link:
                    link = item.find("a", href=True)
                if not link:
                    continue
                
                href = link.get("href", "")
                if not href or not href.startswith(BASE_URL):
                    continue
                
                # Get product name
                name_el = item.select_one(".product-item-name")
                name = name_el.get_text(strip=True) if name_el else link.get_text(strip=True)
                
                # Get image
                img = item.select_one(".product-image-photo, img")
                image_url = ""
                if img:
                    image_url = img.get("src", "") or img.get("data-src", "") or img.get("data-original", "")
                
                # Get price
                price = ""
                price_el = item.select_one(".price")
                if price_el:
                    price = price_el.get_text(strip=True)
                
                if name and len(name) < 300:
                    products.append({
                        "name": name[:200],
                        "url": href,
                        "image_url": image_url,
                        "price": price,
                        "category": category_name,
                        "subcategory": subcategory_name,
                        "slug": href.split("/")[-1].replace(".html", ""),
                    })
            except Exception as e:
                continue
        
        print(f"    Page {page}: {len(items)} items")
    
    # Deduplicate by URL
    seen = set()
    unique = []
    for p in products:
        if p["url"] not in seen:
            seen.add(p["url"])
            unique.append(p)
    
    print(f"    Total unique products for '{search_term}': {len(unique)}")
    return unique


def scrape_product_detail(product_url):
    """Scrape detailed product information from a product page"""
    html = get_page(product_url)
    if not html:
        return None

    soup = BeautifulSoup(html, "lxml")
    detail = {}
    
    # Product name
    name_el = soup.select_one("h1.page-title, .product-info-main h1, h1[itemprop='name']")
    if name_el:
        detail["name"] = name_el.get_text(strip=True)
    
    # SKU
    sku_el = soup.select_one("[itemprop='sku'], .product-info-stock-sku .value, .sku .value")
    if sku_el:
        detail["sku"] = sku_el.get_text(strip=True)
    
    # Description
    desc_el = soup.select_one("[itemprop='description'], .product-info-description, .product.attribute.description .value")
    if desc_el:
        detail["description"] = desc_el.get_text(strip=True)[:2000]
    
    # Short description
    short_desc = soup.select_one(".product.attribute.overview .value")
    if short_desc:
        detail["short_description"] = short_desc.get_text(strip=True)[:500]
    
    # Images
    images = []
    for img in soup.select(".gallery-placeholder img, .product.media img, [data-gallery-role='gallery-placeholder'] img"):
        src = img.get("src", "") or img.get("data-src", "")
        if src and "placeholder" not in src.lower():
            images.append(src)
    
    # Also check for data in JSON (Magento often puts gallery data in script tags)
    for script in soup.find_all("script", type="text/x-magento-init"):
        try:
            text = script.string
            if text and "mage/gallery" in text:
                # Try to extract image URLs
                urls = re.findall(r'"full"\s*:\s*"([^"]+)"', text)
                images.extend(urls)
                urls = re.findall(r'"img"\s*:\s*"([^"]+)"', text)
                images.extend(urls)
        except:
            pass
    
    detail["images"] = list(set(images))[:10]
    
    # Specs/Attributes table
    specs = {}
    # Look for specification tables
    for table in soup.select("table.data.table.additional-attributes, #product-attribute-specs-table, .additional-attributes"):
        for row in table.select("tr"):
            label = row.select_one("th, td:first-child")
            value = row.select_one("td:last-child, td:nth-child(2)")
            if label and value:
                specs[label.get_text(strip=True)] = value.get_text(strip=True)
    
    # Also look for product attributes in divs
    for attr_div in soup.select(".product-info-main .product.attribute"):
        label = attr_div.select_one(".type, .label")
        value = attr_div.select_one(".value")
        if label and value:
            specs[label.get_text(strip=True)] = value.get_text(strip=True)
    
    detail["specs"] = specs
    
    # Options/Variants
    options = []
    for opt_group in soup.select(".swatch-attribute, .product-options-wrapper .field"):
        label = opt_group.select_one(".swatch-attribute-label, label")
        if label:
            opt_name = label.get_text(strip=True)
            values = []
            for opt in opt_group.select(".swatch-option, option"):
                val = opt.get("aria-label", "") or opt.get_text(strip=True)
                if val:
                    values.append(val)
            if values:
                options.append({"name": opt_name, "values": values})
    
    detail["options"] = options
    
    # Breadcrumbs
    breadcrumbs = []
    for crumb in soup.select(".breadcrumbs li, .breadcrumbs a"):
        text = crumb.get_text(strip=True)
        if text:
            breadcrumbs.append(text)
    detail["breadcrumbs"] = breadcrumbs
    
    # Price
    price_el = soup.select_one("[data-price-type='finalPrice'] .price, .price-box .price")
    if price_el:
        detail["price"] = price_el.get_text(strip=True)
    
    return detail


def poc_scraping():
    """Run the scraping POC"""
    print("=" * 60)
    print("POC PART 1: Web Scraping lumibright.co.uk")
    print("=" * 60)
    
    # Step 1: Get all categories
    categories = scrape_categories()
    if not categories:
        print("[FAIL] No categories found!")
        return False
    
    # Save categories to MongoDB
    for cat in categories:
        cat["_type"] = "brand"
        cat["scraped_at"] = datetime.now(timezone.utc).isoformat()
        db.brands.update_one(
            {"slug": cat["slug"]},
            {"$set": cat},
            upsert=True
        )
    print(f"\n[OK] Saved {len(categories)} brands to MongoDB")
    
    # Step 2: Scrape subcategories for first 4 brands as POC
    all_subcategories = []
    all_products = []
    
    poc_categories = categories[:4]
    print(f"\n--- Scraping subcategories for {len(poc_categories)} brands (POC subset) ---")
    
    for cat in poc_categories:
        subcats = scrape_subcategories(cat["url"], cat["name"])
        all_subcategories.extend(subcats)
        
        # Save subcategories
        for subcat in subcats:
            subcat["_type"] = "subcategory"
            subcat["scraped_at"] = datetime.now(timezone.utc).isoformat()
            db.categories.update_one(
                {"url": subcat["url"]},
                {"$set": subcat},
                upsert=True
            )
    
    print(f"\n[OK] Found {len(all_subcategories)} subcategories")
    
    # Step 3: Use search to find products (since product listings are JS-rendered)
    # Search using subcategory names for the POC brands
    search_terms = []
    for subcat in all_subcategories[:6]:  # Limit to 6 subcategories for POC speed
        search_terms.append((subcat["name"], subcat.get("parent_category", ""), subcat["name"]))
    
    for term, cat_name, subcat_name in search_terms:
        products = scrape_product_listing_via_search(term, cat_name, subcat_name, max_pages=1)
        all_products.extend(products)
    
    # Save product listings
    for prod in all_products:
        prod["product_id"] = hashlib.md5(prod["url"].encode()).hexdigest()[:16]
        prod["scraped_at"] = datetime.now(timezone.utc).isoformat()
        prod["_type"] = "product_listing"
        db.products.update_one(
            {"product_id": prod["product_id"]},
            {"$set": prod},
            upsert=True
        )
    
    print(f"\n[OK] Saved {len(all_products)} product listings to MongoDB")
    
    # Step 4: Get detailed info for first 5 products
    detailed_products = []
    poc_products = all_products[:5]
    print(f"\n--- Scraping details for {len(poc_products)} products ---")
    
    for prod in poc_products:
        print(f"  Fetching detail: {prod['name'][:60]}...")
        detail = scrape_product_detail(prod["url"])
        if detail:
            # Merge listing + detail data
            full_product = {**prod, **detail}
            full_product["_type"] = "product"
            full_product["has_detail"] = True
            detailed_products.append(full_product)
            
            # Save to MongoDB
            db.products.update_one(
                {"product_id": full_product["product_id"]},
                {"$set": full_product},
                upsert=True
            )
            print(f"    -> Saved: {detail.get('name', 'N/A')}, SKU: {detail.get('sku', 'N/A')}, Images: {len(detail.get('images', []))}, Specs: {len(detail.get('specs', {}))}")
    
    print(f"\n[OK] Scraped and saved {len(detailed_products)} detailed products")
    
    # Verify MongoDB
    brand_count = db.brands.count_documents({})
    cat_count = db.categories.count_documents({})
    prod_count = db.products.count_documents({})
    print(f"\n--- MongoDB Verification ---")
    print(f"  Brands: {brand_count}")
    print(f"  Categories: {cat_count}")
    print(f"  Products: {prod_count}")
    
    if brand_count > 0 and prod_count > 0:
        print("\n[PASS] Scraping POC successful!")
        return True
    else:
        print("\n[FAIL] Scraping POC - insufficient data")
        return False


# ============================================================
# PART 2: OpenAI Document Generation POC
# ============================================================

async def poc_openai_generation():
    """Test OpenAI document generation with product data"""
    print("\n" + "=" * 60)
    print("POC PART 2: OpenAI Document Generation")
    print("=" * 60)
    
    if not OPENAI_API_KEY:
        print("[FAIL] No OpenAI API key found!")
        return False
    
    # Get a product from MongoDB
    product = db.products.find_one({"_type": "product"})
    if not product:
        # Create a sample product for testing
        product = {
            "name": "LED Track Light LB-TL50",
            "category": "LUMIINDOOR",
            "subcategory": "Track Light",
            "description": "High-performance LED track light for commercial and retail applications. Features adjustable beam angle and multiple color temperature options.",
            "specs": {
                "Wattage": "50W",
                "Voltage": "220-240V AC",
                "Color Temperature": "3000K/4000K/5000K",
                "CRI": ">90",
                "Beam Angle": "15°/24°/36°/60°",
                "IP Rating": "IP20",
                "Material": "Die-cast Aluminium",
                "Finish": "Black/White/Silver",
                "Dimmable": "Yes (DALI/0-10V)",
                "Lifetime": "50,000 hours",
                "Lumen Output": "4500lm",
            },
            "sku": "LB-TL50-BK",
        }
        print("  Using sample product data for AI test")
    else:
        print(f"  Using scraped product: {product.get('name', 'N/A')}")
    
    # Prepare product info string
    specs_str = "\n".join([f"- {k}: {v}" for k, v in product.get("specs", {}).items()])
    product_info = f"""
Product Name: {product.get('name', 'Unknown')}
Brand: Lumibright
Category: {product.get('category', 'N/A')}
Sub-category: {product.get('subcategory', 'N/A')}
SKU: {product.get('sku', 'N/A')}
Description: {product.get('description', 'LED lighting product by Lumibright')}
Technical Specifications:
{specs_str if specs_str else 'No specifications available'}
"""
    
    results = {}
    
    # Test 1: Generate product description
    print("\n--- Test 1: Generate Product Description ---")
    try:
        chat = LlmChat(
            api_key=OPENAI_API_KEY,
            session_id=f"poc-desc-{datetime.now().timestamp()}",
            system_message="""You are a professional copywriter for Lumibright, a premium LED lighting manufacturer. 
Write compelling, technical yet accessible product descriptions. 
Always maintain a professional, premium brand tone.
Focus on benefits, applications, and key differentiators."""
        ).with_model("openai", "gpt-4o")
        
        msg = UserMessage(
            text=f"""Generate a professional product description for the following Lumibright product. 
Include:
1. A compelling headline (max 10 words)
2. A short description (2-3 sentences)
3. A detailed description (1 paragraph)
4. Key features as bullet points (5-8 points)
5. Recommended applications (3-5 suggestions)

Product Information:
{product_info}

Format the output as clear sections with headers."""
        )
        
        response = await chat.send_message(msg)
        print(f"  Response length: {len(response)} chars")
        print(f"  Preview: {response[:300]}...")
        results["description"] = response
        print("  [PASS] Description generated!")
    except Exception as e:
        print(f"  [FAIL] Description generation error: {e}")
        results["description"] = None
    
    # Test 2: Generate technical datasheet content
    print("\n--- Test 2: Generate Technical Datasheet ---")
    try:
        chat2 = LlmChat(
            api_key=OPENAI_API_KEY,
            session_id=f"poc-datasheet-{datetime.now().timestamp()}",
            system_message="""You are a technical documentation specialist for Lumibright, a professional LED lighting manufacturer.
Generate precise, industry-standard technical datasheets.
Use proper lighting industry terminology and standards (IEC, EN, ANSI).
Include appropriate warnings and compliance information.
Do NOT hallucinate certifications - only mention standards that are commonly expected for this type of product."""
        ).with_model("openai", "gpt-4o")
        
        msg2 = UserMessage(
            text=f"""Generate a complete technical datasheet in Markdown format for the following product.

The datasheet should include these sections:
1. **Product Overview** - Name, family, brand
2. **Technical Specifications** - Table format with all specs
3. **Electrical Data** - Voltage, wattage, power factor
4. **Photometric Data** - Lumens, CRI, CCT, beam angles
5. **Physical Specifications** - Dimensions, weight, material, IP rating
6. **Installation Notes** - Mounting type, recommended practices
7. **Ordering Information** - SKU format, available configurations
8. **Compliance & Standards** - Expected certifications (note: verify before publishing)
9. **Warranty Information** - Standard warranty terms

Product Information:
{product_info}

Use a clean, professional layout with tables where appropriate.
Mark any assumed/estimated values with [*] to indicate they need verification."""
        )
        
        response2 = await chat2.send_message(msg2)
        print(f"  Response length: {len(response2)} chars")
        print(f"  Preview: {response2[:300]}...")
        results["datasheet"] = response2
        
        # Save datasheet to file
        datasheet_path = Path("/tmp/poc_datasheet.md")
        datasheet_path.write_text(response2)
        print(f"  Datasheet saved to: {datasheet_path}")
        print("  [PASS] Datasheet generated!")
    except Exception as e:
        print(f"  [FAIL] Datasheet generation error: {e}")
        results["datasheet"] = None
    
    # Test 3: Generate spec summary for filtering
    print("\n--- Test 3: Generate Structured Spec Summary ---")
    try:
        chat3 = LlmChat(
            api_key=OPENAI_API_KEY,
            session_id=f"poc-specs-{datetime.now().timestamp()}",
            system_message="""You are a data extraction specialist. Extract and normalize product specifications 
into a structured JSON format suitable for database storage and filtering.
Always output valid JSON only, no other text."""
        ).with_model("openai", "gpt-4o")
        
        msg3 = UserMessage(
            text=f"""Extract and normalize the specifications from this product into a structured JSON object.

The JSON should follow this schema:
{{
  "wattage": number or null,
  "voltage_min": number or null,
  "voltage_max": number or null,
  "cct_options": [list of numbers in Kelvin],
  "cri": number or null,
  "beam_angles": [list of numbers in degrees],
  "ip_rating": string or null,
  "ik_rating": string or null,
  "material": string or null,
  "finish_options": [list of strings],
  "dimmable": boolean,
  "dimming_methods": [list of strings],
  "lifetime_hours": number or null,
  "lumen_output": number or null,
  "efficacy_lm_w": number or null,
  "mounting_type": string or null,
  "location": "indoor" or "outdoor" or "both",
  "weight_kg": number or null
}}

Product Information:
{product_info}

Output ONLY the JSON object, no explanations."""
        )
        
        response3 = await chat3.send_message(msg3)
        print(f"  Response: {response3[:500]}")
        
        # Try to parse JSON
        try:
            # Clean response - remove markdown code blocks if present
            clean = response3.strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1]
                clean = clean.rsplit("```", 1)[0]
            parsed = json.loads(clean)
            print(f"  Parsed specs: {json.dumps(parsed, indent=2)[:400]}")
            results["structured_specs"] = parsed
            print("  [PASS] Structured specs generated!")
        except json.JSONDecodeError as e:
            print(f"  [WARN] Could not parse JSON: {e}")
            results["structured_specs"] = response3
    except Exception as e:
        print(f"  [FAIL] Spec summary error: {e}")
        results["structured_specs"] = None
    
    # Summary
    passed = sum(1 for v in results.values() if v is not None)
    total = len(results)
    print(f"\n--- AI Generation Summary ---")
    print(f"  Tests passed: {passed}/{total}")
    
    if passed >= 2:
        print("\n[PASS] OpenAI generation POC successful!")
        return True
    else:
        print("\n[FAIL] OpenAI generation POC - too many failures")
        return False


# ============================================================
# MAIN
# ============================================================

async def main():
    print("=" * 60)
    print("LUMIBRIGHT WEBSITE REBUILD - POC TESTS")
    print(f"Started: {datetime.now().isoformat()}")
    print("=" * 60)
    
    # Part 1: Scraping
    scraping_ok = poc_scraping()
    
    # Part 2: OpenAI
    ai_ok = await poc_openai_generation()
    
    # Final verdict
    print("\n" + "=" * 60)
    print("POC RESULTS SUMMARY")
    print("=" * 60)
    print(f"  Scraping:        {'PASS' if scraping_ok else 'FAIL'}")
    print(f"  AI Generation:   {'PASS' if ai_ok else 'FAIL'}")
    print(f"  Overall:         {'PASS' if (scraping_ok and ai_ok) else 'NEEDS FIXING'}")
    print("=" * 60)
    
    return scraping_ok and ai_ok


if __name__ == "__main__":
    result = asyncio.run(main())
    sys.exit(0 if result else 1)
