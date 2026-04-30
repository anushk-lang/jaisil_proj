# COLLECTION CARD IMAGES - AI GENERATION SPECIFICATION

## CRITICAL REQUIREMENTS

### Consistency Across ALL Images
- **Same Background**: Pure white gradient (white to light gray, top to bottom)
- **Same Lighting**: Studio lighting, soft shadows, dramatic but clean
- **Same Angle**: 45-degree angle view from front-right
- **Same Style**: Award-winning product photography, architectural, professional
- **Same Dimensions**: 1200x800px (3:2 ratio)
- **Same Quality**: Ultra high resolution, sharp focus, professional grade

### Individual Products (12 Total)

#### 1. LUMI INDOOR
- **Product**: Modern LED recessed downlight / ceiling spotlight
- **Color**: Matte white or aluminum finish
- **Style**: Minimalist, architectural, circular design
- **Key Feature**: Show the lens/reflector clearly

#### 2. LUMI OUTDOOR
- **Product**: Outdoor wall-mounted LED fixture / architectural uplight
- **Color**: Dark gray or black, weather-resistant finish
- **Style**: Robust, modern, IP65 rated look
- **Key Feature**: Visible mounting plate and protective housing

#### 3. LUMI PRO
- **Product**: Professional track spotlight / adjustable LED spot
- **Color**: Matte black or white professional finish
- **Style**: High-end commercial, precise optics visible
- **Key Feature**: Adjustable head, beam control rings

#### 4. LUMI RETRO
- **Product**: Vintage-style LED retrofit module / compact light engine
- **Color**: Metallic finish with modern LED board visible
- **Style**: Blend of retro housing with modern LED technology
- **Key Feature**: Compact retrofit design

#### 5. LUMI FLEX
- **Product**: Coiled LED strip / neon flex in neat circular coil
- **Color**: Warm white glow emanating from flexible strip
- **Style**: Technical yet elegant, showing flexibility
- **Key Feature**: Visible LED dots or neon flex tube, clean coil

#### 6. LUMI TRONIX
- **Product**: LED driver / power supply module
- **Color**: Black or silver electronic housing
- **Style**: Professional electronic component, clean design
- **Key Feature**: Input/output wiring visible, rating label

#### 7. LUMI DECO
- **Product**: Decorative pendant light / artistic LED fixture
- **Color**: Contemporary finish (gold, copper, or matte black)
- **Style**: Sculptural, design-focused, residential
- **Key Feature**: Distinctive decorative form

#### 8. LUMI ARC
- **Product**: Linear LED profile / architectural accent light
- **Color**: Anodized aluminum or white powder coat
- **Style**: Clean lines, architectural integration
- **Key Feature**: Linear form, end caps visible

#### 9. LUMI SYS
- **Product**: Smart control panel / DALI dimming controller
- **Color**: White with minimal interface display
- **Style**: Tech-forward, clean interface design
- **Key Feature**: Control buttons or touchscreen visible

#### 10. LUMI VILLE
- **Product**: Street light pole head / urban lighting fixture
- **Color**: Industrial gray or black
- **Style**: Municipal grade, robust outdoor design
- **Key Feature**: Mounting arm and protective housing

#### 11. LUMI BRICK
- **Product**: Ground recessed light / inground uplight
- **Color**: Stainless steel bezel with tempered glass
- **Style**: Heavy-duty, flush-mount design
- **Key Feature**: Protective grate or thick glass lens

#### 12. LUMI SOLAR
- **Product**: Solar LED fixture with integrated panel
- **Color**: Black solar panel with white/gray housing
- **Style**: Eco-tech, modern sustainable design
- **Key Feature**: Visible solar cells and compact LED module

## AI GENERATION PROMPTS (Use with DALL-E, Midjourney, or Stable Diffusion)

### Base Prompt Template:
```
Award-winning professional product photography of a [PRODUCT], 
studio lighting setup with soft shadows on pure white gradient background, 
45-degree angle from front-right, ultra high resolution 8K, 
architectural magazine quality, dramatic yet clean, 
sharp focus on product details, minimalist composition, 
commercial product shoot style, professional grade
```

### Example for LUMI INDOOR:
```
Award-winning professional product photography of a modern LED recessed downlight,
matte white circular design with visible lens and reflector,
studio lighting setup with soft shadows on pure white gradient background,
45-degree angle from front-right, ultra high resolution 8K,
architectural magazine quality, dramatic yet clean,
sharp focus on product details, minimalist composition
```

## EXPORT SPECIFICATIONS
- Format: PNG or high-quality JPG (95% quality)
- Size: 1200x800px
- Color Profile: sRGB
- File naming: `collection-[slug].png` (e.g., `collection-lumi-indoor.png`)

## DELIVERY
Once generated, save images to:
`/app/frontend/public/images/collections/ai-generated/`

Update ProductsLandingPage.js to use local paths:
```javascript
const collectionImages = {
  'lumi-indoor': '/images/collections/ai-generated/collection-lumi-indoor.png',
  // ... etc
};
```
