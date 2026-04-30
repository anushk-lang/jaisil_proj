## Brand Logo Audit & Fixes

### Issue 1: Collections showing multiple images instead of single
- **Location:** `/products` page
- **Current:** Shows 4 images in 2x2 grid per collection
- **Required:** Show 1 single representative image per collection
- **Status:** Need to check actual API data

### Issue 2: Brand logo not following LUMI(thin) + BRIGHT(thick) pattern

#### Files requiring fixes:

1. **/app/frontend/src/components/PublicLayout.js** (Line 227)
   - Footer copyright: "Lumibright" → should use dual-weight
   
2. **/app/frontend/src/pages/Login.js** (Lines 56, 80)
   - Line 56: `LUMIBRIGHT` in hero heading
   - Line 80: `LUMIBRIGHT` in card heading
   - Should use dual-weight styling
   
3. **/app/frontend/src/pages/public/Home.js** (Line 260)
   - Text content: "LUMIBRIGHT" → should use dual-weight
   
4. **/app/frontend/src/pages/public/Contact.js** (Lines 41, 267)
   - Company name in contact details
   
5. **/app/frontend/src/pages/public/Company.js** (Lines 87, 130)
   - Heading and body text mentions
   
6. **/app/frontend/src/pages/public/ProductsLanding.js** (Line 33)
   - "LUMIBRIGHT Product Families" text

7. **/app/frontend/src/components/AdminShell.js** (Line 51)
   - Sidebar heading

#### Chat components (lower priority - internal text):
- AuraChatEnhanced.js
- AuraChatFinal.js
- AuraChat.js

### Design Pattern to Apply:
```jsx
// Instead of plain text:
LUMIBRIGHT

// Use:
<span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span>

// Or create a component for reusability
```
