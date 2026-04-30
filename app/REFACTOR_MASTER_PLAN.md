# LUMIBRIGHT PLATFORM REFACTOR — MASTER PLAN
## Based on SSOT v2 Workbook + Live Database Audit

---

# 1. GAP ANALYSIS

## 1.1 Quantified Gaps (Live DB vs SSOT Target)

| Gap | Current State | Target State | Records Affected | Severity |
|-----|--------------|-------------|-----------------|----------|
| **No collection_slug** | 21,775 products (1,683 parents) have NULL collection | Every product has one primary collection | 40.6% of all products | **P0 CRITICAL** |
| **No family** | 11,472 products (737 parents) have NULL family | Every public product has a canonical family | 21.4% of all products | **P0 CRITICAL** |
| **Zero SKU count on parents** | All 3,229 parent products have sku_count=0 | Parents must own variant linkage | 100% of parents | **P0 CRITICAL** |
| **Missing component_type** | 3,121 of 3,229 parents (96.7%) have no component_type | Every record has an explicit object class | 96.7% of parents | **P0 CRITICAL** |
| **Missing sub_component_type** | 3,229 of 3,229 parents (100%) have no sub_component_type | Fine-grained sub-typing for system logic | 100% of parents | **P0** |
| **CUS products exposed** | 25 products + 17 SKUs contain CUS in codes | CUS products excluded from public site entirely | 42 records | **P0** |
| **Families spanning multiple collections** | 127 families appear in 2+ collections | One primary collection per family | 127 families | **P1** |
| **Families spanning multiple categories** | 189 families appear in 2+ categories | One primary category per family (others via tags) | 189 families | **P1** |
| **beam_angle_numeric** | 122 products (0.2%) | All luminaires with beam data | 99.8% gap | **P1** |
| **cri_numeric** | 499 products (0.9%) | All luminaires with CRI data | 99.1% gap | **P1** |
| **cct_options populated** | 7,505 products (14.0%) | All luminaires with CCT data | 86% gap | **P1** |
| **Taxonomy drift** | 80+ category values, many duplicates (WALL LIGHT/WALL Lamp, celling-mounted) | Controlled taxonomy dictionaries | System-wide | **P0** |
| **UUID-based public routes** | /:collection/:family/:productId exposes UUIDs | Human-readable family-slug routes | All product pages | **P1** |
| **No PIM/CMS/Search separation** | One server.py handles everything | Split responsibilities per SSOT_TARGET_STACK | Architecture | **P0** |

## 1.2 Object-Class Gap (Category → Object Class Mapping)

| Current Category | Suggested Object Class | Product Count | Parent Count | Action |
|-----------------|----------------------|--------------|-------------|--------|
| SPOT LIGHT | luminaire | 15,584 | 697 | Map directly |
| WALL LIGHT / WALL Lamp / WALL/CEILING LAMPS | luminaire | 5,073 | 442 | Merge categories, map |
| DOWN LIGHT | luminaire | 2,633 | 202 | Map directly |
| GARDEN LIGHT | luminaire | 4,684 | 271 | Map directly |
| BOLLARD LIGHT | luminaire | 2,171 | 190 | Map directly |
| TRACK LIGHT | luminaire | 2,362 | 105 | Map directly |
| MAGNETIC LIGHT | luminaire (system_component) | 1,517 | 212 | System family |
| FLOOD LIGHT | luminaire | 887 | 45 | Map directly |
| PENDANT LIGHT / SUSPENDED LAMP | luminaire | 2,200 | 39 | Merge, map |
| PANEL LIGHT / OFFICE LIGHT | luminaire | 721 | 120 | Map directly |
| LIGHTING ACCESSORIES | accessory | 1,824 | 240 | Type as component/accessory |
| TRACK ACCESSORIES / MAGNETIC TRACK ACCESSORIES | accessory | 255 | 39 | Type as component |
| DIFFUSER | component (diffuser) | 765 | 1 | Component split |
| LED DRIVERS / Magnetic In-Track Drivers | driver | 268 | 0 | Component split |
| TIMERS & CONTROLLERS / CONTROLER | controller | 59 | 0 | Component split |
| ALUMINUM PROFILES / ALUMINUM PROFILE KIT | profile | 36 | 3 | Component split |
| END CAP | component (end_cap) | 25 | 2 | Component split |
| CONNECTORS & FASTENERS | component (connector) | 9 | 0 | Component split |
| NEON FLEX / NEON FLEX ACCESSORIES | light_engine | 801 | 4 | Light engine + components |
| STRIP LIGHT / COB STRIP LIGHT / LED MODULES | light_engine | 694 | 0 | Light engine |
| LINEAR SYSTEM / LINEAR MODULE / LINEAR TRUNKING | system | 292 | 22 | System family |
| SAMPLE BOX | exclude | 5 | 1 | Hide from public |
| SENSORS / PHOTOCELL / SMART WIFI SOCKET | controller | 5 | 0 | Component split |

---

# 2. MIGRATION PLAN

## Phase 0: Lock Taxonomy (Week 1)
**Goal**: Freeze controlled dictionaries before any data moves.

| Step | Action | Input | Output | Acceptance |
|------|--------|-------|--------|------------|
| 0.1 | Create `taxonomy_collections` collection | SSOT_TAXONOMY brands list | 11 active collection slugs + 3 hidden (lb-pro, lumi-retro, lumi-solar) | No uncontrolled collection values |
| 0.2 | Create `taxonomy_categories` collection | Category analysis above | ~35 canonical categories (merged from 80+) | Merge map documented |
| 0.3 | Create `taxonomy_mounting_types` collection | SSOT_TAXONOMY mounting fixes | Fix `celling-mounted→ceiling-mounted`, merge duplicates | No typo slugs |
| 0.4 | Create `taxonomy_applications` collection | SSOT_TAXONOMY app governance | Add `landscape`, `facade`; remove `accessory` from apps | Clean app taxonomy |
| 0.5 | Create `taxonomy_object_classes` collection | SSOT_COMPONENT_SPLIT | 10 object classes with sub-types | Typed dictionary ready |
| 0.6 | Create `family_registry` collection | Empty initially, populated in Phase 1 | Schema: family_slug, family_name, primary_collection, primary_category, aliases, status | Registry ready |

## Phase 1: Data Repair (Weeks 2-3)
**Goal**: Every product has collection, family, object class, and clean parent/variant linkage.

| Step | Action | Records | Method | Acceptance |
|------|--------|---------|--------|------------|
| 1.1 | **CUS exclusion** | 25 products + 17 SKU-level | Flag `is_custom=true`, `public_visible=false` | Zero CUS in public queries |
| 1.2 | **Assign collections** to 21,775 orphans | 21,775 products | Inference from category→collection mapping, brand prefix, family siblings | <500 remain unassigned |
| 1.3 | **Run family recovery ladder** | 11,472 familyless | 6-step inference: base_code match → parent inheritance → title token → cluster → component attach → manual queue | <200 in manual queue |
| 1.4 | **Assign object classes** to all parents | 3,121 untyped parents | Category→object_class mapping table (see 1.2 above) | 100% parents typed |
| 1.5 | **Repair parent/variant linkage** | 3,229 parents with 0 SKU | Match variants to parents via base_code prefix, family | Parents aware of their variants |
| 1.6 | **Normalize categories** | All products | Apply merge map (80→35 canonical) | No duplicate category slugs |
| 1.7 | **Fix mounting type typos** | System-wide | Apply SSOT_TAXONOMY fixes | No `celling-mounted` etc. |
| 1.8 | **Populate family_registry** | ~1,132 families | Auto-generate from distinct families with primary collection/category | Registry populated |

## Phase 2: Normalize Filter Fields (Week 3-4)
**Goal**: Numeric shadow fields and controlled enums ready for search index.

| Step | Action | Method |
|------|--------|--------|
| 2.1 | Create `beam_angle_numeric` | Parse from description/specs text |
| 2.2 | Create `cri_numeric` | Parse from cri field or description |
| 2.3 | Normalize `cct_options` | Parse CCT values from specs into array |
| 2.4 | Create `dimming_protocols` array | Parse from driver_specs/description |
| 2.5 | Normalize `body_finish` | Controlled enum dictionary |
| 2.6 | Create `power_per_meter` for strips | Parse from specs |
| 2.7 | Create `lumens_per_meter` for strips | Parse from specs |

## Phase 3: Search Index + Route Refactor (Week 4-5)
**Goal**: Family-first routes, search-index-powered listings.

## Phase 4: Configurator Hardening (Week 5-6)
**Goal**: Selective configurators only for real systems.

## Phase 5: Admin QA Layer (Week 6-7)
**Goal**: Publish gates, nightly checks, bulk edit tooling.

---

# 3. BACKEND ARCHITECTURE PLAN

## 3.1 Module Split (per SSOT_TARGET_STACK)

```
/app/backend/
├── server.py                    # App bootstrap, CORS, middleware only
├── pim/                         # PIM Layer — Product Information Management
│   ├── __init__.py
│   ├── router.py                # /api/pim/* endpoints
│   ├── models.py                # Product, Family, Variant, Component Pydantic models
│   ├── family_service.py        # Family CRUD, registry, inference
│   ├── product_service.py       # Product CRUD, variant linkage
│   ├── component_service.py     # Component/accessory/driver/controller logic
│   ├── taxonomy_service.py      # Collection/category/mounting/app taxonomy management
│   └── migration/               # One-off migration scripts
│       ├── assign_collections.py
│       ├── recover_families.py
│       ├── type_objects.py
│       ├── link_variants.py
│       ├── normalize_categories.py
│       ├── exclude_cus.py
│       └── normalize_filters.py
├── cms/                         # CMS Layer — Editorial Content
│   ├── __init__.py
│   ├── router.py                # /api/cms/* endpoints
│   └── models.py                # Application pages, project stories, news, collection copy
├── search/                      # Search Index Layer
│   ├── __init__.py
│   ├── router.py                # /api/search/* endpoints
│   ├── index_builder.py         # Denormalized document builder
│   ├── facet_engine.py          # Category-aware facet counts
│   └── models.py                # SearchDocument model
├── configurator/                # Rules Engine Layer
│   ├── __init__.py
│   ├── router.py                # /api/configurator/* endpoints
│   ├── compatibility.py         # Component compatibility rules
│   ├── bom_engine.py            # BOM calculation
│   └── order_code.py            # Order code generation
├── admin/                       # Admin/QA Layer
│   ├── __init__.py
│   ├── router.py                # /api/admin/* endpoints
│   ├── qa_checks.py             # Nightly QA checks
│   ├── publish_gates.py         # Publish gate enforcement
│   └── bulk_operations.py       # Bulk edit operations
├── assets/                      # Asset/Download Manager
│   ├── __init__.py
│   ├── router.py                # /api/assets/* endpoints
│   └── models.py                # Download, Datasheet, File models
└── shared/
    ├── db.py                    # MongoDB connection
    └── utils.py                 # Shared utilities
```

## 3.2 New MongoDB Collections

| Collection | Purpose | Key Fields |
|-----------|---------|------------|
| `family_registry` | Canonical family definitions | `family_slug`, `family_name`, `primary_collection`, `primary_category`, `aliases[]`, `object_class`, `status`, `default_parent_id` |
| `taxonomy_collections` | Controlled collection dictionary | `slug`, `name`, `is_active`, `display_order` |
| `taxonomy_categories` | Controlled category dictionary | `slug`, `canonical_name`, `object_class`, `merge_from[]` |
| `taxonomy_object_classes` | Object class definitions | `class_name`, `sub_types[]`, `emits_light`, `standalone_page`, `visible_in_grid` |
| `taxonomy_mounting_types` | Controlled mounting dictionary | `slug`, `canonical_name`, `merge_from[]` |
| `search_documents` | Denormalized listing docs | `family_slug`, `type`, all normalized filter fields, `facets{}`, `ranking_score` |
| `component_relations` | System compatibility graph | `source_id`, `target_id`, `relation_type`, `cardinality` |
| `qa_audit_log` | QA check results | `check_type`, `timestamp`, `results[]`, `pass_fail` |

## 3.3 Enhanced Product Model (products collection)

New/modified fields to add to every product document:

```python
{
    # EXISTING fields remain
    "product_id": "uuid",
    "base_code": "LB5301",
    "name": "...",
    
    # NEW: Taxonomy (controlled)
    "object_class": "luminaire",          # From taxonomy_object_classes
    "sub_object_class": "spot_light",     # From sub_types
    "primary_collection": "lumi-indoor",  # From family_registry
    "primary_category": "spot-light",     # From taxonomy_categories
    "primary_family_slug": "reflexo",     # From family_registry
    
    # NEW: Visibility/lifecycle
    "is_custom": False,                   # True for CUS products
    "public_visible": True,               # False for CUS, drafts, components-only
    "publish_status": "published",        # draft | tech_review | content_review | published
    
    # NEW: Variant linkage
    "parent_family_id": "...",            # Links variant to parent
    "variant_attributes": {               # What makes this variant unique
        "wattage": "10W",
        "cct": "3000K",
        "beam_angle": "24",
        "finish": "black",
        "ip_rating": "IP44"
    },
    
    # NEW: Normalized filter fields
    "beam_angle_numeric": 24,
    "cri_numeric": 90,
    "power_numeric": 10,
    "lumen_numeric": 825,
    "cct_values": [3000, 4000],
    "dimming_protocols": ["DALI", "0-10V"],
    "body_finish_normalized": "black",
    
    # NEW: Component relations (denormalized for speed)
    "compatible_components": ["uuid1", "uuid2"],
    "required_components": ["uuid3"],
    "belongs_to_system": "magnetic-track-system",
}
```

---

# 4. FAMILY / VARIANT / COMPONENT LOGIC

## 4.1 Family Rules

| Rule | Logic | Example |
|------|-------|---------|
| **One family = one public page** | family_slug is the canonical public URL | `/products/reflexo` |
| **Family owns storytelling** | Hero image, description, downloads, default specs | REFLEXO family page shows all REFLEXO info |
| **Variants live inside family** | Wattage/CCT/beam/finish/CRI/IP differences are variant selectors, NOT separate pages | LB5301.W.830.10W becomes a selector on REFLEXO page |
| **One primary collection** | Each family belongs to one collection | REFLEXO → lumi-indoor |
| **One primary category** | Each family has one primary object category | REFLEXO → spot-light |
| **Family registry governs** | No family page without an approved registry entry | `family_registry.status = "approved"` |

## 4.2 Variant Consolidation Rules

| Group by | Selector attribute (variant) | Split to new family? | Never split by alone |
|----------|------------------------------|---------------------|---------------------|
| Same base code / housing | Wattage | No | - |
| Same optics platform | CRI | No | - |
| Same cutout / mounting | Beam angle | No | - |
| Same mechanical dimensions | IP rating | No | - |
| Same accessory ecosystem | Finish / body colour | No | - |
| Same platform, multiple lengths | Dimension selector | Usually no | CCT alone |
| Different installation system | - | **Yes** | Beam alone |
| Different optical platform | - | **Yes** | Finish alone |
| Different body geometry | - | **Yes** | Voltage alone |

## 4.3 Variant Linkage Algorithm

```
FOR each variant product (is_parent != True):
  1. Extract base_code_prefix = first alphanumeric token before first dot/separator
  2. Find parent WHERE base_code = base_code_prefix AND is_parent = True
  3. IF found: set variant.parent_family_id = parent.product_id
  4. IF not found: find parent in same family WHERE family matches
  5. IF still not found: add to manual review queue
  6. Extract variant_attributes from SKU code suffix
```

## 4.4 Component Classification Decision Tree

```
Q1: Does the item emit light on its own?
  YES → luminaire / light_engine path
  NO  → Q2

Q2: Does it physically house/carry another light source?
  YES → profile / track / housing (object_class = "profile" or "track")
  NO  → Q3

Q3: Does it provide electrical power?
  YES → driver / PSU (object_class = "driver")
  NO  → Q4

Q4: Does it control dimming/RGB/RGBW/tunable?
  YES → controller (object_class = "controller")
  NO  → Q5

Q5: Does it connect, join, cap, mount, or optically modify?
  YES → accessory (sub_types: connector, end_cap, diffuser, mounting_hardware, optic)
  NO  → Manual review
```

## 4.5 Component Page Exposure Rules

| Object Class | Public URL? | In main product grid? | In family/configurator? | Purchasable? |
|-------------|-------------|----------------------|------------------------|-------------|
| Luminaire family | **Yes** | **Yes** | **Yes** | Yes |
| System family | **Yes** | **Yes** | **Yes** | Yes |
| Variant SKU | Rarely | No | **Yes** | Yes |
| Profile / Track | Optional tech page | Usually no | **Yes** | Yes |
| Light engine / Strip | Optional family page | Sometimes | **Yes** | Yes |
| Driver | Optional | No | **Yes** | Yes |
| Controller | Optional | No | **Yes** | Yes |
| Connector / End cap / Diffuser / Hardware | Optional tech URL only | **No** | **Yes** | Yes if sold separately |

---

# 5. CUS EXCLUSION LOGIC

## 5.1 Detection Rules

```python
def is_custom_product(product):
    """Returns True if product is a custom/CUS item that must be excluded from public site."""
    # Rule 1: CUS in base_code
    if product.get("base_code") and "CUS" in product["base_code"].upper():
        return True
    # Rule 2: CUS in name
    if product.get("name") and "CUS" in product["name"].upper():
        return True
    # Rule 3: CUS in any SKU code
    for sku in (product.get("skus") or []):
        if sku.get("sku_code") and "CUS" in sku["sku_code"].upper():
            return True
    return False
```

## 5.2 Exclusion Implementation

| Step | Action | Scope |
|------|--------|-------|
| 1 | Run detection on all 53,679 products | Flag matching records |
| 2 | Set `is_custom = True` and `public_visible = False` | 25 products + 17 with CUS SKUs |
| 3 | Add query filter to ALL public API endpoints | `{"public_visible": {"$ne": False}}` |
| 4 | Remove CUS SKUs from variant selectors | Strip CUS entries from `skus[]` array in public responses |
| 5 | Add CUS detection to future import pipeline | Prevent re-introduction |
| 6 | Admin can view CUS products in admin panel | Filter flag, not hard delete |

## 5.3 Current CUS Products Identified

- 10 products with `CUS_` prefix in base_code (LUMISYS collection)
- 1 product with `TEMP- CUS.` prefix (LUMITRONIX)
- 14 additional with `CUS` elsewhere in base_code
- 17 SKU-level entries with CUS in sku_code

---

# 6. FILTER MAPPING LOGIC

## 6.1 Domain-Specific Filter Contract

### Luminaires (spot, down, wall, track, flood, panel, bollard, etc.)

| Filter Label | Source Field | Data Type | Controlled Values |
|-------------|-------------|-----------|-------------------|
| Collection | `primary_collection` | slug | Taxonomy dictionary |
| Family | `primary_family_slug` | slug | Family registry |
| Category | `primary_category` | slug | Taxonomy dictionary |
| Mounting Type | `mounting_type_slug` | slug | Controlled dictionary |
| Application | `application_slugs[]` | array[slug] | Taxonomy dictionary |
| Wattage | `power_numeric` | numeric range | W |
| Lumens | `lumen_numeric` | numeric range | lm |
| CCT | `cct_values[]` | numeric array | 2700, 3000, 4000, 5000, 6500 |
| CRI | `cri_numeric` | numeric | 80, 90, 95 |
| Beam Angle | `beam_angle_numeric` | numeric | degrees |
| IP Rating | `ip_rating` | enum | IP20, IP44, IP54, IP65, IP67, IP68 |
| Dimming | `dimming_protocols[]` | array | DALI, 0-10V, TRIAC, Casambi, DMX |
| Finish | `body_finish_normalized` | enum | Black, White, Silver, Bronze, Custom |

### Profiles / Tracks

| Filter Label | Source Field | Data Type |
|-------------|-------------|-----------|
| Mounting Type | `mounting_type_slug` | slug |
| Channel Width | `internal_channel_width` | numeric (mm) |
| External Size | `external_width` / `external_height` | numeric (mm) |
| Standard Length | `standard_length` | numeric (mm) |
| Diffuser Type | `compatible_diffusers[]` | enum array |
| Finish | `body_finish_normalized` | enum |
| Compatible Strip Width | `max_supported_strip_width` | numeric (mm) |

### Strips / Neon Flex

| Filter Label | Source Field | Data Type |
|-------------|-------------|-----------|
| Voltage | `input_voltage` | enum (12V, 24V, 48V) |
| W/m | `power_per_meter` | numeric |
| lm/m | `lumens_per_meter` | numeric |
| Color Mode | `color_mode` | enum (static, tunable, RGB, RGBW, pixel) |
| CCT | `cct_values[]` | numeric array |
| IP Rating | `ip_rating` | enum |
| Cut Length | `cut_length` | numeric (mm) |
| Bend Type | `bend_type` | enum (top, side, 3D, rigid) |

### Drivers / Controllers

| Filter Label | Source Field | Data Type |
|-------------|-------------|-----------|
| CV / CC | `driver_type` | enum |
| Output Voltage | `output_voltage` | enum/numeric |
| Wattage Capacity | `wattage_capacity` | numeric |
| Channels | `channels_supported` | numeric |
| Protocols | `dimming_protocols[]` | array |
| IP Rating | `ip_rating` | enum |

## 6.2 Facet Rules

1. Every public facet MUST be backed by a normalized field or numeric shadow field
2. Facet counts come from search index, NOT live MongoDB aggregations
3. Hide facets with <5% coverage until field is stabilized
4. Never expose same concept twice (e.g., `mounting_type_slug` AND free-text `mounting`)
5. Range facets for numeric values; multi-select for text enums
6. Family and collection are discovery facets, not replacements for category/object_class

---

# 7. QA / PUBLISH GATE PLAN

## 7.1 Publish Gates by Object Type

| Object Type | Must Have Before Publish | Status Flow |
|------------|------------------------|-------------|
| **Family page** | canonical slug, collection, family, category, primary image, description, ≥1 variant, downloads region | Draft → Tech Review → Content Review → Publish |
| **Variant SKU** | SKU, family link, orderable attributes, valid technical fields | Draft → Tech Review → Publish |
| **Component** | Object class, sub-type, compatibility targets, core specs | Draft → Tech Review → Publish |
| **Driver/Controller** | Voltage/current type, wattage/channels, protocols, IP, compatible targets | Draft → Tech Review → Publish |
| **Application page** | Slug, narrative, featured families, hero media | Draft → Content Review → Publish |
| **Download asset** | File, title, asset type, linked families, version date | Draft → QA → Publish |

## 7.2 Automated QA Checks (Nightly)

| Check | Query Logic | Severity |
|-------|------------|----------|
| Orphan parents | `is_parent=True AND no linked variants AND publish_status=published` | HIGH |
| Orphan variants | `is_parent!=True AND parent_family_id=null` | HIGH |
| Taxonomy drift | Values not in controlled dictionaries | MEDIUM |
| Broken download links | File existence check on all download URLs | HIGH |
| Empty filter facets | Facets with 0 valid products | MEDIUM |
| Duplicate slugs | `family_slug` or `base_code` duplicates | HIGH |
| Missing images on published families | `publish_status=published AND primary_image=null` | MEDIUM |
| CUS leak check | `public_visible=True AND is_custom=True` | CRITICAL |

## 7.3 Admin Capabilities Required

| Capability | Purpose | Priority |
|-----------|---------|----------|
| Bulk edit by family/range/category | Repair taxonomies at scale | P0 |
| Taxonomy manager UI | Protect controlled dictionaries | P0 |
| Relation editor | Manage compatible_with, requires, powers, controls | P1 |
| Variant table editor | Manage family options without raw JSON | P1 |
| Route preview + canonical URL checker | Prevent broken URLs | P1 |
| Audit dashboard + rollback | Safer launches and troubleshooting | P2 |
| Asset manager with versioning | Datasheet/BIM file management | P2 |

---

# 8. IMPLEMENTATION SEQUENCE

## Phase 0: Taxonomy Lock (3-5 days)
```
0.1  Create taxonomy collections in MongoDB (controlled dictionaries)
0.2  Create family_registry collection with schema
0.3  Build taxonomy validation middleware
0.4  Build category merge map (80 → 35 canonical)
0.5  Build mounting type normalization map
0.6  Build application governance rules
TEST: Verify dictionaries are queryable, no uncontrolled values accepted
```

## Phase 1A: CUS Exclusion + Collection Assignment (3-5 days)
```
1A.1  Run CUS detection, flag 42 records
1A.2  Add public_visible filter to ALL public API endpoints
1A.3  Build collection inference engine (category→collection mapping)
1A.4  Run collection assignment on 21,775 orphans
1A.5  Validate: <500 remain unassigned
TEST: Zero CUS in public API responses; collection coverage >95%
```

## Phase 1B: Family Recovery + Object Typing (5-7 days)
```
1B.1  Build 6-step family inference ladder
1B.2  Run family recovery on 11,472 familyless products
1B.3  Build object-class assignment engine (category→object_class)
1B.4  Run object typing on 3,121 untyped parents
1B.5  Populate family_registry from results
1B.6  Run category normalization (merge map)
1B.7  Fix mounting type typos
TEST: <200 in manual queue; 100% parents typed; registry populated
```

## Phase 1C: Variant Linkage (3-5 days)
```
1C.1  Build variant-to-parent matching algorithm
1C.2  Run linkage across all variants
1C.3  Build parent variant count updater
1C.4  Validate parent/variant relationships
TEST: Parents know their variants; no orphan variants
```

## Phase 2: Filter Normalization + Search Index (5-7 days)
```
2.1  Create numeric shadow fields (beam_angle, CRI, power, lumen)
2.2  Parse and normalize cct_options
2.3  Create search_documents collection
2.4  Build index builder (denormalized docs)
2.5  Build facet engine with domain-specific logic
2.6  Replace live aggregation queries with index queries
TEST: Filters return accurate counts; <200ms response time
```

## Phase 3: Route + Page Refactor (5-7 days)
```
3.1  Implement /products/{family-slug} route
3.2  Build family detail page template
3.3  Implement /systems/{system-slug} route
3.4  Build system detail page template
3.5  Add legacy UUID redirects
3.6  Build range landing pages
3.7  Upgrade application pages
TEST: All routes resolve; no 404s; human-readable URLs
```

## Phase 4: Configurator Hardening (3-5 days)
```
4.1  Restrict configurators to magnetic, profile+strip, flex/neon
4.2  Build component compatibility validation
4.3  Build BOM calculation from typed components
4.4  Order code generation from selected variants
TEST: Invalid combinations rejected; BOM accurate
```

## Phase 5: Admin + QA Layer (5-7 days)
```
5.1  Build publish gate enforcement
5.2  Build nightly QA check runner
5.3  Build taxonomy manager UI
5.4  Build bulk edit operations
5.5  Build audit dashboard
TEST: Draft products not visible; nightly checks catch drift
```

---

## TOTAL ESTIMATED EFFORT: 27-43 days across 5 phases

**Critical path**: Phase 0 → Phase 1A → Phase 1B → Phase 1C → Phase 2 → Phase 3+4+5 (parallel)

**Key risk**: Phase 1B (family recovery) has the highest uncertainty because the inference ladder may not cover all edge cases. Plan for a manual review queue.

---

*Document generated from SSOT v2 workbook analysis + live database audit on March 19, 2026*
