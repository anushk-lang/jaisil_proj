# 📸 LumiBright Image Enhancement Toolkit

**Created:** March 2026  
**Status:** Ready for production use  
**Location:** `/app/backend/image_enhancement_toolkit.py`

---

## 🎯 Purpose

Professional image processing pipeline for LumiBright product catalog. Handles:
- Extracting product images from PDF catalog
- Upscaling low-resolution images (325x325px → 1300x1300px)
- Multiple enhancement methods (traditional → AI-powered)
- Batch processing for entire product families

---

## 🛠️ Available Methods

### 1. **Enhanced (RECOMMENDED)** ⭐
- **Method:** Lanczos interpolation + multi-pass enhancement
- **Steps:** 4x upscale → sharpening (1.8x) → contrast (1.1x) → unsharp mask
- **Best for:** PDF-extracted product photos (325px sources)
- **Speed:** Fast (~1-2 sec per image)
- **Cost:** Free
- **Quality:** Good (4x improvement over original)

### 2. **Lanczos 4x**
- **Method:** Pure Lanczos interpolation
- **Best for:** Quick upscaling without enhancement
- **Speed:** Very fast (<1 sec per image)
- **Quality:** Basic improvement

### 3. **OpenCV Enhanced**
- **Method:** Lanczos + edge enhancement + denoising
- **Best for:** Technical diagrams, text-heavy images
- **Requires:** `pip install opencv-contrib-python`
- **Quality:** Good for technical content

### 4. **AI Replicate** (Real-ESRGAN)
- **Method:** AI super-resolution via Replicate API
- **Best for:** Maximum quality, removes compression artifacts
- **Requires:** REPLICATE_API_TOKEN (from replicate.com)
- **Cost:** ~$0.0008 per image
- **Speed:** 30-60 seconds per image
- **Quality:** Excellent ⭐⭐⭐

### 5. **AI fal.ai** (ESRGAN)
- **Method:** AI super-resolution via fal.ai
- **Requires:** FAL_KEY (from fal.ai/dashboard/keys)
- **Cost:** ~$0.001 per image
- **Quality:** Excellent ⭐⭐⭐

---

## 📋 Usage Examples

### Extract from PDF and enhance:
```bash
python image_enhancement_toolkit.py \
  --pdf-extract '/tmp/lumibright_catalog.pdf:40:CALLEJON' \
  --output /app/frontend/public/catalog-images/CALLEJON \
  --method enhanced
```

### Process existing high-res images:
```bash
python image_enhancement_toolkit.py \
  --input /tmp/new_product_photos/ \
  --output /app/frontend/public/catalog-images/LAZIO \
  --method enhanced
```

### AI upscaling (requires API key):
```bash
export REPLICATE_API_TOKEN='r8_your_token_here'

python image_enhancement_toolkit.py \
  --input /tmp/callejon_original_1.jpg \
  --output /app/frontend/public/catalog-images/ \
  --method ai_replicate
```

### Batch process entire directory with AI:
```bash
export FAL_KEY='your_fal_key_here'

python image_enhancement_toolkit.py \
  --input /tmp/all_original_photos/ \
  --output /app/frontend/public/catalog-images/ \
  --method ai_fal
```

---

## 🔄 Tomorrow's Workflow (When Better Images Arrive)

When you provide high-resolution product photos:

### Option A: Traditional Enhancement (Fast, Free)
```bash
# 1. Place your images in a folder
mkdir -p /tmp/lumibright_new_photos

# 2. Run enhancement
python /app/backend/image_enhancement_toolkit.py \
  --input /tmp/lumibright_new_photos \
  --output /app/frontend/public/catalog-images/products \
  --method enhanced

# 3. Update database (will create helper script)
python /app/backend/update_product_images.py --family CALLEJON
```

### Option B: AI Enhancement (Best Quality, Requires Credit)
```bash
# 1. Add credit to Replicate ($5 minimum) at:
#    https://replicate.com/account/billing

# 2. Set API token
export REPLICATE_API_TOKEN='r8_your_token'

# 3. Process with AI
python /app/backend/image_enhancement_toolkit.py \
  --input /tmp/lumibright_new_photos \
  --output /app/frontend/public/catalog-images/products \
  --method ai_replicate

# Cost: ~$0.14 for all 44 products (4 images each = 176 images)
```

---

## 📦 Dependencies

Already installed:
- ✅ Pillow (PIL)
- ✅ PyMuPDF (fitz)
- ✅ opencv-contrib-python
- ✅ replicate
- ✅ fal-client

---

## 🎨 Current State

**Products with REAL catalog images (upscaled from PDF):**
- ✅ CALLEJON (4 images, 1300x1300px each)
- ✅ MISENO (3 images, largest is 4384x5988px)
- ⏳ 42 other families pending

**Method used:** Enhanced (Lanczos + multi-pass)
**Source:** PDF catalog (325x325px originals)
**Result:** Significant improvement, web-ready quality

---

## 📞 API Keys Reference

**Replicate:**
- Dashboard: https://replicate.com/account/api-tokens
- Your token: r8_5aypzmAkqafVkBD14XhBHNT3Uw51avF0xMLTW (needs credit)
- Free tier: $10 credit

**fal.ai:**
- Dashboard: https://fal.ai/dashboard/keys  
- Your token: 1e9d443e-efe1-43fa-b783-adb66f772c2a:617aa6672dd5e9cda874c1f4bcee7eb3 (needs credit)

---

## ✅ Ready for Tomorrow

All tools are saved and ready. When you provide better source images:
1. Drop them in a folder
2. Run the toolkit with your preferred method
3. Images will be automatically processed and ready for the database
4. I'll help update the product records

**This toolkit is permanent and reusable for all future image processing needs.**
