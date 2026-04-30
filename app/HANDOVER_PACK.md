# Lumibright CMS — Final Handover Pack
## Core PIM Rebuild: COMPLETE & FROZEN (March 21, 2026)

---

## 1. Architecture Summary

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (React)                      │
│  Port 3000 · Shadcn UI · TailwindCSS · react-router-dom │
├─────────────┬────────────────────────┬──────────────────┤
│ Public Pages│  Admin Pages (Protected)│  Components      │
│ Homepage    │  /admin/review          │  AdminShell      │
│ Products    │  /admin/audits          │  ProductCard     │
│ Collections │  /admin/datasheets      │  SEO             │
│ Family Page │  /admin/publish         │  Configurator    │
│ Accessories │  /admin/taxonomy        │  ShareConfig     │
│ Disambig.   │  /admin/canonical       │                  │
└──────┬──────┴────────────┬───────────┴──────────────────┘
       │                   │
       │  REACT_APP_BACKEND_URL / /api prefix
       │                   │
┌──────▼───────────────────▼──────────────────────────────┐
│                   BACKEND (FastAPI)                       │
│         Port 8001 · Motor (async MongoDB)                │
├──────────────────┬──────────────────────────────────────┤
│  search_router   │  admin_router                         │
│  /api/search/*   │  /api/pim-admin/*                     │
│  Public queries  │  Governance, CRUD, Audits             │
└──────────────────┴─────────────┬────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │     MongoDB              │
                    │  lumibright_cms           │
                    │  13+ collections         │
                    └──────────────────────────┘
```

**Key Principles (Frozen)**
- One family = one public page. Variants sit inside via configurator.
- Accessories/components never appear in main luminaire grids.
- `canonical_slug` is the unique family route identifier.
- Legacy child-level routes (`/:collection/:family/:productId`) removed.
- Query params encode variant config + accessories — no duplicate canonical pages.

---

## 2. Final Route Map

### Public Routes
| Route | Description |
|-------|-------------|
| `/` | Homepage with collections widget, featured families |
| `/products` | Products discovery/overview |
| `/products/catalog` | Global luminaire listing (parents only) |
| `/products/accessories` | Accessories grid (317 items, 11 category filters) |
| `/{collection}` | Collection listing (e.g., `/lumi-indoor`) |
| `/{collection}/{canonical_slug}` | Family detail page + configurator |
| `/{collection}/{canonical_slug}?power=X&cct=Y&acc=slug` | Shared configuration |
| `/catalogues` | Brochures/catalogues |
| `/about`, `/contact`, `/news` | Static/content pages |

### Admin Routes (Protected — requires login)
| Route | Description |
|-------|-------------|
| `/admin` | Dashboard overview |
| `/admin/products` | Product management |
| `/admin/import` | Data import tools |
| `/admin/ai-generation` | AI enrichment tools |
| `/admin/brands` | Brands & categories |
| `/admin/mounting-types` | Mounting types |
| `/admin/applications` | Applications taxonomy |
| `/admin/projects` | Projects |
| `/admin/downloads` | Downloads management |
| `/admin/news` | News/blog management |
| `/admin/review` | Manual review dashboard (6 queue tabs) |
| `/admin/audits` | Nightly audit viewer |
| `/admin/datasheets` | Datasheet batch management |
| `/admin/publish` | Publish gates (readiness checks) |
| `/admin/taxonomy` | Taxonomy protection (lock/unlock) |
| `/admin/canonical` | Canonical/duplicate validation |
| `/admin/data-audit` | Data audit download |

---

## 3. API Endpoint List

### Search Router — Public (`/api/search/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/search/products` | Paginated search with 14 filters |
| GET | `/api/search/facets` | Facet counts for active filters |
| GET | `/api/search/family/{slug}` | Parent + variants + attribute options + system_family_type |
| GET | `/api/search/collections` | Collection summary with counts |
| GET | `/api/search/accessories` | Accessories grid with category facets |
| GET | `/api/search/resolve/{ref}` | Legacy UUID → canonical redirect |
| GET | `/api/search/featured-families` | Homepage widget data |
| GET | `/api/search/compatible-accessories/{slug}` | BOM + auto-detected accessories (required/recommended/compatible) |
| GET | `/api/search/stats` | Overall search index statistics |

### Admin Router — Governance (`/api/pim-admin/`)

**Datasheets**
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/pim-admin/datasheets` | Create datasheet record |
| GET | `/api/pim-admin/datasheets` | List all datasheets (paginated) |
| GET | `/api/pim-admin/datasheets/family/{slug}` | Family + variant datasheets |
| GET | `/api/pim-admin/datasheets/missing` | Families without datasheets |
| DELETE | `/api/pim-admin/datasheets/{id}` | Delete datasheet |
| POST | `/api/pim-admin/datasheets/batch` | Batch create datasheets |

**Manual Review**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/pim-admin/review-queue` | All anomaly queues with counts |
| POST | `/api/pim-admin/review-queue/action` | Execute review action (exclude/skip/validate/reject) |

**Publish Gates**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/pim-admin/publish-overview` | Paginated families with readiness scores |
| POST | `/api/pim-admin/publish/{slug}` | Publish family (10-point check) |
| POST | `/api/pim-admin/unpublish/{slug}` | Unpublish family |
| POST | `/api/pim-admin/bulk-publish` | Bulk publish/unpublish |
| GET | `/api/pim-admin/publish-check/{slug}` | Detailed publish readiness |

**Taxonomy Protection**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/pim-admin/taxonomy` | List taxonomies with lock status |
| POST | `/api/pim-admin/taxonomy/{collection}/lock` | Lock taxonomy |
| POST | `/api/pim-admin/taxonomy/{collection}/unlock` | Unlock taxonomy |
| POST | `/api/pim-admin/taxonomy/edit` | Edit entry (blocked if locked) |
| GET | `/api/pim-admin/taxonomy/audit-log` | Change audit trail |
| GET | `/api/pim-admin/taxonomy/{collection}/entries` | View taxonomy entries |

**Canonical Validation**
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/pim-admin/canonical-validation` | 6-check integrity report |

**Audits**
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/pim-admin/audit/run` | Trigger nightly audit |
| GET | `/api/pim-admin/audit/latest` | Latest audit report |
| GET | `/api/pim-admin/audit/history` | Audit history |

**BOM / System**
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/pim-admin/bom` | Create BOM compatibility entry |
| GET | `/api/pim-admin/bom/{slug}` | Family BOM entries |
| GET | `/api/pim-admin/bom/auto-detect/{slug}` | Auto-detect compatible accessories |
| GET | `/api/pim-admin/system-families` | List system families by category |
| GET | `/api/pim-admin/integrity-report` | Data integrity metrics |

---

## 4. Governance Rules

### Publish Gate (10-point check)
A family must pass **7 of 10** checks to be publishable:

| # | Check | What it validates |
|---|-------|-------------------|
| 1 | `has_family_name` | Family name is not empty |
| 2 | `has_base_code` | Base code assigned |
| 3 | `has_primary_image` | At least one product image |
| 4 | `has_collection` | Assigned to a collection |
| 5 | `has_category` | Category assigned |
| 6 | `is_luminaire` | Object class = "luminaire" |
| 7 | `has_variants` | At least 1 variant linked |
| 8 | `has_power_data` | Power numeric value present |
| 9 | `has_datasheets` | At least 1 datasheet uploaded |
| 10 | `no_duplicate_slug` | Canonical slug is unique |

**Blocking**: Families scoring <7 cannot be published. Blocking reasons are shown inline.

### Taxonomy Lock Rules
| Collection | Key Field | Entries |
|------------|-----------|---------|
| `taxonomy_collections` | slug | 14 |
| `taxonomy_applications` | slug | 11 |
| `taxonomy_mounting_types` | slug | 15 |
| `taxonomy_object_classes` | class_name | 11 |
| `taxonomy_category_merge_map` | canonical_slug | 80 |
| `family_registry` | family_slug | 1,168 |

- **Locked**: All edits to that taxonomy are blocked with HTTP 403.
- **Unlocked**: Edits proceed normally but are audit-logged.
- All lock/unlock/edit actions are recorded in `taxonomy_audit_log`.

### Canonical Validation (6 checks)
| Check | Severity | Description |
|-------|----------|-------------|
| Duplicate slugs | CRITICAL | Two+ search docs share the same canonical_slug |
| Empty/null slugs | CRITICAL | Search docs missing canonical_slug |
| Bad slug format | WARNING | Uppercase or spaces in slugs |
| Orphan search entries | WARNING | Search doc references non-existent parent product |
| Missing from search | WARNING | Parent product not indexed in search_documents |
| Variant leak | CRITICAL | A child variant appears in the search index as a parent |

**Current status: CLEAN (0 issues)**

---

## 5. Search/Filter Schema

The `search_documents` collection (3,792 records) powers all public listing queries:

| Field | Type | Used For |
|-------|------|----------|
| `canonical_slug` | string (unique index) | URL routing |
| `family` | string | Display name |
| `base_code` | string | Product code |
| `object_class` | string | luminaire/accessory/driver/etc. |
| `primary_collection` | string | Collection assignment |
| `primary_category` | string | Category slug |
| `primary_category_name` | string | Category display name |
| `mounting_type_slug` | string | Mounting type filter |
| `application_slug` | string | Application filter |
| `primary_image` | string | Thumbnail URL |
| `variant_count` | int | Number of linked variants |
| `power_numeric` | float | Power range (min) |
| `beam_angle_numeric` | float | Beam angle |
| `cct_values` | array[int] | CCT options |
| `ip_rating_normalized` | string | IP rating |
| `body_finish_normalized` | string | Finish/color |
| `published` | bool | Publish status |

---

## 6. Manual Review Queue Status

| Queue | Count | Description |
|-------|-------|-------------|
| Familyless | 703 | Products without family assignment |
| Orphan | 163 | Products without collection/category |
| Auto-promoted | 564 | Variants auto-promoted to parent |
| No base code | 13 | Products missing base code |
| Zero SKU | 10 | Products with no SKU variants |
| **Total** | **866** | **Pending manual review** |

---

## 7. Backlog / Deferred Items

| Priority | Item | Notes |
|----------|------|-------|
| P2 | PDF/Email export for configurations | Generate PDF spec sheets from share config |
| P2 | Brochure email notifications | SMTP integration for brochure requests |
| P2 | Admin UI for brochure requests | View/manage brochure form submissions |
| P3 | AI Data Enrichment Pipeline | Auto-fill missing specs using AI |
| P3 | Manual review resolution tooling | Batch assign, link, or delete flagged items |

---

*Document generated: March 21, 2026*
*Core rebuild: APPROVED & FROZEN*
