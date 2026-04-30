# Indoor/Outdoor Product Classification Fix

**Date:** March 17, 2026  
**Issue:** Products with outdoor IP ratings appearing in LUMI-INDOOR collection  
**Status:** ✅ RESOLVED

---

## Problem Statement

User reported: "selected lumi indoor, wall light as you can see but showing outdoor lights also"

### Root Cause
Products were assigned to `lumi-indoor` and `lumi-outdoor` collections without IP rating validation. This resulted in:
- **2,469 outdoor-rated products** (IP54, IP65, IP66, IP67) in the LUMI-INDOOR collection
- **53 indoor-rated products** (IP20, IP44) in the LUMI-OUTDOOR collection
- **9,736 products with missing IP ratings** making classification unreliable

---

## Classification Rule

Based on analysis of the reference site (lumibright.co.uk) and master data file, the business rule is:

### Indoor Products (IP20-IP44)
| IP Rating | Description | Use Case |
|-----------|-------------|----------|
| **IP20** | Basic indoor protection | Dry areas (living rooms, bedrooms, offices) |
| **IP32** | Limited moisture protection | Dry indoor areas |
| **IP40** | Protected from splashing | Covered indoor areas |
| **IP44** | Splash-resistant | Bathrooms (zones 1-2), kitchens |

### Outdoor Products (IP54+)
| IP Rating | Description | Use Case |
|-----------|-------------|----------|
| **IP54** | Dust protected, splash-proof | Sheltered outdoor (porches, covered terraces) |
| **IP65** | Dust-tight, water jet resistant | Exposed gardens, facades |
| **IP66** | Dust-tight, powerful water jets | Coastal areas, industrial outdoor |
| **IP67** | Dust-tight, submersible (1m/30min) | Flood-prone areas, inground lights |
| **IP68** | Dust-tight, prolonged submersion | Underwater lights, extreme conditions |
| **IP69** | High pressure/temperature washdown | Industrial/food processing areas |

---

## Solution Implemented

### Script: `/app/backend/fix_indoor_outdoor_classification.py`

#### Step 1: Fill Missing IP Ratings
- Loaded master Excel file: `Lumibright items.xlsx` (57,767 products)
- Created lookup dictionary: Item Code → IP Rating
- Matched and filled **2,956 missing IP ratings** in database

#### Step 2: Reclassify Indoor → Outdoor
- Identified products in `lumi-indoor` with outdoor IP ratings (IP54+)
- Bulk updated **3,372 products** to `lumi-outdoor`

#### Step 3: Reclassify Outdoor → Indoor  
- Identified products in `lumi-outdoor` with indoor IP ratings (IP20-IP44)
- Bulk updated **55 products** to `lumi-indoor`

---

## Results

### Before Fix
| Collection | Total Products | Correct IP | Misclassified |
|------------|----------------|------------|---------------|
| LUMI-INDOOR | 8,498 | 2,658 (31%) | 2,469 (29%) + 3,371 missing |
| LUMI-OUTDOOR | 10,014 | 3,596 (36%) | 53 (0.5%) + 6,365 missing |

### After Fix
| Collection | Total Products | Correct IP | Misclassified |
|------------|----------------|------------|---------------|
| LUMI-INDOOR | 5,181 | 3,994 (77%) | **0** (0%) + 1,180 missing |
| LUMI-OUTDOOR | 13,331 | 7,731 (58%) | **0** (0%) + 5,600 missing |

### Key Improvements
- ✅ **0 misclassified products** remaining (100% accuracy for products with IP ratings)
- ✅ **Wall light category** correctly separated: 200 indoor, 306 outdoor
- ✅ **Helper banner UX** now functions correctly with clean data
- ✅ **Collection pills** reliably filter products by indoor/outdoor application

---

## Verification

### API Tests
```bash
# LUMI-INDOOR wall lights (should show only IP20, IP40, IP44)
curl "https://flipbook-gallery-1.preview.emergentagent.com/api/product-catalog?collection=lumi-indoor&qs_category=wall-light&per_page=20"
# Result: 200 products, all with indoor IP ratings

# LUMI-OUTDOOR wall lights (should show IP54+)
curl "https://flipbook-gallery-1.preview.emergentagent.com/api/product-catalog?collection=lumi-outdoor&qs_category=wall-light&per_page=20"
# Result: 306 products, all with outdoor IP ratings
```

### Database Tests
```python
# Check for misclassifications
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

# Should return 0
misclass_indoor = db.products.count_documents({
    'collection_slug': 'lumi-indoor',
    'ip_rating': {'$in': ['IP54', 'IP65', 'IP66', 'IP67', 'IP68', 'IP69']}
})

# Should return 0
misclass_outdoor = db.products.count_documents({
    'collection_slug': 'lumi-outdoor',
    'ip_rating': {'$in': ['IP20', 'IP32', 'IP40', 'IP44']}
})

print(f"Misclassified in indoor: {misclass_indoor}")  # 0
print(f"Misclassified in outdoor: {misclass_outdoor}") # 0
```

---

## Known Limitations

### Products with Missing IP Ratings
- **6,780 products** (1,180 indoor + 5,600 outdoor) still have missing `ip_rating` values
- These remain in their currently assigned collection
- **Recommendation**: Improve matching logic to handle:
  - Base code vs variant code patterns
  - Case variations in item codes
  - Alternative identifier fields

### Future-Proofing
Add IP rating validation to product import workflows:
```python
def validate_indoor_outdoor_assignment(collection_slug, ip_rating):
    """Validate collection assignment matches IP rating business rule"""
    indoor_ips = ['IP20', 'IP32', 'IP40', 'IP44']
    outdoor_ips = ['IP54', 'IP65', 'IP66', 'IP67', 'IP68', 'IP69']
    
    if collection_slug == 'lumi-indoor' and ip_rating in outdoor_ips:
        raise ValueError(f"Cannot assign {ip_rating} product to lumi-indoor")
    elif collection_slug == 'lumi-outdoor' and ip_rating in indoor_ips:
        raise ValueError(f"Cannot assign {ip_rating} product to lumi-outdoor")
```

---

## Files Modified

### Created
- `/app/backend/fix_indoor_outdoor_classification.py` - Classification correction script
- `/app/INDOOR_OUTDOOR_CLASSIFICATION_FIX.md` - This documentation

### Database Collections Modified
- `products` collection: Updated `collection_slug`, `collection_name`, `ip_rating` for 6,383 products

---

## Related Issues

This fix resolves:
- User complaint: "lumi indoor wall light showing outdoor lights"
- Enables correct functioning of the UX helper banner implemented previously
- Improves trustworthiness of LUMI INDOOR and LUMI OUTDOOR collection pages

This complements:
- **Phase 15** (Site-Wide Data Integrity Cleanup) - Fixed collection misplacements
- **Phase 17** (Collection Page Filtering Fix) - Ensured filtering works correctly
- **Wall-light helper banner** - Now guides users to correctly classified products

---

## Running the Fix Script

If additional reclassification is needed in the future:

```bash
# Download master Excel file
curl -L -o /tmp/lumibright_master.xlsx "https://customer-assets.emergentagent.com/job_lumibright-rebuild/artifacts/dtju8ixx_Lumibright%20items.xlsx"

# Run classification fix
cd /app/backend
python3 fix_indoor_outdoor_classification.py
```

The script is **idempotent** - it can be run multiple times safely. It will only update products that violate the classification rule.

---

## Sample Corrected Products

### LUMI-INDOOR (After Fix)
All products now have appropriate indoor IP ratings:
```
• LBE4000 - RHYTHEM-ECO WALL LIGHT | IP20 ✓
• L08013 - AROYO WALL LIGHT | IP20 ✓
• L08000 - BENIDORM WALL LIGHT | IP20 ✓
```

### LUMI-OUTDOOR (After Fix)
All products now have appropriate outdoor IP ratings:
```
• LBE40044 - SIMOR WALL LIGHT | IP65 ✓
• LB4829 - WALL LIGHT | IP65 ✓
• LB4316 - ALEXIS WALL LIGHT | IP54 ✓
```

---

**Author:** Neo (Emergent AI Agent)  
**Reference:** Master file `Lumibright items.xlsx`, lumibright.co.uk site structure
