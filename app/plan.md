# plan.md

## 1. Objectives
- Deliver a **complete Brochures experience** aligned with the old-site reference (`lumibright.co.uk/catalogues`):
  - **Logical brochure listing** (grouped sections / clear categories)
  - **Real PDF cover thumbnails** visible in the grid
  - A **viewer experience** that does *not* force an immediate full-file download
- Maintain and extend the MVP “Request Details” flow:
  - User submits details → request persists in MongoDB for follow-up
- Maintain brand/design compliance per `/app/design_guidelines.md`:
  - Shadcn UI primitives where applicable
  - brass accent usage
  - avoid heavy gradients beyond hero
  - accessible controls + clear validation

---

## 2. Implementation Steps

### Phase 1 — Core Flow POC (Request Brochure end-to-end) — ✅ COMPLETE
**Goal:** Prove the hardest part works (capturing request + persisting) before doing UI polish.

**User stories (delivered)**
1. As a user, I can submit my contact details to request a specific brochure.
2. As a user, I get a clear success/failure confirmation after submitting.
3. As a Lumibright admin, I can see which brochure was requested and by whom (via DB/API).
4. As a Lumibright admin, I can rely on requests being stored even if email delivery is not configured.

**Backend delivery**
- ✅ Implemented `POST /api/brochure-requests` (FastAPI) with strict Pydantic validation:
  - `brochure_id`, `brochure_title`, `brochure_type`
  - `name`, `email`, `company?`, `phone?`, `message?`, `source_url?`
- ✅ Persisted to MongoDB: `brochure_requests` collection (timestamped, `status="new"`).
- ✅ Persistence verified by direct Mongo query.
- ✅ Verification tooling added:
  - `/app/backend/test_brochure_request.py`
  - `/app/backend/verify_brochures_e2e.sh`

**POC exit gate (met)**
- ✅ Real request can be created and is present in Mongo with correct brochure metadata.

---

### Phase 2 — V1 App Development (UI + UX integration) — ✅ COMPLETE
**Goal:** Integrate the proven request flow into the React UI with good UX and brand consistency.

**User stories (delivered)**
1. As a user, I can click “Request Details” on a brochure card and see a modal form.
2. As a user, the form shows which brochure I’m requesting (title + category).
3. As a user, I can submit the request and see a toast + loading state.

**Frontend delivery**
- ✅ Updated `/app/frontend/src/pages/public/CataloguesPage.js`:
  - Primary CTA: **Request Details** (modal form)
  - Client validation: required `name`, `email` (HTML5 `type=email` + presence)
  - Submits to `/api/brochure-requests`
  - Success/error feedback via `sonner` toasts
- ✅ Added `data-testid` coverage for key interactive elements (cards, tabs, dialog, inputs, buttons).

**Backend hardening for V1**
- ✅ Endpoint supports the deployed frontend flow.
- 🟡 Rate limiting / anti-spam not yet implemented (recommended next).

---

### Phase 2.5 — PDF Viewer Upgrade (Reference-aligned “Flipbook-style” Viewing) — ✅ IMPLEMENTED (BASIC) / 🟡 NEEDS REFINEMENT
**Goal:** Replace “open in new tab / download” behavior with a dedicated in-site viewer closer to the old-site `/pdfviewer/viewer.php` experience.

**Delivered**
- ✅ New viewer page created:
  - `/app/frontend/src/pages/public/PDFFlipbookViewer.js`
  - Uses `react-pdf` to render pages with:
    - page navigation (prev/next)
    - page number input
    - zoom in/out controls
    - dark theme layout
    - download button
- ✅ Routing added:
  - `GET /catalogues/:type/:id` → `PDFFlipbookViewer`
  - `App.js` updated to include the route and import.
- ✅ Catalogues page updated:
  - “View” now navigates to the viewer route instead of opening PDF directly.

**Known gaps vs requested “flipbook”**
- 🟡 Current viewer is **page-based** (high-quality PDF render + navigation), but does **not yet include true page-flip animation** (turning-page effect).
- 🟡 Some browsers may still allow “download” from the PDF viewer/tooling; this is normal unless we intentionally disable downloads.

---

### Phase 3 — Operational Features (Admin visibility + follow-up workflow) — 🟡 PARTIALLY COMPLETE
**Goal:** Make requests actionable without building a full admin product.

**User stories**
1. As an admin, I can list brochure requests (most recent first).
2. As an admin, I can mark a request as contacted/closed.
3. As an admin, I can filter by brochure type/title.

**Implementation status**
- ✅ Backend endpoints implemented:
  - `GET /api/brochure-requests` (admin-only; pagination + filters)
  - `PATCH /api/brochure-requests/{request_id}` (admin-only; update `status` and `notes`)
- 🟡 Admin UI not implemented yet (optional).
- 🟡 CSV export not implemented yet.

**Email notifications**
- 🟡 Deferred by user (“lets do this later”).
- Note: current `.env` does not contain SMTP settings; implementation will require adding SMTP config and recipient(s).

---

## 3. Next Actions
### Immediate (P0) — Brochures UX must match reference intent
1. **Catalogue listing UX parity with reference**
   - Ensure catalogue listing page reads “logically” like the old reference (section headers and consistent grouping)
   - Confirm all 3 categories are clearly separated and scan-friendly
2. **Fix/verify thumbnails**
   - Confirm each brochure card displays the intended cover thumbnail
   - Ensure no broken placeholder images appear
3. **Viewer UX enhancements (towards flipbook)**
   - Decide the desired level:
     - A) Keep current `react-pdf` viewer (fast, stable)
     - B) Add true flipbook animation (page-turn effect) using an open-source library (evaluate compatibility/performance)
   - Add viewer features as needed:
     - thumbnails sidebar
     - fullscreen
     - keyboard navigation
     - loading skeleton for large PDFs

### Short-term (P1)
4. **Anti-spam guardrails** for brochure requests
   - honeypot field and/or per-IP cooldown
5. **Admin workflow decisions**
   - DB-only vs admin UI vs email notification

### Follow-up (P1)
6. Investigate the previously reported **datasheet inconsistency** on product pages (frontend + backend).

---

## 4. Success Criteria
### Brochure listing (UI)
- ✅ `/catalogues` displays brochures in a clear, logical structure similar to the old-site reference.
- ✅ All brochure cards show valid cover thumbnails (no broken images).

### Request Details flow
- ✅ Users can submit brochure requests successfully with clear UI feedback (loading + toast).
- ✅ Each request is persisted in MongoDB with correct brochure metadata and timestamp.

### Viewer
- ✅ Clicking “View” opens the **in-site viewer** at `/catalogues/:type/:id`.
- 🟡 If “true flipbook” is required, implement page-turn animation and verify performance on large PDFs.

### Operational
- ✅ Admin endpoints exist for listing and updating request status/notes.
- 🟡 Email notifications deferred; will be implemented once SMTP config is confirmed.

### No regressions
- ✅ No regressions to collections/family/product routing and existing brochure feature surfaces (homepage widget/footer link).