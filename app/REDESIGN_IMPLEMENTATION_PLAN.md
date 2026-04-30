## Product Detail Page Redesign Implementation Summary

Based on `/app/design_guidelines.md` - Professional Architectural Lighting Product Page

### Key Changes to Implement:

#### 1. **Typography Hierarchy** (CRITICAL - fixes "too big" issue)
- Product Title: **36px max** (down from 60px) → `text-2xl sm:text-3xl lg:text-4xl`
- Family Kicker: **12px** uppercase → `text-xs tracking-wider text-muted-foreground`
- Section Headings: **18-20px** → `text-lg sm:text-xl`
- SKU Code: **12-14px mono** → `font-mono text-xs sm:text-sm`

#### 2. **Image Gallery Sizing** (fixes "images too big")
- Desktop Main Image: **max-height 520px** (constrained)
- Mobile Main Image: **max-height 360px**
- Thumbnails: **64-72px square**
- Aspect Ratio: 4:3 or 1:1 depending on product
- Stage: Neutral `bg-muted` background

#### 3. **Layout Structure** (fixes "layout too big")
```
Max Container Width: 1200px (2xl: 1320px)
Desktop Grid: 12 columns
  - Left (7 cols): Image Gallery
  - Right (5 cols): Quick Specs + Actions (sticky)

Spacing:
  - Page padding: px-4 sm:px-6 lg:px-8
  - Section gaps: space-y-8 lg:space-y-10
  - Card padding: p-4 sm:p-5
```

#### 4. **Quick Specs "Bento Grid"** (NEW - speed to insight <3s)
2-column grid of spec tiles:
- Tile: `rounded-md border bg-card p-3.5 sm:p-4`
- Value: Large, bold (`text-base sm:text-lg`)
- Label: Small, muted (`text-xs text-muted-foreground`)
- Specs: CCT, CRI, Beam, IP, Finish, Dimensions

#### 5. **SKU Table Enhancements** (scanability for 50+ rows)
- **Sticky header**
- **Toolbar:** Search + Filter chips + Sort dropdown
- **Zebra striping:** Subtle `bg-muted/40`
- **ScrollArea:** Max height 600px with virtualization-ready
- **Hover:** Accent outline + bg-muted
- **Swatches:** Small, subtle (not oversized)
  - CCT: 10px × 3px gradient pill
  - Finish: 12px circle
  - Beam: Tiny icon + label

#### 6. **Actions & CTAs**
Primary: "Download Datasheet" - `bg-foreground text-background`
Secondary: "Configure" - `bg-secondary border`
Tertiary: "Request Quote" - `bg-transparent border`

#### 7. **Responsive Behavior**
- **Desktop:** Side-by-side gallery + specs
- **Tablet:** Stacked, specs full-width
- **Mobile:** Single column + sticky bottom action bar

#### 8. **Color Usage** (fixes gradient overuse)
- Black (#0A0A0A) + Yellow accent (#FFDA00) used sparingly (<12% area)
- No gradients on tables/cards
- Subtle page header gradient only (<15% viewport height)
- Focus on borders over shadows

#### 9. **Data-testid Requirements**
Every interactive element + critical info field must have:
- `data-testid="product-name"`
- `data-testid="product-sku"`
- `data-testid="download-datasheet-button"`
- `data-testid="sku-table-row-{index}"`
- etc.

### Implementation Priority:

**Phase 1: Layout & Typography (Critical)**
1. Fix product title size (60px → 36px max)
2. Constrain image gallery height (520px desktop, 360px mobile)
3. Implement max-width container (1200px)
4. Add proper spacing system

**Phase 2: Quick Specs Bento Grid (High Impact)**
1. Create 2-column spec tile grid
2. Extract CCT, CRI, Beam, IP, Finish, Dimensions to prominent tiles
3. Add icons from lucide-react

**Phase 3: SKU Table Polish (Scanability)**
1. Add sticky table header
2. Implement toolbar (search + filters)
3. Add zebra striping
4. Wrap in ScrollArea with max-height 600px
5. Subtle hover states

**Phase 4: Actions & CTAs**
1. Reorganize button hierarchy
2. Add proper styling per design tokens
3. Implement micro-interactions (no transition:all)

### Files to Modify:
1. `/app/frontend/src/pages/public/ProductDetailPageEnhanced.js` - Main layout
2. `/app/frontend/src/components/ProductSKUList.js` - Table enhancements
3. CSS adjustments - Typography scales, spacing

### Existing Components to Preserve:
✅ ProductConfigurator.js - Working
✅ ColorSwatches.jsx - Working (just resize)
✅ ProductSKUList.js - Working (enhance with filters/search)

### Testing After Implementation:
- Desktop (1920px, 1440px, 1200px)
- Tablet (768px)
- Mobile (390px)
- Dark mode parity
- All data-testids present
- Keyboard navigation
- 50+ SKU performance