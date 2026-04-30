# LUMIBRIGHT PERFORMANCE & CONVERSION AUDIT — GAP ANALYSIS
## Date: March 22, 2026

## 1. CORE WEB VITALS

### LCP (Largest Contentful Paint)
| Page | LCP Element | fetchpriority | preload | Status |
|------|-------------|---------------|---------|--------|
| Homepage | `/hero-realistic.png` (full-screen) | ❌ MISSING | ❌ MISSING | CRITICAL |
| Collection | Collection hero image (dynamic) | ❌ MISSING | N/A | HIGH |
| Product Family | Family hero image (dynamic) | ❌ MISSING | N/A | HIGH |

### CLS (Cumulative Layout Shift)
- 35 `aspect-ratio` usages across codebase ✅
- Hero section: NO explicit height reservation (uses `h-screen` which is OK) ✅
- Images without width/height: ~67 `<img>` tags without `loading` attribute ❌
- Chat widget: `fixed` positioning ✅ (no shift)
- No sticky CTA bar exists yet → reserve space when built

### INP (Interaction to Next Paint)
- AURA chatbot: Loads **eagerly** on every route (327 lines) ❌
- Search input: **No debounce** ❌
- Filters: No virtualization for long lists ❌
- Code splitting: ✅ Implemented (React.lazy in App.js)

### Fonts (Render-blocking)
- **2× `@import` in CSS** (index.css lines 6-8) — RENDER BLOCKING ❌
- Google Fonts (Inter) + Fontshare (Satoshi) = 2 DNS lookups ❌
- `font-display: swap` used in URLs ✅

## 2. MOBILE + iOS

| Check | Status | Detail |
|-------|--------|--------|
| viewport-fit=cover | ❌ MISSING | No notch/Dynamic Island support |
| safe-area-inset | ❌ MISSING | No env() padding |
| -webkit-tap-highlight | ❌ MISSING | Blue/gray flash on tap |
| Input font-size >= 16px | ❌ UNKNOWN | May trigger iOS auto-zoom |
| overscroll-behavior | ❌ MISSING | Rubber-band scroll |
| touch-action: manipulation | ❌ MISSING | Unintentional zoom |
| Mobile hamburger menu | ✅ EXISTS | Sheet component |
| Responsive breakpoints | ✅ EXISTS | sm/md/lg/xl/2xl used |

## 3. LEAD CONVERSION SYSTEM

### Sticky Mobile CTA Bar
**STATUS: ❌ DOES NOT EXIST**
- No persistent WhatsApp / Call / Enquiry buttons on any page
- Footer has links but no conversion CTAs
- AURA chatbot is only conversion element

### Event Tracking
**STATUS: ❌ NOT IMPLEMENTED**
- PostHog analytics script loaded but NO custom events
- No tracking for: WhatsApp click, Call click, Enquiry, AURA interaction, product visits, filter usage

### Progressive Lead Capture
- AURA has auto-detection of email/phone from messages ✅
- No mini-forms or inline capture outside AURA ❌
- No popup forms (good — user doesn't want them) ✅

## 4. AURA CHATBOT

| Feature | Status | Detail |
|---------|--------|--------|
| Progressive lead capture | ✅ PARTIAL | Auto email/phone detection, but no structured 3-step flow |
| Conversion triggers (2-3 msgs) | ✅ EXISTS | Stage detection with high-intent keywords |
| Inline CTA buttons | ✅ EXISTS | WhatsApp, Call, Email, Visit |
| Book consultation CTA | ❌ MISSING | Not in CTA_CONFIG |
| Page context awareness | ❌ MISSING | AuraChatMessage has no page_context field |
| Deferred loading | ❌ MISSING | Loads eagerly in App.js |

## 5. PRODUCT PAGE PERFORMANCE

| Check | Status | Detail |
|-------|--------|--------|
| Duplicate API calls | ❌ RISK | Sequential fetches in ProductDetailPageEnhanced |
| Client-side cache | ❌ MISSING | No caching layer |
| useMemo/useCallback | ✅ PARTIAL | FamilyListingPage uses useMemo, ProductDetail doesn't |
| Lazy load accessories | ❌ MISSING | useEffect loads immediately |
| Lazy load related products | ❌ MISSING | Loads immediately |
| Above-the-fold minimal | ✅ OK | Product hero loads first |

## 6. IMAGE OPTIMIZATION

| Format | Count | Detail |
|--------|-------|--------|
| WebP usage | 0 | ❌ None |
| AVIF usage | 0 | ❌ None |
| `<picture>` | 0 | ❌ None |
| `srcSet`/`sizes` | 0 | ❌ None |
| `loading="lazy"` | 31/98 | ❌ 67 images missing |
| `fetchpriority="high"` | 0 | ❌ None |
| aspect-ratio | 35 | ✅ Partial coverage |

## 7. BACKEND + API PERFORMANCE

| Check | Status | Detail |
|-------|--------|--------|
| GZip middleware | ❌ MISSING | Only Cloudflare frontend has gzip |
| API cache headers | ❌ BAD | `no-store, no-cache` on ALL endpoints |
| asyncio.gather | ✅ DONE | Collection detail uses concurrent queries |
| MongoDB indexes | ✅ DONE | 13 indexes created |
| Payload optimization | ⚠️ PARTIAL | Some responses include full docs |

## 8. SEO STRUCTURE

| Check | Status | Detail |
|-------|--------|--------|
| JSON-LD Product | ✅ EXISTS | In SEO.js component |
| JSON-LD Organization | ✅ EXISTS | In SEO.js component |
| JSON-LD Breadcrumb | ✅ EXISTS | In SEO.js component |
| `<SEO>` usage | ❌ MINIMAL | Only Home page uses it |
| Unique meta titles | ❌ MISSING | Pages don't use Helmet |
| Canonical URLs | ❌ MISSING | Not implemented on pages |
| robots.txt | ✅ EXISTS | |
| sitemap.xml | ✅ EXISTS | |

## 9. RESPONSIVE EDGE CASES
- Mobile nav: ✅ Sheet component
- Collection page mobile: ✅ Responsive grid
- Tablet landscape: ⚠️ NOT TESTED
- Overflow issues: ⚠️ NOT TESTED
- Sticky element overlaps: ❌ Will need testing with new sticky CTA

## PRIORITY IMPLEMENTATION ORDER
1. Fonts (remove @import, preload in HTML) → instant LCP improvement
2. Viewport + iOS fixes (CSS only) → all mobile devices
3. Backend GZip + Cache headers → all API performance
4. Hero image fetchpriority → LCP score
5. Sticky CTA bar → conversion
6. Event tracking → analytics
7. AURA page context + deferred loading → conversion + INP
8. Image lazy loading → bandwidth
9. SEO meta tags across pages → organic traffic
