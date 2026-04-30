import requests
import re
import hashlib
import logging
from bs4 import BeautifulSoup
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

BASE_URL = "https://lumibright.co.uk"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def get_page(url, retries=3):
    for i in range(retries):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            if resp.status_code == 200:
                return resp.text
            logger.warning(f"Status {resp.status_code} for {url}")
        except Exception as e:
            logger.warning(f"Attempt {i+1} failed for {url}: {e}")
    return None


def scrape_brands():
    """Scrape all brands/sub-brands from lumibright.co.uk"""
    html = get_page(f"{BASE_URL}/category")
    if not html:
        return []
    
    soup = BeautifulSoup(html, "lxml")
    categories = []
    brand_pattern = re.compile(r'https://lumibright\.co\.uk/(lumi-\w+|lumi-brick|lumi-solar|accessories|highlight-products|lumibright-pro)\.html')
    
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        if brand_pattern.match(href):
            path = href.replace(BASE_URL + "/", "").replace(".html", "")
            if "/" in path:
                continue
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
    
    seen = set()
    unique = []
    for c in categories:
        if c["slug"] not in seen:
            seen.add(c["slug"])
            unique.append(c)
    return unique


def scrape_subcategories(brand_url, brand_name):
    """Scrape subcategories for a brand"""
    html = get_page(brand_url)
    if not html:
        return []
    
    soup = BeautifulSoup(html, "lxml")
    subcats = []
    brand_slug = brand_url.split("/")[-1].replace(".html", "")
    subcat_pattern = re.compile(rf'https://lumibright\.co\.uk/{re.escape(brand_slug)}/[\w-]+\.html')
    
    for link in soup.find_all("a", href=True):
        href = link.get("href", "")
        if subcat_pattern.match(href):
            name = link.get_text(strip=True)
            if not name or len(name) > 100:
                continue
            if name in ["Home", "CATEGORIES", "Account", "Settings", "LB PRO", "CATALOGUE", "PROJECTS"]:
                continue
            img = link.find("img")
            image_url = img.get("src", "") if img else ""
            subcats.append({
                "name": name,
                "url": href,
                "slug": href.split("/")[-1].replace(".html", ""),
                "image_url": image_url,
                "parent_category": brand_name,
                "brand_slug": brand_slug,
            })
    
    seen = set()
    unique = []
    for s in subcats:
        if s["url"] not in seen:
            seen.add(s["url"])
            unique.append(s)
    return unique


def scrape_products_via_search(search_term, category_name, subcategory_name="", max_pages=1):
    """Scrape products using Magento search"""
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
                link = item.select_one(".product-item-link, .product-item-name a, a.product-item-link")
                if not link:
                    link = item.find("a", href=True)
                if not link:
                    continue
                href = link.get("href", "")
                if not href or not href.startswith(BASE_URL):
                    continue
                name_el = item.select_one(".product-item-name")
                name = name_el.get_text(strip=True) if name_el else link.get_text(strip=True)
                img = item.select_one(".product-image-photo, img")
                image_url = ""
                if img:
                    image_url = img.get("src", "") or img.get("data-src", "") or img.get("data-original", "")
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
                        "product_id": hashlib.md5(href.encode()).hexdigest()[:16],
                    })
            except Exception:
                continue
    seen = set()
    unique = []
    for p in products:
        if p["url"] not in seen:
            seen.add(p["url"])
            unique.append(p)
    return unique


def scrape_product_detail(product_url):
    """Scrape detailed product info"""
    html = get_page(product_url)
    if not html:
        return None
    soup = BeautifulSoup(html, "lxml")
    detail = {}
    
    name_el = soup.select_one("h1.page-title, .product-info-main h1, h1[itemprop='name']")
    if name_el:
        detail["name"] = name_el.get_text(strip=True)
    
    sku_el = soup.select_one("[itemprop='sku'], .product-info-stock-sku .value, .sku .value")
    if sku_el:
        detail["sku"] = sku_el.get_text(strip=True)
    
    desc_el = soup.select_one("[itemprop='description'], .product-info-description, .product.attribute.description .value")
    if desc_el:
        detail["description"] = desc_el.get_text(strip=True)[:2000]
    
    short_desc = soup.select_one(".product.attribute.overview .value")
    if short_desc:
        detail["short_description"] = short_desc.get_text(strip=True)[:500]
    
    images = []
    for img in soup.select(".gallery-placeholder img, .product.media img"):
        src = img.get("src", "") or img.get("data-src", "")
        if src and "placeholder" not in src.lower():
            images.append(src)
    for script in soup.find_all("script", type="text/x-magento-init"):
        try:
            text = script.string
            if text and "mage/gallery" in text:
                urls = re.findall(r'"full"\s*:\s*"([^"]+)"', text)
                images.extend(urls)
                urls = re.findall(r'"img"\s*:\s*"([^"]+)"', text)
                images.extend(urls)
        except:
            pass
    detail["images"] = list(set(images))[:10]
    
    specs = {}
    for table in soup.select("table.data.table.additional-attributes, #product-attribute-specs-table, .additional-attributes"):
        for row in table.select("tr"):
            label = row.select_one("th, td:first-child")
            value = row.select_one("td:last-child, td:nth-child(2)")
            if label and value:
                specs[label.get_text(strip=True)] = value.get_text(strip=True)
    for attr_div in soup.select(".product-info-main .product.attribute"):
        label = attr_div.select_one(".type, .label")
        value = attr_div.select_one(".value")
        if label and value:
            specs[label.get_text(strip=True)] = value.get_text(strip=True)
    detail["specs"] = specs
    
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
    
    breadcrumbs = []
    for crumb in soup.select(".breadcrumbs li, .breadcrumbs a"):
        text = crumb.get_text(strip=True)
        if text:
            breadcrumbs.append(text)
    detail["breadcrumbs"] = breadcrumbs
    
    price_el = soup.select_one("[data-price-type='finalPrice'] .price, .price-box .price")
    if price_el:
        detail["price"] = price_el.get_text(strip=True)
    
    return detail
