# Lumibright CMS — Operational SOP
## For Internal Admin Team

---

## 1. How to Publish / Unpublish Families

**Where**: `/admin/publish` (Publish Gates page)

### Publishing a Single Family
1. Navigate to **Publish Gates** in the admin sidebar
2. Use the **search bar** to find the family by name or slug
3. Check the **Readiness** column — green check (6+/8) means publishable
4. Click the **Publish** button on the right
   - If the family passes 7+ of 10 detailed checks → it is published immediately
   - If it fails → you'll see a red expandable row listing the **blocking reasons**
5. Fix the blocking issues (e.g., upload a datasheet, add an image) and try again

### Unpublishing
1. Find the published family (filter by "Published" using the green stats card)
2. Click **Unpublish** → immediate effect, family returns to Draft

### Bulk Operations
1. Use the **checkboxes** on the left to select multiple families
2. Click **Publish Selected** or **Unpublish Selected** in the toolbar
3. Review the result toast — it reports X/Y successful
4. Families that fail readiness checks are skipped with reasons

### What the Readiness Checks Mean
- **8/8 overview score**: Quick check (family name, base code, image, collection, category, is luminaire, has variants, has power data)
- **10/10 detailed score** (on publish): Adds datasheet check + duplicate slug check
- **Minimum to publish**: 7/10

---

## 2. How to Manage Datasheets

**Where**: `/admin/datasheets` (Datasheets page)

### Adding a Datasheet
1. Click **Add Datasheet** button
2. Fill in:
   - **Family slug** (canonical_slug of the product family)
   - **File URL** (direct link to the PDF/document)
   - **File name** and **description**
   - **Level**: Family-level (applies to all variants) or Variant-level (specific product_id)
3. Click Save

### Batch Upload
1. Use the **Batch Upload** section
2. Provide a JSON array of datasheet entries
3. Submit — all entries are created at once

### Viewing/Deleting
- The table shows all datasheets with family slug, file name, level
- Click the **delete** icon to remove a datasheet
- Use the **Missing Datasheets** tab to see which families still need datasheets

### How Datasheets Appear Publicly
- Family-level datasheets show in the "Downloads & Datasheets" section on every family page
- Variant-level datasheets are highlighted when the user selects the matching variant in the configurator

---

## 3. How to Review Nightly Audits

**Where**: `/admin/audits` (Nightly Audits page)

### Running an Audit
1. Click **Run Audit** button
2. Wait 5-10 seconds for the 9-point check to complete
3. The report appears with:
   - **Overall status**: PASS / WARNING / CRITICAL
   - **Individual checks**: Each with pass/fail, count of issues, details

### What the 9 Checks Cover
1. Total product count and index alignment
2. Orphaned products (no collection)
3. Familyless products
4. Missing base codes
5. Duplicate canonical slugs
6. Search index freshness
7. Variant linkage integrity
8. Object class distribution
9. Collection balance

### Reviewing Past Audits
- Click **History** to see previous audit runs
- Compare trends over time to catch data quality regressions

### Action on Failures
- Most audit failures indicate data issues that should be addressed in the **Manual Review** queue
- Critical failures (duplicate slugs, variant leaks) should be escalated immediately

---

## 4. How to Use Taxonomy Locks

**Where**: `/admin/taxonomy` (Taxonomy Protection page)

### Locking a Taxonomy
1. Find the taxonomy in the table (e.g., "Collections", "Mounting Types")
2. Click **Lock** button
3. The status changes to green "Locked" badge
4. From this point, **all edits to this taxonomy are blocked** (API returns 403)

### Unlocking a Taxonomy
1. Click **Unlock** on a locked taxonomy
2. The status returns to amber "Unlocked"
3. Edits are now permitted (but still audit-logged)

### When to Lock
- Lock taxonomies after a data migration or cleanup is finalized
- Lock `family_registry` when you're confident all families are correctly assigned
- Lock `taxonomy_collections` when the collection structure is stable
- **Always lock before a major data import** to prevent accidental overwrites

### Viewing the Audit Log
- Scroll to the **Taxonomy Change Audit Log** section at the bottom
- Filter by specific taxonomy using the buttons
- Every lock, unlock, and edit action is recorded with timestamp

### Viewing Taxonomy Entries
- Click **View entries** under any taxonomy name
- This expands to show all entries in that taxonomy — useful for quick verification

---

## 5. How to Check Canonical Health

**Where**: `/admin/canonical` (Canonical Validation page)

### Running Validation
1. Navigate to the page — validation runs automatically on load
2. Or click **Run Validation** to refresh

### Reading the Report
- **CLEAN**: All 6 checks pass. No action needed.
- **WARNING**: Minor issues found (e.g., a parent not indexed). Review and fix.
- **CRITICAL**: Serious issues (duplicate slugs, variant leaks). Fix immediately.

### The 6 Checks
| Check | What to do if it fails |
|-------|----------------------|
| **Duplicate slugs** | Two families share the same URL. Rename one via admin. |
| **Empty slugs** | A search document has no canonical_slug. Re-run indexing. |
| **Bad format** | Slug has uppercase or spaces. Normalize in database. |
| **Orphan entries** | Search doc points to deleted product. Remove from index. |
| **Missing from search** | Parent product not indexed. Re-run search index build. |
| **Variant leak** | A child variant is in the search index. Remove it — only parents belong. |

### Recommended Cadence
- Run after every data import
- Run after any bulk database operation
- Run before publishing new families
- Run as part of weekly data quality review

---

## 6. How to Handle Manual Review Items

**Where**: `/admin/review` (Manual Review Dashboard)

### Understanding the Queues

| Tab | What it means | Typical action |
|-----|---------------|----------------|
| **Familyless (703)** | Products not assigned to any family | Assign to existing family or create new one |
| **Orphan (163)** | Products without collection/category | Assign collection and category |
| **Auto-promoted (564)** | Variants that were automatically promoted to parent status | Verify if correct; demote back if wrong |
| **No Base Code (13)** | Products missing a base/product code | Add the correct base code |
| **Zero SKU (10)** | Products with no SKU/variant children | Either link variants or exclude if obsolete |

### Taking Action
1. Select a queue tab
2. Review each item — the table shows key fields (name, family, collection, object class)
3. Use the action buttons:
   - **Validate**: Confirm the item is correct as-is
   - **Exclude**: Mark as excluded (removes from public-facing queries)
   - **Skip**: Defer for later review
   - **Reject**: Flag as incorrect data
4. All actions are logged in `review_action_log` for audit purposes

### Priority Order
1. Fix **No Base Code** items first (only 13 — quick wins)
2. Then **Zero SKU** (10 items)
3. Then **Orphan** (163 items — need collection assignment)
4. **Familyless** and **Auto-promoted** are larger queues — handle in batches during data cleanup sprints

---

## Quick Reference Card

| Task | Where | Key Action |
|------|-------|------------|
| Publish a family | `/admin/publish` | Search → Check readiness → Click Publish |
| Upload datasheet | `/admin/datasheets` | Add Datasheet → Fill form → Save |
| Run health check | `/admin/audits` | Click "Run Audit" |
| Lock taxonomy | `/admin/taxonomy` | Click "Lock" on target taxonomy |
| Check routes | `/admin/canonical` | Auto-runs on page load |
| Review data issues | `/admin/review` | Select queue tab → Take action per item |

---

*SOP Version 1.0 — March 21, 2026*
*For questions, contact the development team.*
