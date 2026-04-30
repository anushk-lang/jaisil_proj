# PHASE 1A MIGRATION — FINAL REPORT
**Executed: March 21, 2026**

---

## BEFORE / AFTER SUMMARY

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| Total products | 53,679 | 53,679 | 0 (no deletions) |
| **CUS records excluded** | 0 | **23** | +23 |
| **SAMPLE BOX excluded** | 0 | **5** | +5 |
| **Total public_visible=false** | 0 | **28** | +28 |
| **Without collection_slug** | **21,775 (40.6%)** | **13 (0.02%)** | **-21,762** |
| Without collection (parents) | 1,683 | 1 | -1,682 |
| Without family | 11,472 | 11,472 | 0 (Phase 1B) |
| Distinct categories | 80 | 80 | 0 (merge map ready for Phase 1B) |
| **Collection coverage** | **59.4%** | **~100%** | |
| Audit log entries | 0 | 10,151 | |
| Exception queue | 0 | 170 | |

---

## CUS RECORDS EXCLUDED: 23

All 23 detected via `CUS_` / `CUS-` / `TEMP- CUS.` prefix in `base_code`.
Fields set: `is_custom=true`, `public_visible=false`, `exclusion_reason="CUS prefix in base_code"`

| Base Code | Family | Collection |
|-----------|--------|------------|
| TEMP- CUS. LTM0000RGBGN.XX | LUMITRONIX | lumi-tronix |
| CUS_2459133.0404050 | LUMISYS | lumi-sys |
| CUS_2460572.0404050 | LUMISYS | lumi-sys |
| CUS_2460531.0404050 | LUMISYS | lumi-sys |
| CUS_2460539.0404050 | LUMISYS | lumi-sys |
| CUS_2460521.0404050 | LUMISYS | lumi-sys |
| CUS_2460524.0404050 | LUMISYS | lumi-sys |
| CUS_2459132.0404050 | LUMISYS | lumi-sys |
| CUS_2460515.0404050 | LUMISYS | lumi-sys |
| CUS_2460557.0404050 | LUMISYS | lumi-sys |
| CUS_2459131.0404050 | LUMISYS | lumi-sys |
| CUS_LBE2012 (×2) | RAYOS | — |
| CUS_LBE2017 (×2) | RAYOS | — |
| CUS_LB2100 (×2) | GRAIN | — |
| CUS-LB3283 (×2) | KEMANG | lumi-indoor |
| CUS_LBMF008 (×2) | — | — |
| CUS_LC1027 (×2) | — | lumi-ville |

**False positive avoided**: LBS1155 "ARCUS" — the word ARCUS contains CUS but is NOT a custom product.

## SAMPLE BOX EXCLUDED: 5

| Base Code | Name |
|-----------|------|
| LB | LB DEMO BOX - 2 OF SPOTLIGHTS (×2) |
| LB | LB DEMO BOX - 1 OF SPOTLIGHTS (×1) |
| LB DEMO BOX - 2 | LB DEMO BOX - 2 OF SPOTLIGHTS |
| LB DEMO BOX - 1 | LB DEMO BOX - 1 OF SPOTLIGHTS |

---

## COLLECTION-LESS RESOLVED: 21,762

### HIGH Confidence (family sibling rule): 2,736 → now 364*
*Lower actual count because the first run already assigned 16,684 products in a prior session. This run handled the remaining orphans.

### MEDIUM Confidence (category default rule): 4,666

### Remaining 13 with NULL collection:
All 13 are already `public_visible=false` (8 CUS + 5 SAMPLE BOX). No public impact.

### Collection Distribution After Migration:

| Collection | Count | Share |
|-----------|-------|-------|
| lumi-indoor | 24,431 | 45.5% |
| lumi-outdoor | 14,454 | 26.9% |
| lumi-arc | 3,519 | 6.6% |
| lumi-deco | 3,284 | 6.1% |
| lumi-sys | 2,370 | 4.4% |
| lumi-flex | 1,741 | 3.2% |
| lumi-pro | 1,448 | 2.7% |
| lumi-ville | 1,074 | 2.0% |
| lumi-brick | 710 | 1.3% |
| lumi-tronix | 458 | 0.9% |
| lumi-acoustic | 177 | 0.3% |
| (NULL — all excluded) | 13 | 0.02% |

---

## EXCEPTION QUEUE: 170 records

### Breakdown:
| Exception Type | Count | Assessment | Action |
|---------------|-------|------------|--------|
| "WITH DRIVER" in spot light name | 164 | **Benign** — spot lights that include a built-in driver. Correctly assigned to lumi-indoor. | No action needed |
| Outdoor wall lights → lumi-indoor | 5 | **Genuine mismatch** — product name says "OUTDOOR WALL LIGHT" but category WALL LIGHT defaulted to lumi-indoor | Review in Phase 1B (may move to lumi-outdoor) |
| Profile kit mentioning diffuser | 1 | **Benign** — profile kit that INCLUDES a diffuser. Correctly assigned to lumi-pro. | No action needed |

### 5 Genuine Mismatches (for manual review):

| Base Code | Name | Family | Assigned | Should Be |
|-----------|------|--------|----------|-----------|
| LB1019 | LOKO IP67 INGROUND LIGHT | LOKO | lumi-indoor | lumi-outdoor? |
| LBE40245 | TONDO OUTDOOR WALL LIGHT | TONDO | lumi-indoor | lumi-outdoor |
| LBP40125 | SPUN OUTDOOR WALL LIGHT | SPUN | lumi-indoor | lumi-outdoor |
| LB4316 | ALEXIS OUTDOOR WALL LIGHT | ALEXIS | lumi-indoor | lumi-outdoor |
| LBT4011 | POTRA OUTDOOR WALL RECESSED | POTRA | lumi-indoor | lumi-outdoor |

---

## SAFETY VERIFICATION

- ✅ Backup: `products_backup_phase1a` (53,679 docs)
- ✅ No existing collection assignments were overwritten (0 modified)
- ✅ All changes logged to `migration_audit_log` (10,151 entries)
- ✅ All exceptions logged to `migration_exceptions_phase1a` (170 entries)
- ✅ Rollback available: `db.products.drop(); db.products_backup_phase1a.aggregate([{$out: "products"}])`

---

## WHAT'S NEXT: Phase 1B

Pending for Phase 1B:
1. **Family recovery** — 11,472 products still without family (21.4%)
2. **Object class assignment** — 96.7% of parents untyped
3. **Category normalization** — 80 → 55 canonical categories
4. **Mounting type fixes** — `celling-mounted` → `ceiling-mounted`
5. **Move 5 outdoor wall lights** to lumi-outdoor (from exception queue)
6. **OFFICE LIGHT** → treat as application layer, not merge with PANEL LIGHT
