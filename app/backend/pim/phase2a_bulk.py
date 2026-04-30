"""
Phase 2A: Filter Normalization — BULK optimized version
Uses pymongo bulk_write for 100x speedup.
"""
import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient, UpdateOne
from collections import Counter

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

def parse_beam_angle(val):
    if not val or val == "None": return None, None
    v = str(val).strip().upper()
    if v in ("DIFFUSED", "DIFFUSE"): return None, "diffused"
    if v == "RADIAL": return None, "radial"
    if v in ("ASYMMETRIC", "ASYM"): return None, "asymmetric"
    m = re.search(r'(\d+(?:\.\d+)?)', str(val))
    return (float(m.group(1)), "spot") if m else (None, None)

def parse_cri(val):
    if not val or val == "None" or "No CRI" in str(val): return None
    m = re.search(r'(\d+)', str(val))
    return int(m.group(1)) if m else None

def parse_power(val):
    if not val or val == "None": return None
    m = re.search(r'([\d.]+)\s*[Ww]', str(val))
    if m: return float(m.group(1))
    m = re.search(r'([\d.]+)', str(val))
    if m:
        try: return float(m.group(1))
        except: pass
    return None

def parse_ip(val):
    if not val or val == "None": return None
    m = re.match(r'(IP\d{2})', str(val).strip().upper())
    return m.group(1) if m else None

def parse_lumen(val):
    if not val or val == "None": return None
    s = str(val).strip()
    if "lm/W" in s or "lm/w" in s: return None
    m = re.search(r'([\d,]+(?:\.\d+)?)\s*(?:lm|LM)', s)
    if m: return int(float(m.group(1).replace(",", "")))
    return None

def parse_cct_options(cct_list):
    if not cct_list: return []
    values = set()
    for item in cct_list:
        m = re.search(r'(\d{4,5})', str(item))
        if m:
            val = int(m.group(1))
            if 1800 <= val <= 10000: values.add(val)
    return sorted(values)

def extract_cct_from_name(name):
    if not name: return []
    values = set()
    for m in re.finditer(r'(\d{4,5})\s*K\b', name, re.IGNORECASE):
        val = int(m.group(1))
        if 1800 <= val <= 10000: values.add(val)
    return sorted(values)

def parse_body_finish(val):
    if not val or val == "None": return None
    s = str(val).strip()
    if not s: return None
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
    if not val or val == "None": return None
    s = str(val).strip().upper()
    if "VAC" in s or "AC" in s:
        if "220-240" in s or "230" in s: return "220-240VAC"
        if any(x in s for x in ["100-240", "110-240", "85-265", "90-260", "200-240"]): return "100-240VAC"
        return "AC"
    if "VDC" in s or "DC" in s:
        m = re.search(r'(\d+)\s*V', s)
        return f"{m.group(1)}VDC" if m else "DC"
    if "MA" in s: return "constant-current"
    return None

# ============================================
# BULK PROCESS ALL PRODUCTS
# ============================================
print("=" * 70)
print("PHASE 2A: BULK FILTER NORMALIZATION")
print("=" * 70)

BATCH = 2000
stats = Counter()
ops = []
processed = 0

cursor = db.products.find(
    {},
    {"_id": 0, "product_id": 1, "beam_angle": 1, "cri": 1, "power": 1,
     "ip_rating": 1, "lumen_output": 1, "cct_options": 1, "name": 1,
     "body_finish": 1, "input_voltage": 1}
)

for doc in cursor:
    pid = doc["product_id"]
    update = {}

    # Beam angle
    ba = doc.get("beam_angle")
    if ba:
        numeric, btype = parse_beam_angle(ba)
        if numeric is not None:
            update["beam_angle_numeric"] = numeric
            stats["beam_angle_numeric"] += 1
        if btype:
            update["beam_angle_type"] = btype

    # CRI
    cri = doc.get("cri")
    if cri:
        numeric = parse_cri(cri)
        if numeric is not None:
            update["cri_numeric"] = numeric
            stats["cri_numeric"] += 1

    # Power
    power = doc.get("power")
    if power:
        numeric = parse_power(power)
        if numeric is not None:
            update["power_numeric"] = numeric
            stats["power_numeric"] += 1

    # IP
    ip = doc.get("ip_rating")
    if ip:
        normalized = parse_ip(ip)
        if normalized:
            update["ip_rating_normalized"] = normalized
            stats["ip_normalized"] += 1

    # Lumen
    lumen = doc.get("lumen_output")
    if lumen:
        numeric = parse_lumen(lumen)
        if numeric is not None:
            update["lumen_numeric"] = numeric
            stats["lumen_numeric"] += 1

    # CCT
    cct_list = doc.get("cct_options") or []
    values = parse_cct_options(cct_list)
    if not values:
        values = extract_cct_from_name(doc.get("name"))
    if values:
        update["cct_values"] = values
        stats["cct_values"] += 1

    # Body finish
    bf = doc.get("body_finish")
    if bf:
        normalized = parse_body_finish(bf)
        if normalized:
            update["body_finish_normalized"] = normalized
            stats["body_finish_normalized"] += 1

    # Voltage
    volt = doc.get("input_voltage")
    if volt:
        normalized = parse_voltage(volt)
        if normalized:
            update["input_voltage_normalized"] = normalized
            stats["input_voltage_normalized"] += 1

    if update:
        ops.append(UpdateOne({"product_id": pid}, {"$set": update}))

    if len(ops) >= BATCH:
        db.products.bulk_write(ops, ordered=False)
        processed += len(ops)
        ops = []
        print(f"  Processed {processed}...")

# Flush remaining
if ops:
    db.products.bulk_write(ops, ordered=False)
    processed += len(ops)

print(f"\n  Total processed: {processed}")
print(f"\n  Normalization stats:")
for k, v in stats.most_common():
    pct = v / 53679 * 100
    print(f"    {k}: {v} ({pct:.1f}%)")

# ============================================
# AFTER COUNTS
# ============================================
print("\n" + "=" * 70)
print("AFTER COUNTS")
print("=" * 70)

after = {
    "beam_angle_numeric": db.products.count_documents({"beam_angle_numeric": {"$exists": True, "$type": "number"}}),
    "cri_numeric": db.products.count_documents({"cri_numeric": {"$exists": True, "$type": "number"}}),
    "power_numeric": db.products.count_documents({"power_numeric": {"$exists": True, "$type": "number"}}),
    "lumen_numeric": db.products.count_documents({"lumen_numeric": {"$exists": True, "$type": "number"}}),
    "ip_normalized": db.products.count_documents({"ip_rating_normalized": {"$exists": True}}),
    "cct_values": db.products.count_documents({"cct_values": {"$exists": True, "$ne": []}}),
    "body_finish_normalized": db.products.count_documents({"body_finish_normalized": {"$exists": True}}),
    "input_voltage_normalized": db.products.count_documents({"input_voltage_normalized": {"$exists": True}}),
}
for k, v in after.items():
    pct = v / 53679 * 100
    print(f"  {k}: {v} ({pct:.1f}%)")

print("\n  Part A complete.")
