"""
Seed downloads/technical resources for LumiBright
Professional documentation and planning tools for architects and specifiers
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
import uuid
from datetime import datetime, timezone

async def seed_downloads():
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'lumibright_cms')]
    
    # Clear existing downloads
    await db.downloads.delete_many({})
    print("✓ Cleared existing downloads")
    
    downloads = []
    
    # ========================================
    # CATEGORY 1: PRODUCT CATALOGUES
    # ========================================
    
    downloads.append({
        "download_id": str(uuid.uuid4()),
        "title": "LumiBright Pro Indoor Catalogue 2025",
        "description": "Complete professional indoor lighting catalogue featuring 300+ luminaires across recessed, track, surface, and pendant mounting systems.",
        "category": "Catalogues",
        "file_type": "pdf",
        "file_url": "/downloads/lumibright-pro-indoor-catalogue-2025.pdf",
        "file_size": "53MB",
        "pages": 360,
        "language": "EN",
        "version": "2025",
        "is_featured": True,
        "published": True,
        "thumbnail": "/catalog-images/products/CALLEJON_REAL/callejon_real_1.jpg",
        "tags": ["indoor", "complete-catalogue", "professional"],
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    })
    
    downloads.append({
        "download_id": str(uuid.uuid4()),
        "title": "Track & Rail Systems Guide",
        "description": "Comprehensive guide to L02 series track-mounted spotlight systems, accessories, and installation specifications.",
        "category": "Catalogues",
        "file_type": "pdf",
        "file_url": "/downloads/track-rail-systems-guide.pdf",
        "file_size": "12MB",
        "pages": 48,
        "language": "EN",
        "version": "2025",
        "is_featured": True,
        "thumbnail": "/catalog-images/products/MISENO_REAL/miseno_real_1.jpg",
        "tags": ["track-systems", "L02-series", "installation"],
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    })
    
    downloads.append({
        "download_id": str(uuid.uuid4()),
        "title": "Recessed Downlights Selection Guide",
        "description": "L01 series ceiling recessed downlights with cutout dimensions, mounting requirements, and application recommendations.",
        "category": "Catalogues",
        "file_type": "pdf",
        "file_url": "/downloads/recessed-downlights-guide.pdf",
        "file_size": "8.5MB",
        "pages": 36,
        "language": "EN",
        "version": "2025",
        "thumbnail": "/catalog-images/products/CALLEJON_REAL/callejon_real_3.jpg",
        "tags": ["downlights", "L01-series", "ceiling-recessed"],
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    })
    
    # ========================================
    # CATEGORY 2: TECHNICAL DATA SHEETS
    # ========================================
    
    # Add datasheets for all 44 product families
    product_families = await db.products.distinct("family")
    
    for family in product_families[:15]:  # First 15 as examples
        product = await db.products.find_one({"family": family})
        if product:
            downloads.append({
                "download_id": str(uuid.uuid4()),
                "title": f"{family} Technical Data Sheet",
                "description": f"Complete specifications, dimensions, performance data, and installation instructions for {product.get('name', family)}.",
                "category": "Data Sheets",
                "file_type": "pdf",
                "file_url": f"/downloads/datasheets/{family.lower()}-datasheet.pdf",
                "file_size": "2.5MB",
                "pages": 4,
                "language": "EN",
                "product_family": family,
                "product_id": product.get("product_id"),
                "thumbnail": product.get("images", ["/placeholder.jpg"])[0],
                "tags": [family.lower(), "datasheet", "specifications"],
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            })
    
    # ========================================
    # CATEGORY 3: PHOTOMETRIC DATA (IES/LDT)
    # ========================================
    
    for family in ["CALLEJON", "MISENO", "BRASOV", "ADARE", "ARTITA"]:
        product = await db.products.find_one({"family": family})
        if product:
            variants = product.get("variants", [])[:3]  # First 3 variants
            
            for variant in variants:
                item_code = variant.get("item_code", f"{family}001")
                
                # IES file
                downloads.append({
                    "download_id": str(uuid.uuid4()),
                    "title": f"{family} {item_code} - IES Photometric Data",
                    "description": f"IESNA format photometric data for {family} {item_code}. Compatible with DIALux, Relux, AGi32.",
                    "category": "Photometric Data",
                    "file_type": "ies",
                    "file_url": f"/downloads/photometric/{family.lower()}/{item_code.lower()}.ies",
                    "file_size": "24KB",
                    "language": "EN",
                    "product_family": family,
                    "item_code": item_code,
                    "thumbnail": product.get("images", [])[0] if product.get("images") else "/placeholder.jpg",
                    "tags": ["photometric", "ies", family.lower(), "lighting-calculation"],
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                })
                
                # LDT file
                downloads.append({
                    "download_id": str(uuid.uuid4()),
                    "title": f"{family} {item_code} - EULUMDAT (LDT)",
                    "description": f"EULUMDAT format photometric data for {family} {item_code}. European standard, compatible with DIALux and Relux.",
                    "category": "Photometric Data",
                    "file_type": "ldt",
                    "file_url": f"/downloads/photometric/{family.lower()}/{item_code.lower()}.ldt",
                    "file_size": "18KB",
                    "language": "EN",
                    "product_family": family,
                    "item_code": item_code,
                    "thumbnail": product.get("images", [])[0] if product.get("images") else "/placeholder.jpg",
                    "tags": ["photometric", "ldt", "eulumdat", family.lower()],
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                })
    
    # ========================================
    # CATEGORY 4: BIM & CAD FILES
    # ========================================
    
    for family in ["CALLEJON", "MISENO", "ADARE", "ARTITA", "BRASOV", "ESSEN"]:
        product = await db.products.find_one({"family": family})
        if product:
            # Revit family
            downloads.append({
                "download_id": str(uuid.uuid4()),
                "title": f"{family} - Revit Family (RFA)",
                "description": f"Autodesk Revit family file for {family}. Includes parametric geometry, light source data, and product metadata.",
                "category": "BIM & CAD",
                "file_type": "rfa",
                "file_url": f"/downloads/bim/{family.lower()}.rfa",
                "file_size": "3.2MB",
                "language": "EN",
                "product_family": family,
                "thumbnail": product.get("images", [])[0] if product.get("images") else "/placeholder.jpg",
                "tags": ["bim", "revit", "rfa", family.lower()],
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            })
            
            # DWG
            downloads.append({
                "download_id": str(uuid.uuid4()),
                "title": f"{family} - AutoCAD Drawing (DWG)",
                "description": f"2D/3D CAD geometry for {family} in AutoCAD DWG format. Includes mounting details and dimensions.",
                "category": "BIM & CAD",
                "file_type": "dwg",
                "file_url": f"/downloads/cad/{family.lower()}.dwg",
                "file_size": "1.8MB",
                "language": "EN",
                "product_family": family,
                "thumbnail": product.get("images", [])[0] if product.get("images") else "/placeholder.jpg",
                "tags": ["cad", "dwg", "autocad", family.lower()],
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            })
    
    # ========================================
    # CATEGORY 5: INSTALLATION GUIDES
    # ========================================
    
    downloads.extend([
        {
            "download_id": str(uuid.uuid4()),
            "title": "Ceiling Recessed Installation Guide",
            "description": "Professional installation instructions for all L01 series recessed luminaires. Includes cutout templates, wiring diagrams, and mounting hardware specifications.",
            "category": "Installation Guides",
            "file_type": "pdf",
            "file_url": "/downloads/guides/ceiling-recessed-installation.pdf",
            "file_size": "4.2MB",
            "pages": 16,
            "language": "EN",
            "is_featured": True,
            "thumbnail": "/catalog-images/products/CALLEJON_REAL/callejon_real_2.jpg",
            "tags": ["installation", "ceiling-recessed", "L01-series", "guide"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "Track System Installation Manual",
            "description": "Complete installation and commissioning guide for L02 track-mounted spotlight systems. Covers track mounting, electrical connection, and spot positioning.",
            "category": "Installation Guides",
            "file_type": "pdf",
            "file_url": "/downloads/guides/track-system-installation.pdf",
            "file_size": "6.8MB",
            "pages": 24,
            "language": "EN",
            "is_featured": True,
            "thumbnail": "/catalog-images/products/MISENO_REAL/miseno_real_2.jpg",
            "tags": ["installation", "track-systems", "L02-series"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "LED Driver Selection & Installation",
            "description": "Technical guide for selecting compatible LED drivers, calculating loads, and proper wiring practices.",
            "category": "Installation Guides",
            "file_type": "pdf",
            "file_url": "/downloads/guides/driver-selection-guide.pdf",
            "file_size": "3.5MB",
            "pages": 12,
            "language": "EN",
            "tags": ["drivers", "electrical", "installation"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
    ])
    
    # ========================================
    # CATEGORY 6: CERTIFICATES & COMPLIANCE
    # ========================================
    
    downloads.extend([
        {
            "download_id": str(uuid.uuid4()),
            "title": "CE Certificate of Conformity 2025",
            "description": "European Conformity (CE) marking certificate for LumiBright product range. Valid through 2026.",
            "category": "Certificates",
            "file_type": "pdf",
            "file_url": "/downloads/certificates/ce-certificate-2025.pdf",
            "file_size": "1.2MB",
            "pages": 8,
            "language": "EN",
            "is_featured": True,
            "tags": ["certificate", "ce", "compliance", "europe"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "RoHS Declaration",
            "description": "Restriction of Hazardous Substances compliance declaration for all LumiBright products.",
            "category": "Certificates",
            "file_type": "pdf",
            "file_url": "/downloads/certificates/rohs-declaration.pdf",
            "file_size": "850KB",
            "pages": 3,
            "language": "EN",
            "tags": ["rohs", "compliance", "environmental"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "LM-80 Test Reports",
            "description": "LED lifetime and lumen maintenance test reports (LM-80) for Nichia 757G series chips used across LumiBright products.",
            "category": "Certificates",
            "file_type": "pdf",
            "file_url": "/downloads/certificates/lm80-test-reports.pdf",
            "file_size": "4.5MB",
            "pages": 28,
            "language": "EN",
            "tags": ["lm-80", "testing", "lifetime", "nichia"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "ENEC Certificate",
            "description": "European Norms Electrical Certification for LumiBright luminaires.",
            "category": "Certificates",
            "file_type": "pdf",
            "file_url": "/downloads/certificates/enec-certificate.pdf",
            "file_size": "1.1MB",
            "pages": 5,
            "language": "EN",
            "tags": ["enec", "safety", "electrical"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
    ])
    
    # ========================================
    # CATEGORY 7: PLANNING TOOLS
    # ========================================
    
    downloads.extend([
        {
            "download_id": str(uuid.uuid4()),
            "title": "LumiBright Lighting Design Toolkit",
            "description": "Excel-based calculation tools for lighting design: lux level calculations, spacing ratios, and energy consumption estimator.",
            "category": "Planning Tools",
            "file_type": "xlsx",
            "file_url": "/downloads/tools/lighting-design-toolkit.xlsx",
            "file_size": "2.8MB",
            "language": "EN",
            "is_featured": True,
            "tags": ["calculator", "planning", "excel", "lux-calculation"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "Product Code Generator Template",
            "description": "Excel template for generating valid LumiBright product codes based on configuration selections. Includes validation rules for L01, L02, LB series.",
            "category": "Planning Tools",
            "file_type": "xlsx",
            "file_url": "/downloads/tools/product-code-generator.xlsx",
            "file_size": "1.5MB",
            "language": "EN",
            "tags": ["product-codes", "configurator", "specification"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "Room Data Sheet Template",
            "description": "Editable PDF template for documenting room requirements, desired illuminance levels, and product selections for tender documentation.",
            "category": "Planning Tools",
            "file_type": "pdf",
            "file_url": "/downloads/tools/room-data-sheet-template.pdf",
            "file_size": "850KB",
            "pages": 2,
            "language": "EN",
            "tags": ["template", "specification", "tender"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
    ])
    
    # ========================================
    # CATEGORY 8: SOFTWARE & PLUGINS
    # ========================================
    
    downloads.extend([
        {
            "download_id": str(uuid.uuid4()),
            "title": "DIALux Plugin for LumiBright",
            "description": "Official DIALux evo plugin with complete LumiBright product library, photometric data, and 3D models.",
            "category": "Software",
            "file_type": "exe",
            "file_url": "/downloads/software/lumibright-dialux-plugin.exe",
            "file_size": "185MB",
            "language": "EN",
            "version": "4.2",
            "is_featured": True,
            "tags": ["dialux", "plugin", "software", "lighting-calculation"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "Relux Plugin for LumiBright",
            "description": "Relux software plugin with LumiBright product database and photometric files.",
            "category": "Software",
            "file_type": "exe",
            "file_url": "/downloads/software/lumibright-relux-plugin.exe",
            "file_size": "165MB",
            "language": "EN",
            "version": "3.8",
            "tags": ["relux", "plugin", "software"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
    ])
    
    # ========================================
    # CATEGORY 9: SUSTAINABILITY & REPORTS
    # ========================================
    
    downloads.extend([
        {
            "download_id": str(uuid.uuid4()),
            "title": "LumiBright Sustainability Report 2025",
            "description": "Annual sustainability report covering carbon footprint, recycling programs, responsible sourcing, and environmental initiatives.",
            "category": "Sustainability",
            "file_type": "pdf",
            "file_url": "/downloads/sustainability/sustainability-report-2025.pdf",
            "file_size": "8.2MB",
            "pages": 42,
            "language": "EN",
            "version": "2025",
            "tags": ["sustainability", "environment", "esg"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
        {
            "download_id": str(uuid.uuid4()),
            "title": "Product Environmental Declarations (EPD)",
            "description": "Environmental Product Declarations for major LumiBright product families. ISO 14025 compliant.",
            "category": "Sustainability",
            "file_type": "pdf",
            "file_url": "/downloads/sustainability/epd-declarations.pdf",
            "file_size": "5.5MB",
            "pages": 32,
            "language": "EN",
            "tags": ["epd", "iso-14025", "environmental"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        },
    ])
    
    # Insert all downloads
    if downloads:
        await db.downloads.insert_many(downloads)
        print(f"✅ Seeded {len(downloads)} downloads")
    
    # Create download categories summary
    categories = {}
    for d in downloads:
        cat = d['category']
        if cat not in categories:
            categories[cat] = 0
        categories[cat] += 1
    
    print("\n📊 Downloads by category:")
    for cat, count in sorted(categories.items()):
        print(f"   {cat}: {count}")
    
    print(f"\n✅ Downloads database ready!")
    print(f"   Total: {len(downloads)} files")
    print(f"   Featured: {sum(1 for d in downloads if d.get('is_featured'))}")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_downloads())
