"""
Professional Image Curation System for Lumibright
Creates consistent, high-quality image galleries for each product family
Following brand aesthetics: Modern, Premium, Architectural
"""

import json
import requests
import os
from pathlib import Path

# Lumibright Brand Aesthetic Rules
BRAND_AESTHETIC = {
    "style": "modern architectural lighting",
    "mood": "premium professional clean",
    "lighting": "natural soft directional",
    "environments": "luxury residential, high-end office, premium retail, hospitality",
    "color_palette": "neutral warm sophisticated",
    "composition": "architectural perspective clean lines"
}

# Image Gallery Structure (6-8 images per product)
GALLERY_STRUCTURE = {
    "image_1": "Hero installation shot - architectural context photo showing product in use",
    "image_2": "Product render - white or neutral background, clear view of design",
    "image_3": "Detail shot - close-up showing quality, finish, craftsmanship",
    "image_4": "Installation context - different angle/application",
    "image_5": "Technical view - showing dimensions, mounting, installation",
    "image_6": "Lifestyle context - aspirational space using the product"
}

def generate_search_queries_for_product(family, mounting_type, application):
    """Generate targeted search queries for consistent, brand-appropriate images"""
    
    queries = []
    
    # Query 1: Hero installation shot
    if "Recessed" in mounting_type:
        queries.append({
            "type": "hero",
            "query": f"luxury ceiling recessed downlight {application.lower()} interior architecture",
            "priority": 1
        })
    elif "Track" in mounting_type:
        queries.append({
            "type": "hero", 
            "query": f"modern track lighting {application.lower()} interior design",
            "priority": 1
        })
    elif "Suspended" in mounting_type:
        queries.append({
            "type": "hero",
            "query": f"pendant suspended lighting {application.lower()} architecture",
            "priority": 1
        })
    
    # Query 2: Product render (clean, isolated)
    queries.append({
        "type": "render",
        "query": f"{mounting_type.lower()} LED downlight product white background",
        "priority": 2
    })
    
    # Query 3: Detail/Quality shot
    queries.append({
        "type": "detail",
        "query": "premium LED light fixture detail aluminum finish",
        "priority": 3
    })
    
    # Query 4: Application context
    queries.append({
        "type": "context",
        "query": f"modern {application.lower()} interior lighting design architecture",
        "priority": 4
    })
    
    return queries

# Product family specific queries (optimized for each family)
FAMILY_SPECIFIC_QUERIES = {
    "CALLEJON": [
        "modern square ceiling recessed downlight office",
        "architectural recessed LED spotlight white",
        "premium ceiling light fixture detail",
        "contemporary office lighting design"
    ],
    "VOLSCI": [
        "luxury bathroom ceiling downlight IP65",
        "modern bathroom recessed lighting wet room",
        "waterproof LED downlight product",
        "spa bathroom interior lighting"
    ],
    "CLAVOS": [
        "decorative ceiling downlight hospitality",
        "premium recessed spot light design",
        "luxury hotel ceiling lighting",
        "architectural downlight detail"
    ],
    "ASTIN": [
        "modern track lighting retail interior",
        "adjustable track spotlight product",
        "gallery track lighting system",
        "retail store ceiling track lights"
    ],
    "CORSO": [
        "linear track lighting system modern",
        "architectural linear LED track",
        "office linear lighting design",
        "suspended linear track system"
    ],
    "SPIGA": [
        "premium recessed downlight luxury interior",
        "high-end ceiling lighting residential",
        "modern downlight architectural detail",
        "luxury home ceiling lights"
    ],
    "ACOUSTIC": [
        "acoustic panel lighting suspended office",
        "modern acoustic ceiling panels lights",
        "office acoustic lighting design",
        "sound absorbing ceiling panels LED"
    ],
    "ESSEN": [
        "compact ceiling recessed downlight modern",
        "small LED recessed light fixture",
        "minimalist ceiling downlight white",
        "residential recessed lighting"
    ]
}

def create_image_curation_plan():
    """Create comprehensive image sourcing plan for all 44 families"""
    
    # Load current products to get family list
    families = [
        'CALLEJON', 'LAZIO', 'MISENO', 'BRASOV', 'ADARE', 'ACOUSTIC', 'CAIRO',
        'ESSEN', 'FILONE', 'IRIS', 'TOLEDO', 'VOLSCI', 'WERDER', 'TURIN',
        'SIENA', 'SPIGA', 'VERONA', 'ZIRI', 'CLAVOS', 'GARNET', 'NAPLES',
        'RUSTAVI-ADT', 'ARTITA', 'ATRANI', 'BEYNAC', 'AIKEN', 'HAMES',
        'REGOLARE', 'SORIA', 'STELLO', 'TIEF', 'PANEL', 'ASTIN', 'CORSO'
    ]
    
    curation_plan = {}
    
    for family in families:
        if family in FAMILY_SPECIFIC_QUERIES:
            queries = FAMILY_SPECIFIC_QUERIES[family]
        else:
            # Generate generic queries for unmapped families
            queries = [
                f"{family.lower()} LED ceiling light modern",
                f"recessed downlight {family.lower()} interior",
                f"architectural ceiling lighting premium",
                f"luxury interior lighting design"
            ]
        
        curation_plan[family] = {
            "queries": queries,
            "target_count": 6,
            "aesthetic": "premium modern architectural"
        }
    
    return curation_plan

if __name__ == '__main__':
    print("=" * 70)
    print("🎨 PROFESSIONAL IMAGE CURATION SYSTEM")
    print("=" * 70)
    
    plan = create_image_curation_plan()
    
    print(f"\n✅ Generated curation plan for {len(plan)} families")
    print("\n📸 Sample queries for key families:\n")
    
    for family in ['CALLEJON', 'VOLSCI', 'ASTIN', 'CORSO'][:4]:
        if family in plan:
            print(f"{family}:")
            for q in plan[family]['queries']:
                print(f"  - {q}")
            print()
    
    print("🎯 Next: Use image_selector_tool to fetch high-quality images")
    print("   Target: 6-8 images per product, consistent aesthetic")
    
    # Save plan
    with open('/tmp/image_curation_plan.json', 'w') as f:
        json.dump(plan, f, indent=2)
    
    print("\n✅ Plan saved to /tmp/image_curation_plan.json")
