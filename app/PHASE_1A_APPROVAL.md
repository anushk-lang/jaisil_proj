# PHASE 0 + 1A: APPROVAL DOCUMENT
**Generated: March 21, 2026**

---

## PHASE 0 STATUS: COMPLETE (Safe, additive only)

Created 6 taxonomy dictionary collections in MongoDB:

| Collection | Entries | Purpose |
|-----------|---------|---------|
| `taxonomy_collections` | 14 | Controlled collection/brand registry (11 active + 3 hidden) |
| `taxonomy_object_classes` | 11 | Object class definitions with sub-types |
| `taxonomy_applications` | 11 | Application categories (added landscape, facade) |
| `taxonomy_mounting_types` | 15 | Mounting types with typo merge rules (celling→ceiling) |
| `taxonomy_category_merge_map` | 80 | Category normalization map (80 → 55 canonical) |
| `family_registry` | 0 | Empty schema, awaiting Phase 1B |

**No product data was modified.**

---

## ITEM 1: CUS EXCLUSION LIST (23 records)

### Detection Rule (refined)
```
CUS is flagged when:
  ✅ base_code starts with "CUS_" or "CUS-" or "CUS " (prefix pattern)
  ✅ base_code contains "TEMP- CUS." pattern
  ❌ NOT: word "CUS" embedded in another word (ARCUS, FOCUS, etc.)
```

### Records to Flag (`is_custom=true`, `public_visible=false`)

| # | Base Code | Name (truncated) | Family | Collection | Rule |
|---|-----------|-------------------|--------|------------|------|
| 1 | TEMP- CUS. LTM0000RGBGN.XX | LUMITRONIX LED COMPONENT | LUMITRONIX | lumi-tronix | CUS in base_code |
| 2 | CUS_2459133.0404050 | LUMISYS ALUMINUM PROFILES | LUMISYS | lumi-sys | CUS prefix |
| 3 | CUS_2460572.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 4 | CUS_2460531.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 5 | CUS_2460539.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 6 | CUS_2460521.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 7 | CUS_2460524.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 8 | CUS_2459132.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 9 | CUS_2460515.0404050 | LUMISYS TRACK ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 10 | CUS_2460557.0404050 | LUMISYS TRACK ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 11 | CUS_2459131.0404050 | LUMISYS LIGHTING ACCESSORIES | LUMISYS | lumi-sys | CUS prefix |
| 12 | CUS_LBE2012 | RAYOS 2X12W SPOTLIGHT (parent) | RAYOS | (none) | CUS prefix |
| 13 | CUS_LBE2017 | RAYOS 9W SWITCHING CCT SPOT (parent) | RAYOS | (none) | CUS prefix |
| 14 | CUS_LB2100 | GRAIN 10W SPOT LIGHT IP65 (parent) | GRAIN | (none) | CUS prefix |
| 15 | CUS-LB3283 | KEMANG SERIES CEILING RECESSED (parent) | KEMANG | lumi-indoor | CUS prefix |
| 16 | CUS_LBMF008 | MODULAR SPOT LIGHT FIXTURE (parent) | (none) | (none) | CUS prefix |
| 17 | CUS_LC1027 | CUSLC1027.E14.WBK (parent) | (none) | lumi-ville | CUS prefix |
| 18 | CUS_LBE2012 | RAYOS 2X12W SPOTLIGHT (variant) | RAYOS | (none) | CUS prefix |
| 19 | CUS_LBE2017 | RAYOS SWITCHING CCT SPOT (variant) | RAYOS | (none) | CUS prefix |
| 20 | CUS_LB2100 | GRAIN SPOT LIGHT IP65 (variant) | GRAIN | (none) | CUS prefix |
| 21 | CUS-LB3283 | KEMANG SERIES CEILING RECESSED (variant) | KEMANG | lumi-indoor | CUS prefix |
| 22 | CUS_LBMF008 | MODULAR SPOT LIGHT FIXTURE (variant) | (none) | (none) | CUS prefix |
| 23 | CUS_LC1027 | CUSLC1027.E14.WBK (variant) | (none) | lumi-ville | CUS prefix |

**Excluded from CUS (false positives fixed):**
- ❌ LBS1155 "ARCUS" — word "ARCUS" contains "CUS" but is NOT a custom product

**Additional exclusions (non-CUS but non-public):**
- 5 SAMPLE BOX demo products → also set `public_visible=false` (not custom, just demo items)

---

## ITEM 2: CATEGORY → COLLECTION INFERENCE MAP

### Family-Level Rules (HIGH Confidence — 2,736 products)
These families have siblings already assigned to a collection. 100% safe.

| Family | Target Collection | Products |
|--------|------------------|----------|
| RAYOS | lumi-indoor | 633 |
| OMNIA | lumi-sys | 402 |
| GRIND | lumi-indoor | 335 |
| FILLY | lumi-indoor | 234 |
| SLIMPSY | lumi-indoor | 231 |
| STURZ | lumi-indoor | 148 |
| ILUME-DIM | lumi-sys | 133 |
| TAZYIN | lumi-sys | 119 |
| JULES | lumi-outdoor | 58 |
| POPPY | lumi-outdoor | 58 |
| BAZINO S | lumi-outdoor | 52 |
| MIC | lumi-outdoor | 52 |
| WIPPER | lumi-indoor | 51 |
| Others (10 families) | various | ~189 |

### Category-Level Rules (MEDIUM Confidence — 19,034 products)
Based on where the MAJORITY of existing products in each category live.

| Category | → Collection | Products | Rationale |
|----------|-------------|----------|-----------|
| SPOT LIGHT | lumi-indoor | 10,603 | 15,584 existing spots: 66% in lumi-indoor |
| WALL LIGHT | lumi-indoor | 3,270 | 5,061 existing: majority indoor |
| TRACK LIGHT | lumi-indoor | 2,034 | 2,362 existing: all indoor or sys |
| MODULAR | lumi-indoor | 509 | 604 existing: mostly indoor |
| MAGNETIC LIGHT | lumi-sys | 463 | System products by nature |
| COMBO LIGHT | lumi-indoor | 417 | 465 existing: all indoor or sys |
| TASK LIGHT | lumi-indoor | 390 | 507 existing: all indoor |
| PANEL LIGHT | lumi-indoor | 347 | 588 existing: mostly indoor |
| UNDERWATER LIGHT | lumi-outdoor | 322 | Outdoor by nature |
| STREET LIGHT | lumi-outdoor | 239 | Outdoor by nature |
| INDUSTRIAL LIGHT | lumi-outdoor | 226 | Outdoor/industrial |
| LIGHTING ACCESSORIES | lumi-sys | 57 | System components |
| DOWN LIGHT | lumi-indoor | ~remaining | Indoor by nature |
| WALL WASHER | lumi-outdoor | ~remaining | Outdoor arch by nature |

### Unresolved → Manual Queue (5 products)

| Base Code | Name | Category | Action |
|-----------|------|----------|--------|
| LB | LB DEMO BOX - 2 OF SPOTLIGHTS | SAMPLE BOX | → `public_visible=false` |
| LB | LB DEMO BOX - 2 OF SPOTLIGHTS | SAMPLE BOX | → `public_visible=false` |
| LB | LB DEMO BOX - 1 OF SPOTLIGHTS | SAMPLE BOX | → `public_visible=false` |
| LB DEMO BOX - 2 | LB DEMO BOX - 2 OF SPOTLIGHTS | SAMPLE BOX | → `public_visible=false` |
| LB DEMO BOX - 1 | LB DEMO BOX - 1 OF SPOTLIGHTS | SAMPLE BOX | → `public_visible=false` |

**Recommendation**: All 5 are demo/sample boxes. Flag as `public_visible=false`. No collection assignment needed.

---

## ITEM 3: CATEGORY MERGE MAP (80 → 55 canonical)

### Merges (where multiple current values → one canonical)

| Current Values | → Canonical | Object Class |
|---------------|-------------|-------------|
| WALL LIGHT, WALL Lamp, WALL/CEILING LAMPS | wall-light | luminaire |
| CEILING LIGHT, CEILING RECESSED LIGHT, CEILING SURFACE LIGHT | ceiling-light | luminaire |
| Ceiling Suspended Light, PENDANT LIGHT, SUSPENDED LAMP | pendant-light | luminaire |
| PANEL LIGHT, OFFICE LIGHT | panel-light | luminaire |
| STRIP LIGHT, COB STRIP LIGHT | strip-light | light_engine |
| LED MODULES, LINEAR MODULE | led-module | light_engine |
| LED DRIVERS, Magnetic In-Track Drivers, POWER SUPPLY | led-driver | driver |
| TIMERS & CONTROLLERS, CONTROLER, SENSORS, PHOTOCELL, DIGITAL TIMER, MECHANICAL TIMER, SMART WIFI SOCKET | controller | controller |
| TRACK ACCESSORIES, MAGNETIC TRACK ACCESSORIES, Magnetic Track Accessories | track-accessory | accessory |
| ALUMINUM PROFILES, ALUMINUM PROFILE KIT | aluminum-profile | profile |
| LIGHT FIXTURE, LIGHT | light-fixture | luminaire |
| LINEAR SYSTEM, LINEAR TRUNKING | linear-system | system |
| SILICONE, ELECTRICAL ACCESSORIES, LIGHTBOX ACCESSORIES | accessory | accessory |

### Direct Mappings (1:1, no merge — examples)

| Current | → Canonical | Object Class |
|---------|-------------|-------------|
| SPOT LIGHT | spot-light | luminaire |
| DOWN LIGHT | down-light | luminaire |
| FLOOD LIGHT | flood-light | luminaire |
| GARDEN LIGHT | garden-light | luminaire |
| NEON FLEX | neon-flex | light_engine |
| DIFFUSER | diffuser | diffuser |
| END CAP | end-cap | end_cap |
| CONNECTORS & FASTENERS | connector | connector |

---

## ITEM 4: OBJECT CLASS ASSIGNMENT RULES

Every product gets typed via the category merge map (column 3 above):

| Object Class | Sub-types | Products Affected (est.) | Public Grid? |
|-------------|-----------|------------------------|-------------|
| **luminaire** | spot, down, wall, flood, panel, track, ceiling, pendant, bollard, garden, inground, underwater, street, industrial, brick, etc. | ~48,000 | Yes |
| **light_engine** | led_strip, neon_flex, cob_strip, led_module, linear_module | ~1,500 | Yes |
| **system** | linear_system, modular_system, magnetic_system | ~400 | Yes |
| **profile** | aluminum_profile, profile_kit | ~36 | Optional |
| **track** | magnetic_track | ~6 | Optional |
| **driver** | cv_driver, cc_driver, in_track_driver | ~270 | No (configurator only) |
| **controller** | timer, sensor, photocell, rgb_controller | ~65 | No (configurator only) |
| **diffuser** | opal_diffuser | ~765 | No (configurator only) |
| **end_cap** | profile_end_cap | ~25 | No (configurator only) |
| **connector** | middle_connector | ~9 | No (configurator only) |
| **accessory** | mounting_hardware, clip, bracket, silicone, sample_box, lightbox_part | ~2,500 | No |

---

## ITEM 5: ROLLBACK / SAFETY PLAN

### Before any writes:
1. **Backup snapshot**: `db.products.aggregate([{$out: "products_backup_phase1a"}])` — full copy of products collection
2. **Change log**: Every modification logged to `migration_audit_log` with: product_id, field, old_value, new_value, rule_applied, timestamp
3. **Dry-run mode**: Script defaults to dry-run (report only). Must explicitly pass `--apply` flag to write.
4. **Rollback command**: `db.products.drop(); db.products_backup_phase1a.aggregate([{$out: "products"}])` — instant full restore

### During writes:
- Batch operations with `$set` (additive, never deletes existing fields)
- CUS: sets `is_custom=true, public_visible=false` (does NOT delete records)
- Collection: sets `collection_slug` only where currently NULL
- All writes atomic per-product via `update_one`

### After writes:
- Before/after count verification
- Spot-check 20 random modified records
- Verify no regression on existing products (already-assigned collections unchanged)

---

## BEFORE / AFTER SUMMARY

| Metric | Before | After (projected) |
|--------|--------|-------------------|
| Total products | 53,679 | 53,679 (no deletions) |
| CUS records exposed publicly | 25 | 0 |
| SAMPLE BOX exposed publicly | 5 | 0 |
| Products without collection_slug | 21,775 (40.6%) | 5 (~0.01%) |
| Collection coverage | 59.4% | ~100% |
| Category values | 80 | 80 (merge map ready, not applied yet) |
| Taxonomy dictionaries | 0 | 6 collections created |

---

## PENDING YOUR APPROVAL

Please confirm:
- [ ] CUS exclusion list (23 records) — correct?
- [ ] ARCUS false positive exclusion — agree?
- [ ] SAMPLE BOX → public_visible=false — agree?
- [ ] Family→Collection rules (HIGH confidence, 2,736 products) — proceed?
- [ ] Category→Collection rules (MEDIUM confidence, 19,034 products) — proceed?
- [ ] Category merge map (80→55) — acceptable mappings?
- [ ] Object class assignments — logic correct?
- [ ] Rollback plan — sufficient?

Once approved, I'll run the Phase 1A migration script with full backup + audit logging.
