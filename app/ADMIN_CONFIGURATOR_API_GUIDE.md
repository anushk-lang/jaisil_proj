# Configurator Data Management API

## Overview
Backend API endpoints for managing product configurator data. Allows your team to enhance, balance, and correct variant relationships and merging status for any collection.

## Base URL
`https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator`

---

## Endpoints

### 1. Get Collection Statistics
**GET** `/collections/{collection_slug}/stats`

View current configurator status for any collection.

**Example Request:**
```bash
curl "https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator/collections/lumi-pro/stats"
```

**Response:**
```json
{
  "collection_slug": "lumi-pro",
  "total_products": 23179,
  "base_products": 1793,
  "variants": 21386,
  "merged_products": 1793,
  "needs_attention": 0,
  "multi_variant_bases": 450,
  "sample_multi_variant": [
    {
      "base_code": "LB2234",
      "variant_count": 15,
      "merged_status": true
    }
  ]
}
```

---

### 2. Enable Configurator for Collection
**POST** `/collections/{collection_slug}/enable-configurator`

Bulk enable configurator for all base products in a collection.

**Example Request:**
```bash
curl -X POST "https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator/collections/lumi-deco/enable-configurator"
```

**Response:**
```json
{
  "success": true,
  "collection_slug": "lumi-deco",
  "products_updated": 856,
  "message": "Configurator enabled for 856 base products"
}
```

**Use Case:** Quickly enable configurator for an entire collection at once.

---

### 3. Set Product Merged Status
**POST** `/products/{product_id}/set-merged`

Set the merged status for a single product.

**Request Body:**
```json
{
  "merged": true,
  "variant_of": null
}
```

**Example Request:**
```bash
curl -X POST "https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator/products/abc-123-def/set-merged" \
  -H "Content-Type: application/json" \
  -d '{"merged": true, "variant_of": null}'
```

**Parameters:**
- `merged` (boolean): Set to `true` for base products, `false` for variants
- `variant_of` (string, optional): Base code this product is a variant of

**Use Case:** Manually correct a single product's configurator status.

---

### 4. Get Base Codes with Variants
**GET** `/collections/{collection_slug}/base-codes?min_variants=2`

List all base codes that have multiple products (configurator candidates).

**Example Request:**
```bash
curl "https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator/collections/lumi-pro/base-codes?min_variants=5"
```

**Response:**
```json
{
  "collection_slug": "lumi-pro",
  "total_base_codes_with_variants": 120,
  "base_codes": [
    {
      "base_code": "LB2234",
      "variant_count": 15,
      "merged_status": true,
      "sample_name": "ORACLE LB2234 - SPOT LIGHT",
      "product_ids": ["id1", "id2", "id3", ...]
    }
  ]
}
```

**Use Case:** Identify which products need variant organization or have configurator issues.

---

### 5. Auto-Fix Variant Relationships
**POST** `/collections/{collection_slug}/fix-variants`

Automatically organize variants for a base code - set one as parent, others as variants.

**Request Body:**
```json
{
  "base_code": "LB2234",
  "parent_product_id": "abc-123-def"
}
```

**Example Request:**
```bash
curl -X POST "https://flipbook-gallery-1.preview.emergentagent.com/api/admin/configurator/collections/lumi-pro/fix-variants" \
  -H "Content-Type: application/json" \
  -d '{"base_code": "LB2234", "parent_product_id": "abc-123-def-456"}'
```

**What it does:**
- Sets specified product as parent (`merged_flat_products: true`, `variant_of: null`)
- Sets all other products with same base_code as variants (`merged_flat_products: false`, `variant_of: "LB2234"`)

**Use Case:** Quickly organize a product family with one API call.

---

### 6. Bulk Update Products
**POST** `/collections/{collection_slug}/bulk-update`

Update multiple products in one request.

**Request Body:**
```json
{
  "updates": [
    {
      "product_id": "id1",
      "merged_flat_products": true,
      "variant_of": null
    },
    {
      "product_id": "id2",
      "merged_flat_products": false,
      "variant_of": "LB2234"
    }
  ]
}
```

**Use Case:** Make multiple corrections efficiently.

---

## Workflow Examples

### Example 1: Enable Configurator for New Collection

```bash
# Step 1: Check current status
curl "{{BASE_URL}}/collections/lumi-deco/stats"

# Step 2: Enable configurator
curl -X POST "{{BASE_URL}}/collections/lumi-deco/enable-configurator"

# Step 3: Verify
curl "{{BASE_URL}}/collections/lumi-deco/stats"
```

### Example 2: Fix Incorrect Variant Relationship

```bash
# Step 1: Find base codes with variants
curl "{{BASE_URL}}/collections/lumi-pro/base-codes?min_variants=2"

# Step 2: Review the product_ids returned

# Step 3: Auto-fix by setting the correct parent
curl -X POST "{{BASE_URL}}/collections/lumi-pro/fix-variants" \
  -H "Content-Type: application/json" \
  -d '{"base_code": "LB2234", "parent_product_id": "correct-parent-id"}'
```

### Example 3: Manually Correct Single Product

```bash
# Unmerge a product that shouldn't be a base
curl -X POST "{{BASE_URL}}/products/wrong-product-id/set-merged" \
  -H "Content-Type: application/json" \
  -d '{"merged": false, "variant_of": "PARENT_CODE"}'
```

---

## Current Collection Status

| Collection | Base Products | Merged | Variants | Status |
|------------|--------------|--------|----------|--------|
| lumi-outdoor | 1,282 | 1,282 | 12,088 | ✅ Complete |
| lumi-indoor | 1,410 | 1,410 | 3,732 | ✅ Complete |
| lumi-arc | 412 | 412 | 3,107 | ✅ Complete |
| lumi-pro | 1,793 | 1,793 | 21,386 | ✅ Complete |
| lumi-flex | 579 | 0 | 1,337 | ⚠️  No merge filter |
| lumi-deco | ~800 | TBD | TBD | ⏳ Pending |
| lumi-brick | ~300 | TBD | TBD | ⏳ Pending |

---

## Notes

- **merged_flat_products = true**: Product shows in catalog (base product with configurator)
- **merged_flat_products = false/null**: Hidden from catalog (shown as variant option)
- **variant_of = "CODE"**: This product is a variant of CODE
- **variant_of = null**: This is a base product (or standalone)

## Access
These endpoints are open for internal use. Consider adding authentication if exposing externally.
