# Lumibright CMS — Product Requirements Document

## Original Problem Statement
Full-stack PIM system for Lumibright lighting company. React frontend, FastAPI backend, MongoDB database.

## Architecture
- **Frontend**: React + Shadcn UI + TailwindCSS (port 3000)
- **Backend**: FastAPI + Motor (async MongoDB) (port 8001)
- **Database**: MongoDB (lumibright_cms)

## What's Been Implemented

### LB Outdoor Series Deep Enrichment (Mar 2026)
- **34 outdoor families** enriched: CASTLE, CORNWAL, ASENBY, EARL, ALTON, LOFTUS, MORLEY, PURLEY, RAMSEY, RIBE, VEJLE, CALGARY, ZEBALLOS, OVIEDO, FERNIE, KENORA, LUBLIN, EIBAR, HUESCA, AROYO, LEGANES, ALISTAIR, EGINA, MELFORT, MOOSE, VAUGHAN, OTTAWA, SARNIA, QUEBEC, SCOTIA, IRISH, PROVINCE, DIKON, GLENORA
- **241 products updated** with full specs: wattage, CRI, beam angles, body finish options, materials, dimensions, IP ratings, structured_specs
- **141 new products added** from PDF
- **40 family images** extracted from catalogue
- Order code structure: L14=bollard, L09=inground, L12=garden, L07=projector, L11=flood, L08=wall, L06=linear

### ESPADA Family — Catalogue #9 (Mar 2026)
- 193 products (LBTS301-LBTS493) across 11 sub-types
- Full specs + 40 product images extracted

### Jewellery & Display Application (Mar 2026)
- Application at `/applications/jewellery-display` with 4 zones
- 9 luxury brand project showcase with quote request CTA
- `POST /api/project-quote-requests` endpoint

### Mega Menu Fix (Mar 2026)
- Z-index + routing fix with reloadDocument

### Email Notifications (Mar 2026)
- All form submissions send notification emails to sales@lumibright.co.uk via Gmail SMTP
- Brochure requests, Project quote requests, AURA lead captures — all 3 flows covered
- Background threads ensure API responses are not delayed
- No emails sent to customers — internal sales notifications only

### Ceiling Recessed Light Master Enrichment (Mar 2026)
- **283 products** processed from master Excel file across **38 families**
- **278 existing products** enriched with: LED Chip (BRIDGELUX/SMD), Housing Material, Cover Material, Cut-out Size, Optics, Reflector Finish, Beam Angle, Lumen Output
- **5 new products** added: MISENO (L01043, L01044), PALERMO (L01100, L01102, L01105)
- Search index rebuilt; all products visible on frontend
- Fixed FamilyListingPage.js image object handling bug

### Ceiling Surface Light Master Enrichment (Mar 2026)
- **62 products** processed across **8 families** (FILON, DEFAY, LA 70, TOLEDO, VASTE, WERDER, WILTSHIRE-R, WILTSHIRE-S)
- **59 existing products** enriched, **3 new DEFAY products** added (L02058, L02059, L02061)
- Fixed indexer fields (power_numeric, beam_angle_numeric, cri_numeric etc.) across **755+ products**

### Bulk Indoor Default Enrichment (Mar 2026)
- **1,318 parent + 19,366 child variants** enriched with smart defaults:
  - CCT: minimum 3000K, 4000K, 5000K for all products
  - Beam Angle: category-specific defaults (spot=24°, down=60°, panel=120°, etc.)
  - Body Finish: minimum Black + White
  - IP Rating: minimum IP20
  - Dimming: On/Off, DALI, 1-10V, 0-10V, Phase for all products
- Extracted **251 product images** from master Excel files
- Matched **52 images** from DOWN LIGHT.rar batch; **8 codes not in DB**: LB3280, LB3282, LB3285, LB3290, LB3298, LB3300, LB3303, LB3308

### LUMIPRO Profile System Complete Restructure (Apr 2026)
- Parsed **LUMIPRO QuickBook Vol 5.1** (44 pages) — complete order code logic extracted
- **Order Code Format**: `LP.{DIM}.{TYPE}.{FINISH}.{DIFFUSER}` (Finish: B/W/A, Diffuser: C/F/M)
- Created **77 profile products** across **11 families**: Surface Pendant (21), Recessed (20), Surface (13), Step (7), Tube (5), Wall (5), V-Shape (3), Corner (3), Handrail (1) + Office Light (31) + Linear Light (24)
- Each profile has **9 SKU variants** (3 finishes × 3 diffusers) with correct order codes
- **Accessories** (end caps, mounting clips) nested under each profile, NOT as separate products
- **Configurator** with order code format and mapping for each profile
- Extracted 26 profile images + 19 application images + 80 catalogue images
- Deleted old monolithic LP parent and 930+ scattered variants

### Lumipro Trimless Bendable Aluminum Profile Catalogue Enrichment (Apr 2026)
- **21 products** from 19-page PDF (LP.1010.DECO through LP.2013.DECO2 series)
- **21 product images** + **6 lifestyle/scene images** extracted
- **33 child products** + **1 parent** updated with new images
- Search index rebuilt (3,697 documents)

### Linear Light Master Enrichment (Apr 2026)
- **54 products** enriched across **5 families** (Irish, Dilkon, Glenora, Killin, Province)
- **54 images** extracted; full specs added (CCT, beam angles, IP66, IK rating, dimming, LED chip, housing)

### Indoor Quickbook 2023 PDF — Deep Application Enrichment (Apr 2026)
- **95 products** parsed from 100-page PDF across **30 families**
- **90 products enriched** with specs, **4 new products added**, **68 product images** extracted
- **22 lifestyle/scene images** extracted (hotel lobbies, retail, museums, restaurants)
- **192 parent products + 3,351 child variants** updated with application slugs (hotel-hospitality, retail-commercial, museum-gallery, restaurant-dining, residential, office)
- Per-family CCT and finish data corrected and cleaned
- Search index rebuilt (3,697 documents)

### Flood Light Master Enrichment (Apr 2026)
- **13 products** enriched across **Kenora** (7) and **Lublin** (6) families
- **13 images** extracted; full specs added (CCT, beam angles, IP66, dimming, LED chip, housing)

### Inground Light Master Enrichment (Apr 2026)
- **71 products** enriched across **2 families** (RIBE, VEJLE) from `LBP_Inground light Master web.xlsx`
- **71 images** extracted (32 had logos, used as no clean alternative)
- Full specs added: LED Chip, Power, Voltage, CCT, Lumen, Beam Angle, CRI, IP Rating, Finish, Dimensions, Optics, Cover, Housing
- Smart defaults applied: CCT (3000K/4000K/5000K min), Dimming (On/Off, DALI, 1-10V, 0-10V, Phase)
- Search index rebuilt (3,693 search documents)

### Street & Pole Light Master Enrichment (Apr 2026)
- **12 products** enriched across **2 families** (Calgary: 4, Zeballos: 8)
- Full specs added: LED Chip (COB/CREE), Power, Voltage, CCT, Lumen, Beam Angle, CRI, IP Rating, Finish, Dimension, Optics, Cover, Housing
- Smart defaults applied: CCT (3000K/4000K/5000K min), Dimming (On/Off, DALI, 1-10V, 0-10V, Phase)
- 5 child variants propagated with parent specs

### Projector Light Master Enrichment (Apr 2026)
- **144 products** enriched across **8 families** (Oviedo: 13, Occhio: 21, Eidense: 12, Burgos: 17, Mirandes: 13, Bilston: 38, Camelon: 7, Alvie: 23)
- **144 product images** extracted from Excel embedded images
- Full specs added: LED Chip, Power, Voltage, CCT, Lumen, Beam Angle, CRI, IP66, Finish, Dimension, Optics, Cover, Housing
- 114 child variants propagated with parent specs
- Search index rebuilt

### SLIMPSY Magnetic Light Series Enrichment (Apr 2026)
- Updated **287 products** (33 luminaires + 21 accessories from Excel, 233 variants)
- 54 product images mapped (RAR high-quality + Excel embedded)
- 5 application images mapped from RAR
- Luminaires classified: Magnetic Spot Light, Linear Light, Pendant Light, Strip Light
- Accessories classified: Trimless Recessed Track, Surface Track, Connectors, End Caps, Arc Tracks
- 54 luminaire parents linked with `compatible_accessories` to 21 track accessories
- Structured specs parsed from Excel descriptions (Power, CCT, IP, Material, Dimension)

### LUMISYS Track System Restructure (Apr 2026)
- Restructured 57 track accessories from generic "LUMISYS" bucket into 3 logical families:
  - `3-PHASE TRACK SYSTEM` (4-wire, 21 products: 6 tracks + 14 connectors/accessories)
  - `1-PHASE TRACK SYSTEM` (3-wire, 26 products: 6 tracks + 20 connectors/accessories)
  - `3-PHASE DALI TRACK SYSTEM` (6-wire, 13 products: 6 tracks + 6 accessories)
- 47 product images extracted from Excel, all mapped
- 100 track light luminaires linked with `compatible_track_systems` (91 × 3-phase, 9 × DALI)
- Search index rebuilt

### Form-Factor-Aware Application Images — Batch 1 (Apr 2026)
- Generated 20 unique application images across 5 families (CALLEJON, TRESCO, DIYAS-R, ASTRO, FILLY)
- Images grouped by physical form factor (round/square/cylindrical/cubic/linear × size × power), NOT generic per-family
- Gemini 3.1 Flash Image Preview used via Emergent LLM Key
- 1,052 products mapped to correct form-factor-specific application images
- Photography style: Real architectural photography (iGuzzini/Delta Light/XAL quality), no visible beam cones/CGI

### Linear Light 404 Fix (Apr 2026)
- Fixed `/lumi-pro/linear-light` 404 error — LINEAR LIGHT products were reclassified into OFFICE LIGHT during a previous restructuring, leaving the family empty
- Updated `FamilyListingPage.js` error state to show user-friendly "no longer available" message with "Browse Collection" and "All Products" navigation buttons
- No database changes needed — search index already correctly excluded the empty family

## Prioritized Backlog

### P0 (Blocked on Data Enrichment)
- **Product Configurator**: 5-step wizard (Filter → Match → Configure → Accessories → PDF Datasheet). Architecture designed, awaiting full data enrichment completion. Key gaps: Lumen (30%), Dimming (0% on parents), Power (59%).

### P1
- Supermarket/Retail Lighting applications enrichment (pending user files)
- Continue application image generation (user provides family names per batch)
- Additional LUMISYS Excel batches (track accessories)

### P2
- Search index optimization
- Datasheet verification

### P3
- Client Presentation Mode, AURA Analytics, CRM, Sentry
