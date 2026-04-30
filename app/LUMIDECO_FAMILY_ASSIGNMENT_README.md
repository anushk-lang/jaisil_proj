# LUMI-DECO Family Assignment - Team Review Required

## 📋 Overview

**File:** `/app/LUMIDECO_MISSING_FAMILIES.xlsx`  
**Products to review:** 1,620  
**Collection:** LUMI-DECO  
**Issue:** These products have SKU-level codes (e.g., `LD124710F.10.002`) without family/series assignments

---

## 📊 Breakdown by Category

| Category | Count | % of Total |
|----------|-------|------------|
| **SUSPENDED LAMP** | 1,195 | 73.8% |
| **WALL LIGHT** | 189 | 11.7% |
| **CEILING LIGHT** | 93 | 5.7% |
| **FLOOR LAMP** | 55 | 3.4% |
| **TABLE LAMP** | 42 | 2.6% |
| **PENDANT LIGHT** | 24 | 1.5% |
| **PICTURE LIGHT** | 20 | 1.2% |
| **WALL Lamp** | 2 | 0.1% |

---

## 📝 How to Complete the File

### Steps for Your Team

1. **Open the Excel file:** `/app/LUMIDECO_MISSING_FAMILIES.xlsx`

2. **Review by category:**
   - Use the individual category sheets (e.g., "SUSPENDED LAMP", "WALL LIGHT") for easier review
   - Or use the "All Products" sheet to see everything

3. **Fill in families:**
   - Column **"Suggested Family"** - Enter the correct series/family name
   - Use the existing Excel (`lumideco_products.xlsx`) as a reference if needed
   - Example: If product `LD124710F.10.002` belongs to the "SERENA" series, enter "SERENA"

4. **Add notes (optional):**
   - Column **"Notes"** - Add any comments (e.g., "Discontinued", "Verify with warehouse", "Legacy product")

5. **Return the completed file:**
   - Save the file with families filled in
   - Return it to the same location or email it to the development team

6. **Import:**
   - Run `/app/backend/import_lumideco_families.py` to import the families back into the database

---

## 💡 Tips for Faster Review

### Pattern Recognition
Many SKU codes follow patterns that can help identify families:
- **LBP5001.xxx** → Likely same family (PENDANT series 5001)
- **LD1247xx.xxx** → Likely same family (DECO series 1247)

### Use Image URLs
- Each row has an "Image URL" column
- Open the URLs in browser to see the actual product
- This helps identify the series/family visually

### Reference Data
We already matched **535 products** from the original Excel. You can use those as examples:
- SERENA: 110 products
- CESTA: 56 products
- LUNE: 40 products
- etc.

---

## 🎯 Expected Outcome

**After import:**
- LUMI-DECO family coverage will improve from **54.9%** to potentially **90%+**
- Products will be properly browsable by family on the website
- Better organization for specifiers and customers

---

## 🔧 Technical Details (For Reference)

### Current LUMI-DECO Stats
- Total products: 3,250
- With family: 1,630 (50.2%)
- **Without family: 1,620 (49.8%)** ← These products in the Excel

### Columns in Excel
1. **Item Code / Name** - Product identifier (usually SKU code)
2. **Product ID** - Database UUID (don't modify)
3. **Base Code** - Product base code
4. **Category** - Product category (SUSPENDED LAMP, etc.)
5. **Product Type** - Type classification
6. **Power** - Wattage/power specs
7. **CCT** - Color temperature
8. **Finish** - Product finish/color
9. **Mounting Type** - How product is mounted
10. **Image URL** - Product image for visual reference
11. **Suggested Family** - **← FILL THIS COLUMN**
12. **Notes** - Optional notes

---

## ⚡ Quick Import Instructions

Once your team completes the file:

```bash
# Preview the import (dry run)
cd /app/backend
python import_lumideco_families.py

# Review the preview output, then execute
# Edit the script: set DRY_RUN = False
python import_lumideco_families.py
```

---

**File Location:** `/app/LUMIDECO_MISSING_FAMILIES.xlsx`  
**File Size:** 249 KB  
**Created:** March 17, 2026
