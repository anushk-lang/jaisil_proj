# PHASE 2 MIGRATION — FINAL REPORT
**Executed: March 21, 2026**

---

## BEFORE / AFTER SUMMARY

### Part A: Filter Normalization

| Normalized Field | Before | After | Coverage (of 53,679) |
|-----------------|--------|-------|---------------------|
| `beam_angle_numeric` | 17,091 | **40,373** | **75.2%** |
| `cri_numeric` | 0 | **41,764** | **77.8%** |
| `power_numeric` | 31,039 | **41,624** | **77.6%** |
| `lumen_numeric` | 26,230 | **26,379** | **49.1%** |
| `ip_rating_normalized` | 0 | **43,929** | **81.8%** |
| `cct_values` (array) | 7,505 | **34,068** | **63.5%** |
| `body_finish_normalized` | 0 | **41,416** | **77.2%** |
| `input_voltage_normalized` | 0 | **30,742** | **57.3%** |

### Part B: Search Index

| Metric | Before | After |
|--------|--------|-------|
| `search_documents` collection | 0 | **3,792 parent products indexed** |
| MongoDB indexes created | 0 | **13 indexes** (12 field + 1 text) |
| Parents excluded (CUS/hidden) | — | **1** (public_visible=false parents) |

### Part C: Backend API

| Endpoint | Method | Description | Status |
|----------|--------|-------------|--------|
| `/api/search/products` | GET | Paginated search with 14 filter params + text search | ✅ Working |
| `/api/search/facets` | GET | Facet counts scoped by collection/category/object_class | ✅ Working |
| `/api/search/stats` | GET | Index stats, coverage, edge cases | ✅ Working |

---

## FINAL FILTER SCHEMA

| Filter Label | Backend Field | Type | Index Coverage |
|-------------|--------------|------|---------------|
| Collection | `primary_collection` | slug enum | 3,792 (100%) |
| Category | `primary_category` | slug enum | 3,792 (100%) |
| Object Class | `object_class` | slug enum | 3,792 (100%) |
| Family | `family_slug` | slug | 3,710 (97.8%) |
| Mounting Type | `mounting_type_slug` | slug enum | 3,792 (100%) |
| Application | `application_slugs` | array of slugs | 3,680 (97.0%) |
| Wattage | `power_numeric` + `power_range` | numeric (W) | 2,490 (65.7%) |
| Lumen Output | `lumen_numeric` | numeric (lm) | 1,914 (50.5%) |
| Beam Angle | `beam_angle_numeric` + `beam_angle_range` | numeric (°) | 2,287 (60.3%) |
| CRI | `cri_numeric` + `cri_range` | numeric enum | 2,496 (65.8%) |
| CCT | `cct_values` | numeric array (K) | 2,223 (58.6%) |
| IP Rating | `ip_rating_normalized` + `ip_rating_options` | enum | 2,812 (74.2%) |
| Body Finish | `body_finish_normalized` + `body_finish_options` | enum | 2,554 (67.4%) |
| Input Voltage | `input_voltage_normalized` | enum | 1,617 (42.7%) |

---

## OBJECT-TYPE-SPECIFIC FILTER BEHAVIOR

### LUMINAIRE (3,445 indexed parents — 90.8%)
| Filter | Coverage |
|--------|---------|
| power_numeric | 69% |
| lumen_numeric | 54% |
| beam_angle_numeric | 65% |
| cri_numeric | 71% |
| cct_values | 63% |
| ip_rating_normalized | 80% |
| body_finish_normalized | 73% |
| mounting_type_slug | 100% |

### ACCESSORY (287 indexed parents — 7.6%)
| Filter | Coverage |
|--------|---------|
| body_finish_normalized | 7% |

### SYSTEM (30 indexed parents — 0.8%)
| Filter | Coverage |
|--------|---------|
| mounting_type_slug | 100% |
| body_finish_normalized | 70% |

### LIGHT ENGINE (20 indexed parents — 0.5%)
| Filter | Coverage |
|--------|---------|
| power_numeric | 50% |
| cct_values | 55% |
| ip_rating_normalized | 25% |
| input_voltage_normalized | 50% |

### DRIVER (3 indexed parents — 0.1%)
| Filter | Coverage |
|--------|---------|
| power_numeric | 33% |
| input_voltage_normalized | 67% |

---

## SEARCH INDEX STRUCTURE

Each `search_documents` entry contains:

```json
{
  // Identity
  "product_id": "uuid",
  "base_code": "LB2605",
  "name": "LUMIBRIGHT REFLEXO ...",
  "family": "REFLEXO",
  "family_slug": "reflexo",

  // Taxonomy (all normalized)
  "object_class": "luminaire",
  "sub_object_class": "spot_light",
  "primary_collection": "lumi-outdoor",
  "primary_category": "spot-light",
  "mounting_type_slug": "ceiling-recessed",
  "application_slugs": ["retail", "hospitality"],

  // Numeric filters (parent value + variant range)
  "power_numeric": 12.0,
  "power_range": [7.0, 10.0, 12.0, 15.0],
  "beam_angle_numeric": 24.0,
  "beam_angle_range": [15.0, 24.0, 36.0, 60.0],
  "cri_numeric": 90,
  "cri_range": [80, 90],
  "lumen_numeric": 825,
  "cct_values": [2700, 3000, 4000],
  "ip_rating_normalized": "IP20",
  "ip_rating_options": ["IP20", "IP44"],
  "body_finish_normalized": "black",
  "body_finish_options": ["black", "white", "silver"],
  "input_voltage_normalized": "220-240VAC",

  // Display
  "primary_image": "/product-images/LB2605.JPG",
  "description": "...",
  "variant_count": 64,
  "has_variants": true,

  // Search
  "searchable_text": "lumibright reflexo lb2605 spot light ...",
  "indexed_at": "2026-03-21T..."
}
```

---

## RECORDS EXCLUDED FROM FILTERS/SEARCH

| Exclusion | Count | Reason |
|-----------|-------|--------|
| CUS products | 23 | `is_custom=true, public_visible=false` |
| SAMPLE BOX | 5 | `public_visible=false` |
| Non-parent products | 49,886 | Variants live inside parent pages, not in grid |
| **Total in search index** | **3,792** | Public parent products only |

---

## EDGE CASES STILL PENDING REVIEW

| Edge Case | Count | Tracked In |
|-----------|-------|-----------|
| Parents with 0 sku_count | 10 | `products` where `is_parent=true, sku_count=0` |
| Orphan variants (no parent_id) | 166 | `migration_orphan_variants_phase1c` |
| Familyless products | 707 | `migration_manual_queue_phase1b` |
| Auto-promoted parents | 564 | `products` where `promoted_to_parent=true` |
| Medium-confidence family matches | 116 | `products` where `family_assigned_by` contains `ld_model` or `brand_name` |
| CUS excluded | 23 | `products` where `is_custom=true` |
| public_visible=false total | 28 | `products` where `public_visible=false` |

---

## WHAT'S NEXT

Phase 3: Route + Page Refactor
- Implement `/products/{family-slug}` routes
- Family detail page template
- Legacy UUID redirects
- Application page upgrades
