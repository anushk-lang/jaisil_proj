# LumiBright Product Database Architecture
## Comprehensive Multi-Taxonomy System with Configurator Support

---

## 🎯 Core Concept

**2000+ products, accessible through MULTIPLE independent navigation paths:**

```
Same Product Example: "GRAIN Spot Light 10W Recessed Black"
├─ Mounting: Ceiling Recessed
├─ Collection: LUMI INDOOR
├─ Application: Retail, Hospitality, Office
├─ Family: GRAIN
└─ Product Type: Complete Luminaire (needs external driver)
```

---

## 📊 Product Taxonomies

### 1. MOUNTING TYPES (Primary Navigation)

#### **Indoor Mounting:**
- **Ceiling Recessed** (flush installations)
- **Ceiling Surface** (surface-mounted)
- **Ceiling Semi-Recessed** (trimless/trim options)
- **Track Mounted** (3-phase track systems)
- **Wall Recessed** (embedded in walls)
- **Wall Surface** (wall sconces, uplighters)
- **Suspended** (pendant, cable, rod-suspended)

#### **Outdoor Mounting:**
- **Buried / In-Ground** (flush with landscape, uplighting)
- **Bollard** (ground-level path lighting)
- **Pole Mounted** (street/area lighting)
- **Wall Mounted Outdoor** (facade, security)
- **Surface Mounted Outdoor** (deck, step lights)

#### **Specialized Mounting:**
- **Floor Recessed** (walkable, driveway lights)
- **Profile Systems** (linear track systems: recessed, surface, suspended)
- **Free Standing** (table, floor lamps)

**Total: ~15 mounting type options**

---

### 2. COLLECTIONS (Brand Lines)

User specified 13 collections:
1. LUMI INDOOR
2. LUMI OUTDOOR
3. LUMI PRO
4. LUMI FLEX
5. LUMI TRONIX
6. + 8 more collections (to be defined)

---

### 3. APPLICATIONS / SECTORS

- **Retail** (shops, showrooms, displays)
- **Hospitality** (hotels, restaurants, bars)
- **Office** (corporate, coworking)
- **Residential** (homes, apartments)
- **Healthcare** (hospitals, clinics)
- **Education** (schools, universities)
- **Urban** (street, public spaces, facades)
- **Yacht** (marine, boat lighting)
- **Industrial** (warehouses, factories)

**Total: 9 application categories**

---

### 4. PRODUCT FAMILIES

Examples from research:
- TUBE
- CRANE
- GRAIN
- BENEATH
- AGNI
- MILIAN
- OVEGA
- WIPPER
- etc. (50+ families possible)

---

## 🏗️ Database Schema

### Collection: `products`

```javascript
{
  // === IDENTITY ===
  "product_id": "uuid",  // Primary key
  "sku": "GRAIN-SPT-REC-10W-BLK-3K",  // Unique SKU
  "name": "GRAIN Spot Light Recessed 10W Black 3000K",
  "slug": "grain-spot-light-recessed-10w-black-3000k",
  
  // === TAXONOMY TAGS (Multi-dimensional Navigation) ===
  "mounting_types": [
    "Ceiling Recessed",
    "Track Mounted"  // Same product can support multiple mounting
  ],
  "collection_slug": "lumi-indoor",
  "applications": ["Retail", "Hospitality", "Office"],
  "family": "GRAIN",
  
  // === PRODUCT TYPE & CONFIGURATOR LOGIC ===
  "product_type": "complete_luminaire" | "led_strip" | "neon_flex" | "profile" | "driver" | "accessory",
  "is_configurable": true,  // Needs configurator
  "requires_components": {
    "driver": true,  // Needs external driver
    "profile": false,
    "accessories": ["mounting_kit", "diffuser"]
  },
  "compatible_with": {
    // Product dependencies for configurator
    "drivers": ["DRV-24V-60W-DALI", "DRV-24V-100W-DMX"],
    "profiles": [],  // Not applicable for complete luminaire
    "accessories": ["MK-CEILING-REC-001", "DIFF-OPAL-GRAIN"]
  },
  
  // === TECHNICAL SPECIFICATIONS ===
  "specifications": {
    // Electrical
    "voltage": "230V AC / 24V DC",
    "power": "10W",
    "power_factor": ">0.95",
    "driver_included": false,  // CRITICAL: indicates if driver is built-in
    "driver_type": "external_constant_voltage",  // CV / CC / integrated
    "dimming": ["DALI", "0-10V", "Phase Cut"],
    
    // Optical
    "lumens": 850,
    "cri": "90",
    "cct_options": ["2700K", "3000K", "4000K"],
    "beam_angles": [25, 40],
    "color_rendering": "CRI>90, R9>50",
    "optics": "Narrow Spot",
    
    // Physical
    "dimensions": "Ø85mm x H120mm",
    "cutout": "Ø75mm",
    "weight": "0.35kg",
    "material": "Aluminum die-cast",
    "finish": "Powder-coated",
    
    // Protection
    "ip_rating": "IP44",
    "ik_rating": "IK07",
    "protection_class": "Class II",
    
    // Thermal
    "operating_temp": "-20°C to +40°C",
    "thermal_management": "Passive cooling"
  },
  
  // === VARIANTS ===
  "colors": ["Black", "White", "Silver", "Gold"],
  "cct_options": ["2700K", "3000K", "4000K"],
  "beam_angles": [25, 40, 60],
  
  // === PRICING (Optional - user said no pricing, but keep for future) ===
  "price": null,  // Not displayed on frontend
  "msrp": null,
  
  // === MEDIA ===
  "images": [
    "https://cdn.lumibright.co.uk/products/grain-spot-rec-main.jpg",
    "https://cdn.lumibright.co.uk/products/grain-spot-rec-detail.jpg"
  ],
  "videos": [],
  
  // === DOWNLOADS ===
  "downloads": {
    "datasheet_pdf": "https://cdn.lumibright.co.uk/datasheets/GRAIN-SPT-REC.pdf",
    "ies_file": "https://cdn.lumibright.co.uk/ies/GRAIN-SPT-REC-25deg.ies",
    "ldt_file": "https://cdn.lumibright.co.uk/ldt/GRAIN-SPT-REC-25deg.ldt",
    "dwg_file": "https://cdn.lumibright.co.uk/cad/GRAIN-SPT-REC.dwg",
    "revit_file": "https://cdn.lumibright.co.uk/revit/GRAIN-SPT-REC.rfa",
    "installation_manual": "https://cdn.lumibright.co.uk/manuals/GRAIN-SPT-installation.pdf",
    "gldf_file": null  // Optional
  },
  
  // === FEATURES ===
  "features": [
    "High CRI >90 for accurate color rendering",
    "Dimmable via DALI, 0-10V, or Phase Cut",
    "Low glare design with deep reflector",
    "Tool-free lamp replacement",
    "5-year warranty"
  ],
  
  // === STATUS ===
  "status": "active" | "discontinued" | "coming_soon",
  "is_new": false,
  "is_featured": true,
  "stock_status": "in_stock" | "out_of_stock" | "made_to_order",
  
  // === SEO ===
  "description": "GRAIN Spot Light Recessed is a premium architectural downlight...",
  "keywords": ["spot light", "recessed downlight", "retail lighting", "GRAIN family"],
  
  // === META ===
  "created_at": "2025-01-15T10:00:00Z",
  "updated_at": "2025-03-10T14:30:00Z"
}
```

---

### Collection: `component_products` (LED Strips, Neon, Profiles, Drivers, Accessories)

**Special handling for incomplete products that need configuration:**

```javascript
{
  "product_id": "uuid",
  "sku": "FLEX-RGB-5050-24V-10M",
  "name": "RGB LED Flex Strip 5050 24V 10W/m",
  "product_type": "led_strip",
  
  // === COMPONENT-SPECIFIC FIELDS ===
  "strip_specifications": {
    "voltage": "24V DC",
    "power_per_meter": "10W/m",
    "led_type": "SMD5050",
    "led_density": "60 LEDs/m",
    "width": "12mm",
    "ip_rating": "IP67",
    "cuttable": true,
    "cut_interval": "50mm",
    "rgb_channels": 3,
    "addressable": false
  },
  
  // === COMPATIBILITY MATRIX ===
  "requires_components": {
    "driver": true,  // MUST have driver
    "profile": true,  // MUST have aluminum profile
    "controller": true  // RGB needs controller
  },
  
  "compatible_with": {
    "drivers": [
      "DRV-24V-150W-CV",  // Constant Voltage driver
      "DRV-24V-200W-CV"
    ],
    "profiles": [
      "PROF-ALU-12MM-SURF",  // Surface profile 12mm groove
      "PROF-ALU-12MM-REC"    // Recessed profile 12mm groove
    ],
    "controllers": [
      "CTRL-RGB-RF",  // RF controller
      "CTRL-RGB-DMX"  // DMX controller
    ],
    "accessories": [
      "CONN-SOLDERLESS-4PIN",  // Solderless connector
      "AMP-RGB-12A",  // Signal amplifier
      "DIFFUSER-OPAL"  // Diffuser lens
    ]
  },
  
  // === CONFIGURATOR RULES ===
  "configurator_rules": {
    "min_driver_wattage": "total_length_meters * 10W * 1.2",  // 20% safety margin
    "max_run_length": "5m",  // Without power injection
    "voltage_drop_threshold": "10%",
    "profile_groove_size": "12mm",  // Must match profile
    "controller_channels": 3  // RGB needs 3-channel controller
  },
  
  // Mounting types for LED strips are different
  "mounting_types": ["Profile Systems"],
  "applications": ["Retail", "Hospitality", "Yacht", "Residential"],
  "collection_slug": "lumi-flex"
}
```

---

### Collection: `drivers`

```javascript
{
  "product_id": "uuid",
  "sku": "DRV-24V-150W-DALI",
  "name": "Constant Voltage Driver 24V 150W DALI Dimmable",
  "product_type": "driver",
  
  "driver_specifications": {
    "output_voltage": "24V DC",
    "max_power": "150W",
    "input_voltage": "220-240V AC",
    "efficiency": ">92%",
    "driver_type": "constant_voltage",  // CV / CC
    "dimmable": true,
    "dimming_protocols": ["DALI", "0-10V"],
    "protection": ["Overload", "Overvoltage", "Short Circuit", "Overtemperature"],
    "certifications": ["CE", "UL", "RoHS"]
  },
  
  "compatible_with": {
    "led_strips": ["FLEX-RGB-5050-24V-10M", "..."],
    "luminaires": ["product_ids that need external 24V driver"]
  },
  
  "mounting_types": ["Surface Mount", "Recessed"],
  "applications": ["All"],
  "collection_slug": "lumi-tronix"
}
```

---

### Collection: `profiles` (Aluminum Channels for LED Strips/Neon)

```javascript
{
  "product_id": "uuid",
  "sku": "PROF-ALU-12MM-SURF-2M",
  "name": "Aluminum Profile 12mm Surface Mount 2m",
  "product_type": "profile",
  
  "profile_specifications": {
    "type": "surface" | "recessed" | "suspended" | "corner",
    "groove_width": "12mm",  // CRITICAL: must match strip width
    "length": "2000mm",
    "material": "Aluminum 6063-T5",
    "finish": "Anodized",
    "color": "Silver",
    "includes_diffuser": true,
    "diffuser_type": "Opal PC",
    "includes_end_caps": true,
    "cuttable": true
  },
  
  "compatible_with": {
    "led_strips": ["FLEX-RGB-5050-24V-10M", "..."],  // Strips with 12mm width
    "neon_flex": ["NEON-FLEX-12MM-RGB"]
  },
  
  "mounting_types": ["Profile Systems"],
  "applications": ["Retail", "Office", "Residential"],
  "collection_slug": "lumi-flex"
}
```

---

### Collection: `mounting_types`

```javascript
{
  "mounting_type_id": "uuid",
  "name": "Ceiling Recessed",
  "slug": "ceiling-recessed",
  "description": "Flush ceiling integrations for minimal visual impact",
  "icon_url": "https://cdn.lumibright.co.uk/icons/ceiling-recessed.svg",
  "category": "indoor",  // indoor | outdoor | specialized
  "product_count": 245,
  "display_order": 1
}
```

---

### Collection: `applications`

```javascript
{
  "application_id": "uuid",
  "name": "Retail",
  "slug": "retail",
  "description": "Lighting solutions for shops, showrooms, and displays",
  "icon_url": "https://cdn.lumibright.co.uk/icons/retail.svg",
  "parent_category": "Commercial",  // Commercial | Residential | Specialized
  "product_count": 387,
  "display_order": 1
}
```

---

## 🔧 Configurator Logic

### Configurator Rules Engine

```javascript
{
  "configuration_id": "uuid",
  "configuration_name": "10m RGB Flex Strip Setup",
  "created_at": "2025-03-10T15:00:00Z",
  
  "selected_products": [
    {
      "product_id": "FLEX-RGB-5050-24V-10M",
      "quantity": 1,  // 10 meters
      "notes": "Main LED strip"
    },
    {
      "product_id": "DRV-24V-150W-DALI",
      "quantity": 1,
      "notes": "Required: 10m * 10W/m * 1.2 = 120W (150W driver sufficient)"
    },
    {
      "product_id": "PROF-ALU-12MM-SURF-2M",
      "quantity": 5,  // 5x 2m profiles = 10m
      "notes": "Aluminum profile for mounting"
    },
    {
      "product_id": "CTRL-RGB-DALI",
      "quantity": 1,
      "notes": "DALI RGB controller"
    },
    {
      "product_id": "CONN-SOLDERLESS-4PIN",
      "quantity": 10,
      "notes": "Connectors for joining sections"
    }
  ],
  
  "validation": {
    "is_valid": true,
    "warnings": [],
    "errors": [],
    "compatibility_matrix": {
      "strip_profile_match": true,  // 12mm strip fits 12mm profile
      "driver_wattage_sufficient": true,  // 150W > 120W
      "controller_channels_match": true,  // 3-channel RGB matches
      "voltage_match": true  // All 24V DC
    }
  },
  
  "total_cost": null,  // No pricing
  "installation_complexity": "medium",
  "estimated_install_time": "4-6 hours"
}
```

---

## 📋 Implementation Phases

### **Phase 4A: Database Schema Update** ✅ CURRENT

1. ✅ Add `mounting_types[]` to products
2. ✅ Add `applications[]` to products  
3. ✅ Add `product_type` enum field
4. ✅ Add `is_configurable` boolean
5. ✅ Add `requires_components` object
6. ✅ Add `compatible_with` object
7. ✅ Add `downloads` object (PDF, IES, DWG, Revit)
8. ✅ Create `mounting_types` collection
9. ✅ Create `applications` collection
10. ✅ Update seed script with new fields

### **Phase 4B: Backend API Enhancement**

1. Add `/api/mounting-types` endpoint
2. Add `/api/applications` endpoint
3. Update `/api/product-catalog` to filter by mounting & applications
4. Update `/api/product-filters` to return mounting & application options
5. Add `/api/configurator/validate` endpoint (compatibility check)
6. Add `/api/configurator/recommend` endpoint (auto-suggest compatible components)

### **Phase 4C: Frontend - Multi-Taxonomy Navigation**

1. Products landing page with hero
2. Multi-taxonomy filter panel (mounting tiles + pills)
3. Advanced filter sidebar
4. Product grid (spec-first cards, NO prices)

### **Phase 4D: Frontend - Configurator**

1. Step-by-step configurator UI
2. Compatibility validation
3. Component recommendation engine
4. Configuration summary & export

---

## ✅ Next Immediate Actions

1. **Confirm Mounting Types List** (15 options)
2. **Confirm Applications List** (9 options)
3. **Update Seed Script** with multi-taxonomy tags
4. **Add Component Product Types** to schema
5. **Build Configurator Compatibility Matrix**

---

