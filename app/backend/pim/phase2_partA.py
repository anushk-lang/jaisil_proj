"""
Phase 2: Filter Normalization + Search Index
Part A: Normalize filter fields (text → numeric/enum shadow fields)
Part B: Build search_documents collection (denormalized, facet-ready)
Part C: Backend facet engine preparation

Uses ONLY structured data — no description parsing, no frontend inference.
"""
import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient
from collections import Counter, defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

# ============================================
# BEFORE COUNTS
# ============================================
print("=" * 70)
print("BEFORE COUNTS")
print("=" * 70)

total = db.products.count_documents({})
before = {
    "total": total,
    "beam_angle_numeric": db.products.count_documents({"beam_angle_numeric": {"$exists": True, "$type": "number"}}),
    "cri_numeric": db.products.count_documents({"cri_numeric": {"$exists": True, "$type": "number"}}),
    "power_numeric": db.products.count_documents({"power_numeric": {"$exists": True, "$type": "number"}}),
    "lumen_numeric": db.products.count_documents({"lumen_numeric": {"$exists": True, "$type": "number"}}),
    "ip_normalized": db.products.count_documents({"ip_rating_normalized": {"$exists": True}}),
    "cct_values": db.products.count_documents({"cct_values": {"$exists": True, "$ne": []}}),
    "body_finish_normalized": db.products.count_documents({"body_finish_normalized": {"$exists": True}}),
    "input_voltage_normalized": db.products.count_documents({"input_voltage_normalized": {"$exists": True}}),
    "search_documents": db.search_documents.count_documents({}) if "search_documents" in db.list_collection_names() else 0,
}
for k, v in before.items():
    print(f"  {k}: {v}")


# ============================================
# PART A: NORMALIZE FILTER FIELDS
# ============================================
print("\n" + "=" * 70)
print("PART A: NORMALIZE FILTER FIELDS")
print("=" * 70)

# --- Parsers ---

def parse_beam_angle(val):
    """Parse beam angle text to numeric + type."""
    if not val or val == "None":
        return None, None
    val_upper = str(val).strip().upper()
    if val_upper in ("DIFFUSED", "DIFFUSE"):
        return None, "diffused"
    if val_upper in ("RADIAL",):
        return None, "radial"
    if val_upper in ("ASYMMETRIC", "ASYM"):
        return None, "asymmetric"
    m = re.search(r'(\d+(?:\.\d+)?)', str(val))
    if m:
        return float(m.group(1)), "spot"
    return None, None

def parse_cri(val):
    """Parse CRI text to numeric."""
    if not val or val == "None" or "No CRI" in str(val):
        return None
    m = re.search(r'(\d+)', str(val))
    if m:
        return int(m.group(1))
    return None

def parse_power(val):
    """Parse power/wattage text to numeric."""
    if not val or val == "None":
        return None
    m = re.search(r'([\d.]+)\s*[Ww]', str(val))
    if m:
        return float(m.group(1))
    m = re.search(r'([\d.]+)', str(val))
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            pass
    return None

def parse_ip(val):
    """Normalize IP rating to canonical form."""
    if not val or val == "None":
        return None
    m = re.match(r'(IP\d{2})', str(val).strip().upper())
    if m:
        return m.group(1)
    return None

def parse_lumen(val):
    """Parse lumen output to numeric. Ignore efficacy (lm/W)."""
    if not val or val == "None":
        return None
    s = str(val).strip()
    if "lm/W" in s or "lm/w" in s:
        return None  # This is efficacy, not absolute lumen
    m = re.search(r'([\d,]+(?:\.\d+)?)\s*(?:lm|LM)', s)
    if m:
        return int(float(m.group(1).replace(",", "")))
    m = re.search(r'([\d,]+(?:\.\d+)?)', s)
    if m and ("lm" in s.lower() or s.endswith(m.group(1))):
        try:
            return int(float(m.group(1).replace(",", "")))
        except ValueError:
            pass
    return None

def parse_cct_options(cct_list):
    """Parse CCT options array to numeric values."""
    if not cct_list:
        return []
    values = []
    for item in cct_list:
        m = re.search(r'(\d{4,5})', str(item))
        if m:
            val = int(m.group(1))
            if 1800 <= val <= 10000:
                values.append(val)
    return sorted(set(values))

def extract_cct_from_name(name):
    """Extract CCT values from product name when cct_options is empty."""
    if not name:
        return []
    values = []
    for m in re.finditer(r'(\d{4,5})\s*K\b', name, re.IGNORECASE):
        val = int(m.group(1))
        if 1800 <= val <= 10000:
            values.append(val)
    return sorted(set(values))

def parse_body_finish(val):
    """Normalize body finish to lowercase canonical."""
    if not val or val == "None":
        return None
    s = str(val).strip()
    if not s:
        return None
    # Normalize common patterns
    s_lower = s.lower()
    canonical = {
        "black": "black", "white": "white", "silver": "silver",
        "grey": "grey", "gray": "grey", "graphite": "graphite",
        "black with sand": "black-sand", "white with sand": "white-sand",
        "grey with sand": "grey-sand", "stainless steel": "stainless-steel",
        "matte dark grey": "dark-grey", "milky": "milky",
        "frosted": "frosted", "matt white": "white", "matt black": "black",
        "anodized in grey sand": "grey-sand", "painted in black": "black",
        "painted in golden": "gold", "golden": "gold", "bronze": "bronze",
        "chrome": "chrome", "nickel": "nickel", "brass": "brass",
        "rose golden": "rose-gold", "brushed black": "black",
    }
    return canonical.get(s_lower, s_lower.replace(" ", "-"))

def parse_voltage(val):
    """Normalize input voltage to canonical type."""
    if not val or val == "None":
        return None
    s = str(val).strip().upper()
    if "VAC" in s or "AC" in s:
        if "220-240" in s or "230" in s:
            return "220-240VAC"
        if "100-240" in s or "110-240" in s or "85-265" in s or "90-260" in s or "200-240" in s:
            return "100-240VAC"
        return "AC"
    if "VDC" in s or "DC" in s:
        m = re.search(r'(\d+)\s*V', s)
        if m:
            return f"{m.group(1)}VDC"
        return "DC"
    if "MA" in s:
        return "constant-current"
    return None


# --- Apply normalization in bulk per field ---

# Process in batches for memory efficiency
BATCH_SIZE = 5000
stats = Counter()

print("  Processing beam_angle...")
for doc in db.products.find(
    {"beam_angle": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "beam_angle": 1}
):
    numeric, btype = parse_beam_angle(doc["beam_angle"])
    update = {}
    if numeric is not None:
        update["beam_angle_numeric"] = numeric
        stats["beam_angle_numeric"] += 1
    if btype:
        update["beam_angle_type"] = btype
    if update:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": update})

print(f"    beam_angle_numeric set: {stats['beam_angle_numeric']}")

print("  Processing cri...")
for doc in db.products.find(
    {"cri": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "cri": 1}
):
    numeric = parse_cri(doc["cri"])
    if numeric is not None:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"cri_numeric": numeric}})
        stats["cri_numeric"] += 1

print(f"    cri_numeric set: {stats['cri_numeric']}")

print("  Processing power...")
for doc in db.products.find(
    {"power": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "power": 1}
):
    numeric = parse_power(doc["power"])
    if numeric is not None:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"power_numeric": numeric}})
        stats["power_numeric"] += 1

print(f"    power_numeric set: {stats['power_numeric']}")

print("  Processing ip_rating...")
for doc in db.products.find(
    {"ip_rating": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "ip_rating": 1}
):
    normalized = parse_ip(doc["ip_rating"])
    if normalized:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"ip_rating_normalized": normalized}})
        stats["ip_normalized"] += 1

print(f"    ip_rating_normalized set: {stats['ip_normalized']}")

print("  Processing lumen_output...")
for doc in db.products.find(
    {"lumen_output": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "lumen_output": 1}
):
    numeric = parse_lumen(doc["lumen_output"])
    if numeric is not None:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"lumen_numeric": numeric}})
        stats["lumen_numeric"] += 1

print(f"    lumen_numeric set: {stats['lumen_numeric']}")

print("  Processing cct_options + name extraction...")
for doc in db.products.find(
    {},
    {"_id": 0, "product_id": 1, "cct_options": 1, "name": 1}
):
    cct_list = doc.get("cct_options") or []
    values = parse_cct_options(cct_list)
    
    # If no cct_options, try extracting from name
    if not values:
        values = extract_cct_from_name(doc.get("name"))
    
    if values:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"cct_values": values}})
        stats["cct_values"] += 1

print(f"    cct_values set: {stats['cct_values']}")

print("  Processing body_finish...")
for doc in db.products.find(
    {"body_finish": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "body_finish": 1}
):
    normalized = parse_body_finish(doc["body_finish"])
    if normalized:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"body_finish_normalized": normalized}})
        stats["body_finish_normalized"] += 1

print(f"    body_finish_normalized set: {stats['body_finish_normalized']}")

print("  Processing input_voltage...")
for doc in db.products.find(
    {"input_voltage": {"$exists": True, "$ne": None}},
    {"_id": 0, "product_id": 1, "input_voltage": 1}
):
    normalized = parse_voltage(doc["input_voltage"])
    if normalized:
        db.products.update_one({"product_id": doc["product_id"]}, {"$set": {"input_voltage_normalized": normalized}})
        stats["input_voltage_normalized"] += 1

print(f"    input_voltage_normalized set: {stats['input_voltage_normalized']}")

print(f"\n  Part A complete. Total field normalizations: {sum(stats.values())}")
