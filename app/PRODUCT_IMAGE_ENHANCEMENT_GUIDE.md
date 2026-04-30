# Product Image Enhancement & AI Application Images

## Overview
This document details the site-wide image standardization system for LumiBright product catalog, including product image treatment and AI-generated application context images.

## 1. Product Image Treatment (Site-Wide Standard)

### Visual Standards
All product images across the site follow these standards for consistency:

#### Container
- **Background**: Pure white (`bg-white`)
- **Padding**: Generous 64px (`p-16`) for premium feel
- **Border**: 2px solid with brand accent
- **Shadow**: Large elevation shadow (`shadow-lg`)
- **Min Height**: 600px to maintain consistent aspect ratios

#### Image Filters (Applied via CSS)
```css
filter: contrast(1.10) saturate(1.08) brightness(1.03) drop-shadow(0 10px 30px rgba(0,0,0,0.15));
image-rendering: -webkit-optimize-contrast;
```

**Filter Breakdown:**
- `contrast(1.10)` - Increases definition and edge clarity
- `saturate(1.08)` - Makes colors more vibrant without oversaturation
- `brightness(1.03)` - Slight lift for cleaner whites
- `drop-shadow(...)` - Adds depth and premium feel
- `image-rendering` - Optimizes contrast for sharper appearance

#### Responsive Sizing
- **Max Width**: 100% of container
- **Max Height**: 520px for main view, 480px for thumbnails
- **Object Fit**: `contain` to preserve aspect ratio without cropping

### Brand Logo Removal
Product images should ideally contain ONLY the product itself without:
- Brand logos or watermarks
- Marketing text overlays
- Colored backgrounds

**Current Limitation**: The existing product images from `erp.ihgind.com` include LUMIBRIGHT branding. Future product images should be provided as clean cutouts.

**Recommended Solution**:
1. Source product images without watermarks from ERP system
2. Or use AI background removal tools to isolate products
3. Store cleaned images with `-clean` suffix in image URLs

### Thumbnail Treatment
- **Size**: 96px × 96px (`w-24 h-24`)
- **Padding**: 12px (`p-3`)
- **Background**: Pure white
- **Border**: 2px, accent color when active
- **Ring Effect**: 2px ring with 20% opacity when selected
- **Hover State**: Border color transition + subtle shadow

---

## 2. AI-Generated Application Images

### Purpose
Generate photorealistic images showing lighting products installed in high-end hospitality and luxury residential contexts to help architects and designers visualize the products in real-world applications.

### Technology Stack
- **Model**: Google Gemini Nano Banana 2
- **Library**: `emergentintegrations` (version 0.1.0)
- **Endpoint**: Imagen 3 via Gemini API

### API Configuration

#### Required Environment Variable
```bash
GOOGLE_API_KEY=your_google_api_key_here
```

#### Installation
```bash
pip install emergentintegrations --extra-index-url https://d33sy5i8bnduwe.cloudfront.net/simple/
```

### Implementation

#### Script Location
`/app/backend/generate_product_application_images.py`

#### Usage
```bash
# Generate for single product
python3 generate_product_application_images.py

# The script will:
# 1. Fetch product details from MongoDB
# 2. Determine appropriate scenarios based on product category
# 3. Generate 2 application images using Nano Banana
# 4. Save images to /app/frontend/public/generated-applications/
# 5. Update product record with application_images array
```

### Scenario Generation Logic

The script intelligently selects scenarios based on product category:

#### Inground Lights
1. **High-End Hospitality**: Ultra-luxury Dubai hotel entrance with polished marble pathway, palm trees, and dramatic uplighting
2. **Luxury Residence**: Exclusive villa terrace with infinity pool, travertine decking, ambient pathway lighting

#### Pendant Lights
1. **High-End Hospitality**: Dubai hotel lobby with double-height ceiling, suspended lights over marble reception
2. **Luxury Residence**: Penthouse dining room with marina skyline views, elegant dining table illumination

#### Wall Lights
1. **High-End Hospitality**: Boutique hotel corridor with contemporary design and sophisticated ambient lighting
2. **Luxury Residence**: Villa master bedroom with floor-to-ceiling windows and elegant wall-mounted fixtures

#### Downlights / Ceiling Lights
1. **High-End Hospitality**: Hotel restaurant with recessed downlights creating layered ambient lighting
2. **Luxury Residence**: Penthouse living room with ceiling fixtures providing sophisticated illumination

### Prompt Engineering Best Practices

#### Key Elements for Quality Results
1. **Setting Specificity**: "Ultra-luxury Dubai hotel entrance" vs generic "hotel entrance"
2. **Product Integration**: Include family name and specific light type in the scene description
3. **Lighting Quality**: Specify time of day (dusk, twilight) and lighting effects (warm glow, uplighting, ambient)
4. **Material Details**: Reference specific materials (travertine, marble, glass facade)
5. **Quality Indicators**: "Photorealistic architectural photography", "8K quality", "magazine quality"
6. **Product Scale**: Emphasize realistic proportions and professional installation

#### Example Prompt
```
Ultra-luxury Dubai hotel entrance at dusk with modern architecture. 
Premium DUSTIN inground LED lights illuminating a polished marble 
pathway with warm amber glow. Sleek contemporary design with glass 
facade, palm trees, and sophisticated outdoor lighting. The inground 
lights create dramatic uplighting effects along the walkway. 
Photorealistic architectural photography, 8K quality, professional 
lighting design showcase.
```

### Image Storage

#### Directory Structure
```
/app/frontend/public/generated-applications/
  └── {product_uuid}_{scenario_filename}.jpg
```

#### Database Schema
Products are updated with an `application_images` array:
```json
{
  "application_images": [
    {
      "url": "/generated-applications/uuid_hospitality.jpg",
      "context": "High-End Hospitality - Hotel Entrance",
      "alt": "Product name in luxury hotel entrance pathway"
    },
    {
      "url": "/generated-applications/uuid_residential.jpg",
      "context": "Luxury Residence - Villa Terrace",
      "alt": "Product name in exclusive villa outdoor terrace"
    }
  ]
}
```

### Frontend Display

#### Main Application Image
- **Aspect Ratio**: 16:10 for cinematic feel
- **Size**: Full width of left column
- **Hover Effect**: Subtle scale (1.05) on hover
- **Overlay**: Gradient overlay with context label

#### Thumbnail Grid
- **Layout**: Horizontal flex grid below main image
- **Aspect Ratio**: 16:9 for each thumbnail
- **Active State**: Accent border + shadow
- **Context Display**: Gradient overlay with project type label

### API Quota Management

**Current Status**: The provided Google API key has exceeded quota during initial testing.

**Solutions**:
1. **Wait for Quota Reset**: Google APIs typically reset daily
2. **Enable Billing**: Add payment method to Google Cloud project
3. **Use Placeholder Images**: High-quality Unsplash images matching application contexts (current implementation)
4. **Batch Generation**: Generate images overnight for all products to optimize quota usage

**Cost Estimation**:
- Nano Banana pricing: ~$0.04 per image
- For 520 families × 2 images = 1,040 images = ~$42
- For all 3,000+ products × 2 images = 6,000+ images = ~$240

---

## 3. Typography & Layout Standards

### Heading-Mixed Pattern
Applied consistently across all product detail pages:

```jsx
<h1 className="heading-mixed">
  <span className="thin">DUSTIN</span>{' '}
  <span className="bold">LA1163</span>{' '}
  <span className="thin">-</span>{' '}
  <span className="bold">INGROUND</span>{' '}
  <span className="thin">LIGHT</span>
</h1>
```

**Pattern**: Alternate thin and bold weights for visual rhythm and hierarchy.

### Section Headings
```jsx
<h3 className="heading-mixed">
  <span className="thin">APPLICATION</span> <span className="bold">SHOWCASE</span>
</h3>
```

### Component Consistency
- **Kickers**: Tiny uppercase tracking-wide text above headings
- **Base Code**: Monospace font in muted background badge
- **Labels**: Small uppercase tracking-wide for metadata
- **Body**: Regular weight, generous line-height (1.6-1.8)

---

## 4. Implementation Checklist

### For Each Product Detail Page

- [ ] Remove/filter brand logo images from image array
- [ ] Apply white background with generous padding (p-16)
- [ ] Apply standard image enhancement filters
- [ ] Use heading-mixed typography for all major headings
- [ ] Include zoom functionality for main product image
- [ ] Display application images in dedicated showcase section
- [ ] Ensure responsive layout (2-column desktop, stacked mobile)
- [ ] Add proper data-testid attributes for testing
- [ ] Include breadcrumb navigation with product hierarchy
- [ ] Display quick specs in scannable tile grid
- [ ] Provide tabbed interface for detailed specifications

### Files Modified for DUSTIN LA1163 Implementation
- `/app/frontend/src/pages/public/ProductDetailPageEnhanced.js` - New enhanced detail page component
- `/app/frontend/src/App.js` - Routing updated to use enhanced page
- `/app/backend/generate_product_application_images.py` - AI image generation script
- `/app/backend/.env` - Google API key added (GOOGLE_API_KEY)

---

## 5. Future Enhancements

### Automated Image Processing Pipeline
1. **Batch Process Existing Images**: Remove watermarks using AI image editing tools
2. **ERP Integration**: Fetch clean product images directly from source
3. **CDN Optimization**: Serve enhanced images via CDN with automatic format conversion (WebP, AVIF)
4. **Lazy Loading**: Implement progressive image loading for performance

### Advanced Application Images
1. **Product Variations**: Generate different lighting scenarios (day/night, on/off states)
2. **Interactive 360° Views**: Allow users to rotate products in 3D
3. **AR Preview**: Enable augmented reality preview in customer's space
4. **Comparison Mode**: Side-by-side application comparisons for different products

### Quality Assurance
1. **Image Validation**: Automated checks for minimum resolution, aspect ratio, and clarity
2. **Accessibility**: Alt text generation for all images
3. **Performance Monitoring**: Track image load times and optimize compression

---

## Testing Verification

✅ **Completed for DUSTIN LA1163:**
- Product image displayed with enhanced filters and generous padding
- White background extends edge-to-edge in image card
- Heading-mixed typography applied consistently
- Application showcase section with 2 Dubai luxury context images
- Thumbnail navigation working with active state indicators
- Fullscreen zoom modal with enhanced image treatment
- Responsive layout verified
- Console logs clean (zero errors)

**Next Steps**: Apply this enhanced treatment to all product detail pages site-wide once validated by user.
