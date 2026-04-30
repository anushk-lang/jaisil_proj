# Product Family Enhancement Benchmark Workflow
**Based on:** DUSTIN LA1163 (First Successfully Enhanced Product)  
**Purpose:** Repeatable, systematic playbook for enhancing any product family  
**Created:** 2026-03-16

---

## CRITICAL SUCCESS FACTORS

### ✅ What Made DUSTIN Enhancement Successful

1. **Design Guidelines Referenced** - All UI decisions aligned with `/app/design_guidelines.md`
2. **Visual Component Library** - Used `ColorSwatches.jsx` for rich visual feedback
3. **Configurator Logic** - Implemented auto-sync between dependent options (light_type ↔ CCT)
4. **Professional Descriptions** - Wrote specifier-grade product copy (not generic)
5. **AI Image Strategy** - Used OpenAI DALL-E with detailed prompts showing ACTUAL product in context
6. **Image Serving** - Stored images in `/app/frontend/public/generated-applications/` for correct serving
7. **URL Structure** - Hierarchical SEO URLs: `/collection/family/product`
8. **PDF Generation** - Accurate contact info (`.co.uk`), configuration summary, visual indicators
9. **SKU Generation** - Comprehensive variants with proper naming (LA####.{TYPE}.{CCT}.{FINISH}.{LENGTH})
10. **Testing** - Verified configurator interactions, PDFs, images, and navigation

---

## PHASE-BY-PHASE BENCHMARK WORKFLOW

### Phase 0: Pre-Enhancement Checklist

**Before starting ANY family enhancement:**

- [ ] Read `/app/design_guidelines.md` completely
- [ ] Understand the design tokens (colors, typography, spacing)
- [ ] Review existing enhanced products (DUSTIN LA1163, LAT1101) as examples
- [ ] Check which UI components already exist:
  - `ColorSwatches.jsx` - Visual feedback for CCT, finishes, light types
  - `ProductConfigurator.js` - Main configurator logic with auto-sync
  - `ProductDetailPageEnhanced.js` - Product page template
- [ ] Verify backend PDF generation logic in `server.py`

---

### Phase 1: Database Audit & Cleanup

**Goal:** Clean, deduplicated database with only valid products

**Steps:**

1. **Create audit script** (e.g., `audit_{family}_family.py`)
   ```python
   # Query ALL products with family matching (case-insensitive)
   db.products.find({"family": {"$regex": "^{family}$", "$options": "i"}})
   
   # Check each for:
   - product_id, base_code, name
   - family field (check case variations: "DUSTIN" vs "Dustin")
   - configurator (empty vs populated)
   - sku_count, actual skus array
   - application_images count
   ```

2. **Identify duplicates**
   - Group by `base_code`
   - If multiple entries per base_code:
     - Keep: Entry with configurator OR cleanest name format
     - Delete: SKU-level products (name like "LA####.W.830.SSS.100")
     - Delete: Old system-generated names
     - Delete: Exact duplicates

3. **Execute cleanup** (e.g., `cleanup_{family}_family.py`)
   - Document what's being deleted before execution
   - Verify cleanup with post-execution query

**Artifacts:**
- `audit_{family}_family.py`
- `cleanup_{family}_family.py`
- `{FAMILY}_CLEANUP_ANALYSIS.md`

**Verification:**
- Database query shows correct count
- No case-variation issues remain
- API endpoint `/api/product-catalog?family={FAMILY}` returns correct count

---

### Phase 2: Specification Research

**Goal:** Accurate technical specifications for each unique product

**Steps:**

1. **Extract existing SKU patterns**
   ```python
   # Check existing SKUs for patterns
   for product in family_products:
       for sku in product.get('skus', [])[:5]:
           print(sku.get('sku_code'))
   # Decode: LA####.{TYPE}.{CCT}.{FINISH}.{PARAM}
   ```

2. **Search Excel data files**
   - `/app/lumiarc_erp_items_list.xlsx`
   - Extract: power, CCT, beam angle, dimensions, IP rating, CRI, material

3. **Web research** (if needed)
   - Search for product datasheets
   - Verify specifications

4. **Document findings** (e.g., `{FAMILY}_RESEARCH_SPECS.md`)
   - List each unique product with full specs
   - Define configurator options per product
   - Calculate total SKU count
   - Define SKU generation rules

**Key Specifications Needed:**
- Power/wattage
- Lumen output
- CCT options (3000K, 4000K, RGB, RGBW, TW, etc.)
- Beam angle(s)
- Finish options (SSS=Stainless, WWH=White, WBK=Black, WSG=Silver Grey, etc.)
- Dimensions
- IP rating
- CRI
- Input voltage
- LED lifetime
- Special features (DALI dimming, Philips LEDs, etc.)

**Artifacts:**
- `{FAMILY}_RESEARCH_SPECS.md`

---

### Phase 3: Configurator Enhancement

**Goal:** Generate comprehensive SKU variants with proper structure

**Steps:**

1. **Create enhancement script** (e.g., `enhance_{family}_complete.py`)

2. **For EACH unique product, define:**
   ```python
   PRODUCT_SPECS = {
       "LA####": {
           "product_id": "uuid-from-database",
           "name": "FAMILY LA#### - PRODUCT TYPE",
           "power": "##W",
           "lumen_output": "#### lm",
           "description": """
           [Paragraph 1: Product overview + key technical specs]
           
           [Paragraph 2: Available options + features]
           
           [Paragraph 3: Applications + use cases]
           """,
           "options": {
               "option_1": ["value1", "value2"],
               "option_2": ["value1", "value2"],
               # etc
           },
           "dimensions": "LxWxH",
           "ip_rating": "IP##",
           "cri": "##+"
       }
   }
   ```

3. **Generate SKUs using nested loops:**
   ```python
   for option1 in specs['options']['option_1']:
       for option2 in specs['options']['option_2']:
           # Generate SKU code following family naming convention
           sku_code = f"{base_code}.{type}.{cct_code}.{finish}.{param}"
           
           sku_entry = {
               "sku_code": sku_code,
               "sku": sku_code,
               "variants": {
                   # User-friendly labels
                   "option_1": option1,
                   "option_2": option2
               },
               "specifications": {
                   # Technical specs for this exact variant
               }
           }
           skus.append(sku_entry)
   ```

4. **Build configurator object:**
   ```python
   configurator = {
       "enabled": True,
       "base_code": base_code,
       "order_code_template": "{base}.{type}.{cct}.{finish}.{length}",
       "options": specs['options'],
       "option_labels": {
           # Friendly labels for UI dropdowns
           "light_type": "Light Type",
           "color_temperature": "Color Temperature"
       },
       "option_descriptions": {
           # Help text for each option value
           "RGB": "RGB Color Changing (16.7M Colors)",
           "TW": "Tunable White (2700K-6500K)"
       }
   }
   ```

5. **Write professional descriptions:**
   - Paragraph 1: Product overview + power + key spec
   - Paragraph 2: Available options and configurations
   - Paragraph 3: Ideal applications and use cases
   - Tone: B2B/specifier-grade, technical but accessible
   - Include: operating range, warranty, certifications

6. **Update database:**
   ```python
   update_data = {
       "skus": skus,
       "sku_count": len(skus),
       "configurator": configurator,
       "description": description,
       "power": power,
       # ... all other specs
       "updated_at": datetime.now(timezone.utc)
   }
   
   db.products.update_one(
       {"product_id": product_id},
       {"$set": update_data}
   )
   ```

**Artifacts:**
- `enhance_{family}_complete.py`

**Verification:**
- Database query shows all products have `configurator` object
- `sku_count` matches generated SKU array length
- API returns full configurator options

---

### Phase 4: Frontend Component Enhancement (If Needed)

**Goal:** Ensure UI components support all product options

**DUSTIN Required:**
- Enhanced `ColorSwatches.jsx` to show:
  - Multi-color conic gradients for RGB/RGBW
  - Warm-to-cool gradients for Tunable White
  - Colored swatches for body finishes (including Silver)
  
- Enhanced `ProductConfigurator.js` to:
  - Auto-sync `light_type` with `color_temperature`
  - Show friendly labels (not raw codes)
  - Generate correct order codes
  - Match against available_skus for validation

**Steps:**

1. **Check if new option types need visual representation**
   - DUSTIN had RGB/RGBW/TW → needed special icons/swatches
   - ADLER has standard CCT + dimming → can use existing components

2. **Update `ColorSwatches.jsx` if needed**
   - Add new CCT mappings
   - Add new finish color swatches
   - Add icons for special features (DALI dimming, etc.)

3. **Update `ProductConfigurator.js` if needed**
   - Add auto-sync logic for dependent options
   - Add order code generation logic for new SKU format
   - Ensure friendly labels display

4. **Verify `ProductDetailPageEnhanced.js` supports:**
   - Dynamic product title: `{product.name}` (NOT hardcoded!)
   - Dynamic base code: `{product.base_code}`
   - Application images carousel
   - Breadcrumb with dynamic family
   - PDF download buttons

**Artifacts:**
- Modified component files (if needed)
- Frontend restart if component changes made

**Verification:**
- Product page loads with correct title
- Configurator shows friendly labels
- Order code generates correctly as options change
- Visual feedback works (color swatches, icons)

---

### Phase 5: AI Application Image Generation

**Goal:** Ultra-realistic product images showing actual application context

**DUSTIN Approach (OpenAI DALL-E 3):**

1. **Create generation script** (e.g., `generate_{family}_images_dalle.py`)

2. **Define image scenarios:**
   - 2-3 images per product minimum
   - Show ACTUAL product in realistic setting
   - Use Dubai/UAE premium aesthetic
   - High-end architectural photography style

3. **Prompt structure:**
   ```
   Professional architectural photography of [setting] at [time].
   [SPECIFIC PRODUCT DESCRIPTION - size, shape, color, placement].
   [Lighting effect description].
   [Architecture/design context].
   [Technical details].
   Ultra-realistic, 8K quality, [camera/lens details].
   ```

4. **For DUSTIN specifically:**
   - Emphasized "colorful linear RGB LED strips"
   - Showed 1-meter long fixtures creating multicolor effects
   - Dubai luxury settings (hotel entrance, villa pool)

5. **Save to correct directory:**
   ```python
   output_dir = Path("/app/frontend/public/generated-applications")
   # Save as: {product_id}_{context}.jpg
   ```

6. **Update database with image URLs:**
   ```python
   application_images = [{
       "url": f"/generated-applications/{filename}",
       "context": "Hotel Entrance - RGB LED Pathway",
       "alt": "DUSTIN LA1163 RGB LED installed in ..."
   }]
   
   db.products.update_one(
       {"product_id": product_id},
       {"$set": {"application_images": application_images}}
   )
   ```

**Critical Rules:**
- ✅ Use OpenAI DALL-E 3 OR Gemini Nano Banana (via emergentintegrations)
- ✅ Save to `/app/frontend/public/generated-applications/{family}/`
- ✅ Use URL format: `/generated-applications/{family}/{filename}`
- ✅ Write detailed, specific prompts (not generic)
- ✅ Show ACTUAL product (not generic lights)
- ✅ Update database with correct URLs after generation

**Artifacts:**
- `generate_{family}_images_dalle.py` or `generate_{family}_images.py`
- Image files in `/app/frontend/public/generated-applications/{family}/`
- Database updated with `application_images` array

**Verification:**
- Images physically exist in public directory
- URLs are accessible: `curl -I https://preview-url/generated-applications/{family}/{filename}`
- Database `application_images` field populated
- Product page displays images in carousel

---

### Phase 6: PDF Generation Verification

**Goal:** Ensure datasheets generate correctly with accurate information

**DUSTIN Requirements:**
- ✅ Contact email: `technical@lumibright.co.uk` (NOT .com!)
- ✅ Phone: +971 4 578 9000
- ✅ Website: www.lumibright.co.uk
- ✅ Configuration summary shows user-friendly labels (not codes)
- ✅ Visual indicators: color swatches for finishes, icons for RGB/RGBW/TW
- ✅ Product specifications accurate for selected variant

**Steps:**

1. **Verify backend PDF generation code** (`/app/backend/server.py`)
   - Check `generate_technical_datasheet()` function
   - Verify contact information is correct
   - Check configuration summary rendering logic

2. **Test PDF generation:**
   ```bash
   # General datasheet
   curl -o test_general.pdf "https://preview-url/api/products/{product_id}/general-datasheet"
   
   # Configuration-specific datasheet
   curl -X POST -H "Content-Type: application/json" \
     -d '{"configuration": {"light_type": "RGB", "finish": "SSS", "length": "1000mm"}}' \
     -o test_config.pdf \
     "https://preview-url/api/products/{product_id}/datasheet"
   ```

3. **Manual review of PDFs:**
   - [ ] Contact info correct (`.co.uk`)
   - [ ] Configuration shows friendly labels
   - [ ] Visual indicators present (colors, icons)
   - [ ] Technical specs accurate
   - [ ] Order code matches configurator

**Artifacts:**
- Test PDFs for manual review
- Updated backend code if fixes needed

**Verification:**
- [ ] General datasheet downloads
- [ ] Configuration-specific datasheet downloads
- [ ] All contact info correct
- [ ] Configuration summary readable

---

### Phase 7: Comprehensive Testing

**Goal:** Verify all functionality end-to-end

**Test Cases:**

#### 7.1 Database Verification
```python
# Verify product count
db.products.count_documents({"family": {"$regex": "^{family}$", "$options": "i"}})

# Verify each product has:
- configurator object (non-empty)
- skus array (matches sku_count)
- application_images array
- description (professional copy)
```

#### 7.2 API Testing
```bash
# Family listing
curl "https://preview-url/api/product-catalog?family={FAMILY}"

# Individual product
curl "https://preview-url/api/product-catalog/{base_code}"

# Verify response includes:
- configurator.options (all option types)
- application_images (with correct URLs)
- sku_count matches generated count
```

#### 7.3 Frontend - Family Listing Page
- **URL:** `/collection/{family}`
- **Verify:**
  - [ ] Correct product count displayed
  - [ ] All products show with images
  - [ ] Breadcrumb navigation works
  - [ ] Click on product → correct detail page

#### 7.4 Frontend - Product Detail Pages (Test Each Product)
- **URL:** `/collection/family/{product}`
- **Verify:**
  - [ ] **Product title is CORRECT** (not hardcoded!)
  - [ ] Base code displays correctly
  - [ ] Breadcrumb shows: Home > Products > Collection > Family
  - [ ] Product description displays (professional copy)
  - [ ] Primary product image loads
  - [ ] Application images carousel works
    - [ ] Thumbnails display
    - [ ] Click thumbnail → main image changes
    - [ ] Images actually load (not broken alt text)
  - [ ] Configurator section loads
    - [ ] All option dropdowns populate
    - [ ] Friendly labels (not raw codes)
    - [ ] Visual swatches for CCT/finishes
    - [ ] Auto-sync between dependent options works
    - [ ] Order code generates correctly
    - [ ] "Your Configuration" summary updates
    - [ ] Shows "Total Available Configurations: ##"
  - [ ] PDF download buttons work
    - [ ] "Download Technical Datasheet" (general)
    - [ ] "Generate & Download PDF" (configuration-specific)
  - [ ] Specifications section shows accurate data
  - [ ] No console errors

#### 7.5 Navigation Testing
- [ ] Header menu works (PRODUCTS, COLLECTIONS, etc.)
- [ ] Breadcrumb links are clickable and navigate correctly
- [ ] Family filter chip works on product listing
- [ ] URLs are SEO-friendly: `/collection/family/product` (all lowercase)

**Artifacts:**
- Screenshots of each major page
- Test report documenting all pass/fail items

---

## DETAILED COMPONENT REQUIREMENTS

### ColorSwatches.jsx - Visual Feedback System

**What it must support:**

1. **CCT Swatches:**
   - 2700K → Orange gradient
   - 3000K → Warm yellow gradient
   - 4000K → Neutral beige/white
   - 5000K → Cool light blue
   - 6000K → Cool blue
   - 6500K → Daylight blue

2. **Special Light Modes:**
   - RGB → Conic gradient (Red/Green/Blue sectors)
   - RGBW → Conic gradient (Red/Green/Blue/Warm white sectors)
   - TW (Tunable) → Linear gradient (Orange → Yellow → Blue)

3. **Finish Swatches:**
   - SSS (Stainless Steel) → Metallic silver gradient
   - WWH (White) → Clean white with subtle border
   - WBK (Black) → Dark with light border
   - WSG (Silver Grey) → Grey metallic
   - SLV (Silver) → Bright metallic silver

4. **Rendering:**
   ```jsx
   <CCTSwatch value="RGB" />
   <BodyFinishSwatch value="SSS" />
   ```

**Must match design guidelines:**
- Use defined color tokens
- Clean, minimal design
- Adequate size for touch targets (44×44px minimum)
- Include labels or tooltips

---

### ProductConfigurator.js - Logic Requirements

**Core Functionality:**

1. **Option Management:**
   - Initialize with first option of each type
   - Track selected options in state
   - Update order code on any change

2. **Auto-Sync Logic (CRITICAL):**
   ```javascript
   // Example: When light_type changes, sync color_temperature
   if (optionKey === 'light_type') {
       if (value === 'RGB') {
           newOptions.color_temperature = 'RGB';
       } else if (value === 'RGBW') {
           newOptions.color_temperature = 'RGBW';
       } else if (value === 'TW') {
           newOptions.color_temperature = 'TW';
       } else if (value === 'W') {
           // Keep existing CCT or default to 3000K
           if (!['3000K', '4000K'].includes(prev.color_temperature)) {
               newOptions.color_temperature = '3000K';
           }
       }
   }
   ```

3. **Order Code Generation:**
   ```javascript
   // Follow family-specific format
   // DUSTIN: LA####.{TYPE}.{CCT}.{FINISH}.{LENGTH}
   // - TYPE: W, RGB, RGBW, TW
   // - CCT: 830 (3000K), 840 (4000K), 000 (RGB/RGBW/TW)
   // - FINISH: SSS, WWH, WBK, WSG, SLV
   // - LENGTH: 050 (500mm), 100 (1000mm), 150 (1500mm)
   
   const parts = [baseCode];
   parts.push(selectedOptions.light_type);
   parts.push(cctCode);  // Convert 3000K → 830
   parts.push(selectedOptions.body_finish);
   parts.push(lengthCode);  // Convert 1000mm → 100
   return parts.join('.');
   ```

4. **SKU Validation:**
   - Match generated code against `product.available_skus`
   - Show validation status
   - Display matched SKU details

5. **UI Requirements:**
   - Use `<select>` elements from Shadcn (if available) or native with styling
   - Add `data-testid` attributes for testing
   - Show visual swatches using `ColorSwatches.jsx`
   - Display "Your Configuration" summary
   - Show "Total Available Configurations: ##"
   - Prominent "Generate & Download PDF" button

---

### ProductDetailPageEnhanced.js - Page Template

**CRITICAL Rules:**

1. **NEVER hardcode product-specific data:**
   ```jsx
   // ❌ WRONG:
   <h1>DUSTIN LA1163 - INGROUND LIGHT</h1>
   
   // ✅ CORRECT:
   <h1>{product.name}</h1>
   ```

2. **Dynamic routing:**
   - URL: `/lumiarc/:family/:productId`
   - Extract params: `const { family, productId } = useParams();`
   - API call: `/api/product-catalog/${productId}` (case-insensitive)

3. **Breadcrumb navigation:**
   ```jsx
   <Breadcrumb>
     <BreadcrumbItem>Home</BreadcrumbItem>
     <BreadcrumbItem>Products</BreadcrumbItem>
     <BreadcrumbItem link="/lumiarc">LumiArc</BreadcrumbItem>
     <BreadcrumbItem link="/lumiarc/{family}">{familyName}</BreadcrumbItem>
     <BreadcrumbItem>{product.base_code}</BreadcrumbItem>
   </Breadcrumb>
   ```

4. **Image carousel:**
   - All images: `[product.image, ...product.application_images]`
   - Show thumbnails below main image
   - Click thumbnail → update main image
   - Add `data-testid` for testing

5. **Sections (in order):**
   - Product title + base code + quick specs
   - Image carousel with thumbnails
   - Product description
   - **Configure Your Product** section with ProductConfigurator
   - **Available Configurations** - SKU list/table
   - **Specifications** - detailed tech specs
   - **Certifications & Compliance** - badges
   - **Downloads** - datasheets, IES files

6. **Must follow design guidelines:**
   - Typography: `heading-mixed` for section headers
   - Colors: Use design tokens
   - Spacing: Generous whitespace
   - No universal transitions
   - Brass accent color for CTAs
   - Premium, minimal aesthetic

---

## IMAGE GENERATION BEST PRACTICES

### Using OpenAI DALL-E 3

**DUSTIN Pattern:**
```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = await client.images.generate(
    model="dall-e-3",
    prompt=detailed_prompt,
    size="1792x1024",
    quality="hd",
    n=1
)

# Download from URL
image_url = response.data[0].url
```

**Advantages:**
- Highest quality photorealistic output
- 1792×1024 resolution
- Best for architectural/product photography
- Reliable results

### Using Gemini Nano Banana

**Alternative Pattern:**
```python
from emergentintegrations.llm.chat import LlmChat, UserMessage

chat = LlmChat(
    api_key=os.getenv("EMERGENT_LLM_KEY"),
    session_id=unique_session_id
)

chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(modalities=["image", "text"])

text_response, images = await chat.send_message_multimodal_response(
    UserMessage(text=prompt)
)

# images[0]['data'] is base64 encoded
image_bytes = base64.b64decode(images[0]['data'])
```

**Considerations:**
- Uses Emergent LLM budget
- May hit budget limits with batch generation
- Good quality but may vary

### Prompt Engineering for Product Images

**Structure:**
1. **Opening:** "Professional architectural photography of [setting]"
2. **Product specificity:** "[EXACT product description - size, color, shape, placement]"
3. **Lighting effect:** "creating [specific effect] with [color/pattern] illumination"
4. **Architectural context:** "[Location/building type], [design style], [materials]"
5. **Technical quality:** "Ultra-realistic, 8K quality, shot with [professional camera]"

**Examples:**

**For RGB/Color Changing Products:**
```
Professional architectural photography of a luxury Dubai hotel entrance at night.
Polished marble grand walkway with stunning linear RGB LED inground lights
(1000mm x 36mm sleek strips) creating vibrant rainbow spectrum effects along the pathway.
Modern glass and steel architecture, warm ambient lighting.
Ultra-realistic, 8K quality, Hasselblad H6D camera.
```

**For Standard Flood Lights:**
```
Professional architectural photograph of a large commercial building facade
illuminated by powerful ADLER LA9403 500W flood lights (die-cast aluminum fixtures).
Multiple fixtures mounted at ground level creating dramatic upward light wash.
Cool 6000K color temperature highlighting modern architecture.
Ultra-realistic, shot with Phase One XF camera.
```

**Key Principles:**
- Be specific about product dimensions and appearance
- Describe the exact lighting effect
- Use premium location context (Dubai/UAE aesthetic)
- Include professional photography details
- Show product IN USE (not product shots)

---

## PDF GENERATION REQUIREMENTS

### Contact Information (CRITICAL)

**DUSTIN Standard:**
```python
# In server.py generate_technical_datasheet() function:

# Contact Info
pdf.drawString(50, height - 100, "technical@lumibright.co.uk")  # ✅ .co.uk NOT .com
pdf.drawString(50, height - 120, "+971 4 578 9000")
pdf.drawString(50, height - 140, "www.lumibright.co.uk")
```

### Configuration Summary

**Must include:**
1. **Selected options with friendly labels:**
   ```
   Light Type: RGB Color Changing
   Color Temperature: RGB (16.7M Colors)  [with RGB icon]
   Body Finish: Stainless Steel (SSS)     [with silver swatch]
   Length: 1000mm
   ```

2. **Visual indicators:**
   - RGB/RGBW/TW → Multi-color emoji or icon
   - Finishes → Colored circle showing actual finish color
   - Use ReportLab's drawing capabilities or Unicode symbols

3. **Order code prominently displayed:**
   ```
   Order Code: LA1163.RGB.000.SSS.100
   ```

### PDF Structure

1. **Header:** Company logo + product name
2. **Configuration Summary:** (if configuration-specific PDF)
3. **Product Overview:** Description + key specs
4. **Technical Specifications:** Table format
5. **Dimensions:** Diagram or measurements
6. **Installation Notes:** Key points
7. **Certifications:** CE, RoHS, IP rating, warranty
8. **Footer:** Contact info

---

## URL & ROUTING STRUCTURE

### Hierarchical SEO URLs (DUSTIN Standard)

**Pattern:** `/{collection}/{family}/{product}`

**Examples:**
- `/lumiarc/dustin/la1163`
- `/lumiarc/dustin/lat1101`
- `/lumiarc/adler/la9403`

**Implementation:**

1. **Frontend routing** (`App.js`):
   ```jsx
   <Route path="/:collection/:family/:productId" element={<ProductDetailPageEnhanced />} />
   ```

2. **Product URL utility** (`utils/productUrl.js`):
   ```javascript
   export const getProductUrl = (product) => {
     const collection = (product.collection_slug || 'products').toLowerCase();
     const family = (product.family || 'general').toLowerCase();
     const productId = (product.base_code || product.product_id).toLowerCase();
     
     return `/${collection}/${family}/${productId}`;
   };
   ```

3. **API endpoint:**
   ```python
   @app.get("/api/product-catalog/{product_id}")
   async def get_product(product_id: str):
       # Search by base_code (case-insensitive)
       product = await db.products.find_one({
           "base_code": {"$regex": f"^{product_id}$", "$options": "i"}
       })
   ```

**Critical Rules:**
- ✅ All lowercase in URLs
- ✅ Case-insensitive API lookups
- ✅ Breadcrumbs reflect hierarchy
- ✅ Family listing pages: `/collection/family`

---

## COMMON PITFALLS & SOLUTIONS

### ❌ Pitfall 1: Hardcoded Product Data
**Problem:** Product title hardcoded as "DUSTIN LA1163"  
**Solution:** Always use `{product.name}`, `{product.base_code}`, etc.

### ❌ Pitfall 2: Wrong Image Serving Path
**Problem:** Images saved to `/app/processed_images/` but served through backend `/api/` route  
**Solution:** Always save to `/app/frontend/public/generated-applications/{family}/`  
**URL format:** `/generated-applications/{family}/{filename}`

### ❌ Pitfall 3: Case-Sensitivity in Database
**Problem:** Products with "DUSTIN" vs "Dustin" family not found together  
**Solution:** Always use regex: `{"family": {"$regex": "^dustin$", "$options": "i"}}`

### ❌ Pitfall 4: Missing Auto-Sync in Configurator
**Problem:** Selecting RGB light type but CCT still shows 3000K  
**Solution:** Implement dependent option syncing in `handleOptionChange`

### ❌ Pitfall 5: Generic Product Descriptions
**Problem:** "This is a high-quality inground light..."  
**Solution:** Write specifier-grade copy with actual specs, applications, features

### ❌ Pitfall 6: Insufficient Image Prompts
**Problem:** "A flood light in use"  
**Solution:** Detailed prompts with product dimensions, exact appearance, specific setting, professional camera details

### ❌ Pitfall 7: PDF Contact Info Wrong
**Problem:** Using `.com` instead of `.co.uk`  
**Solution:** Verify backend PDF generation code uses correct domain

### ❌ Pitfall 8: Frontend Not Restarting
**Problem:** Code changes don't appear on site  
**Solution:** `supervisorctl restart frontend` after component modifications

### ❌ Pitfall 9: Rushing Without Design Reference
**Problem:** Creating UI that doesn't match site aesthetic  
**Solution:** Read `/app/design_guidelines.md` BEFORE any UI work

### ❌ Pitfall 10: Not Testing Configurator Interactions
**Problem:** Assuming configurator works without testing option changes  
**Solution:** Use screenshot tool to interact with configurator and verify order codes

---

## CHECKLIST: Product Enhancement Complete

Before marking ANY product as "done", verify ALL of these:

### Database
- [ ] Product has `configurator` object with all option types
- [ ] `skus` array populated with all variants
- [ ] `sku_count` matches array length
- [ ] `application_images` array populated with valid URLs
- [ ] `description` is professional and accurate
- [ ] All technical specs populated (power, CCT, IP rating, etc.)

### API
- [ ] `/api/product-catalog/{base_code}` returns product (case-insensitive)
- [ ] Response includes configurator options
- [ ] Response includes application_images
- [ ] Response includes all specs

### Frontend - Product Page
- [ ] Title shows correct product name (NOT hardcoded)
- [ ] Base code displays correctly
- [ ] Breadcrumb navigation works
- [ ] Primary product image loads
- [ ] Application images load (not broken)
- [ ] Image carousel works (click thumbnails)
- [ ] Configurator renders all options
- [ ] Friendly labels display (not codes)
- [ ] Visual swatches/icons work
- [ ] Auto-sync between dependent options works
- [ ] Order code generates correctly
- [ ] "Your Configuration" summary updates
- [ ] Total configuration count correct

### Frontend - Family Listing
- [ ] `/collection/family` shows correct count
- [ ] All products display with images
- [ ] Click product → correct detail page
- [ ] Breadcrumb works

### PDFs
- [ ] General datasheet downloads
- [ ] Configuration-specific datasheet downloads
- [ ] Contact info correct (`.co.uk`)
- [ ] Configuration summary shows friendly labels
- [ ] Visual indicators present
- [ ] Order code matches configurator

### Navigation
- [ ] Header menu works
- [ ] Breadcrumb links clickable
- [ ] URLs are SEO-friendly lowercase
- [ ] No console errors

---

## WORKFLOW EXECUTION CHECKLIST

When enhancing a new family, follow this sequence:

1. [ ] Read `/app/design_guidelines.md`
2. [ ] Review this benchmark document
3. [ ] Check existing enhanced products as examples
4. [ ] Phase 1: Audit & cleanup database
5. [ ] Phase 2: Research specifications
6. [ ] Phase 3: Generate configurators + SKUs
7. [ ] Phase 4: Update frontend components (if needed)
8. [ ] Phase 5: Generate AI application images
9. [ ] Phase 6: Verify PDF generation
10. [ ] Phase 7: Comprehensive testing (database → API → frontend → PDFs → navigation)
11. [ ] Document completion status
12. [ ] Update `/app/plan.md`

**DO NOT SKIP STEPS. DO NOT RUSH.**

---

**This benchmark is the authoritative reference for ALL future product family enhancements.**
