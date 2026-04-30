"""
Seed Mounting Types for Product Filtering
Creates mounting type taxonomy for professional lighting products
"""

from pymongo import MongoClient
import os

MOUNTING_TYPES = [
    # INDOOR MOUNTING TYPES
    {
        "name": "Track Spot",
        "slug": "track-spot",
        "category": "indoor",
        "description": "Adjustable spotlights mounted on track systems for flexible accent lighting.",
        "display_order": 1,
        "icon": "lightbulb",
        "typical_applications": ["Retail", "Gallery", "Showroom", "Residential"]
    },
    {
        "name": "Recessed Downlight",
        "slug": "recessed-downlight",
        "category": "indoor",
        "description": "Flush-mounted ceiling fixtures providing clean, unobtrusive general or accent lighting.",
        "display_order": 2,
        "icon": "circle-dot",
        "typical_applications": ["Office", "Retail", "Hospitality", "Residential"]
    },
    {
        "name": "Surface Mounted",
        "slug": "surface-mounted",
        "category": "indoor",
        "description": "Ceiling or wall-mounted fixtures for spaces where recessing isn't possible.",
        "display_order": 3,
        "icon": "square",
        "typical_applications": ["Industrial", "Warehouse", "Retrofit"]
    },
    {
        "name": "Suspended/Pendant",
        "slug": "suspended-pendant",
        "category": "indoor",
        "description": "Hanging fixtures suspended from ceiling for dramatic effect and task lighting.",
        "display_order": 4,
        "icon": "move-down",
        "typical_applications": ["Office", "Hospitality", "Residential", "Acoustic"]
    },
    {
        "name": "Linear System",
        "slug": "linear-system",
        "category": "indoor",
        "description": "Continuous line of light for uniform illumination in commercial spaces.",
        "display_order": 5,
        "icon": "minus",
        "typical_applications": ["Office", "Retail", "Healthcare", "Education"]
    },
    {
        "name": "Magnetic Track",
        "slug": "magnetic-track",
        "category": "indoor",
        "description": "Modular magnetic mounting system for quick installation and reconfiguration.",
        "display_order": 6,
        "icon": "magnet",
        "typical_applications": ["Retail", "Showroom", "Residential"]
    },
    {
        "name": "Panel Light",
        "slug": "panel-light",
        "category": "indoor",
        "description": "Large area diffused lighting panels for uniform ambient illumination.",
        "display_order": 7,
        "icon": "layout-grid",
        "typical_applications": ["Office", "Healthcare", "Education"]
    },
    
    # OUTDOOR MOUNTING TYPES
    {
        "name": "Wall Washer",
        "slug": "wall-washer",
        "category": "outdoor",
        "description": "Architectural fixtures that graze walls with light for dramatic facade effects.",
        "display_order": 10,
        "icon": "layers",
        "typical_applications": ["Facade", "Landscape", "Architectural"]
    },
    {
        "name": "Ground/In-Ground",
        "slug": "ground-inground",
        "category": "outdoor",
        "description": "Buried fixtures for uplighting trees, buildings, or pathways.",
        "display_order": 11,
        "icon": "arrow-big-up",
        "typical_applications": ["Landscape", "Pathway", "Garden"]
    },
    {
        "name": "Pole Mounted",
        "slug": "pole-mounted",
        "category": "outdoor",
        "description": "Bollards and pole lights for area illumination and wayfinding.",
        "display_order": 12,
        "icon": "pilcrow",
        "typical_applications": ["Parking", "Pathway", "Street"]
    },
    
    # SPECIALIZED
    {
        "name": "Strip/Tape Light",
        "slug": "strip-tape",
        "category": "specialized",
        "description": "Flexible LED strips for cove lighting, under-cabinet, and architectural details.",
        "display_order": 20,
        "icon": "waves",
        "typical_applications": ["Cove", "Under-cabinet", "Signage", "Accent"]
    },
    {
        "name": "Retrofit/Conversion",
        "slug": "retrofit",
        "category": "specialized",
        "description": "LED conversion kits for upgrading existing fluorescent or halogen fixtures.",
        "display_order": 21,
        "icon": "refresh-cw",
        "typical_applications": ["Retrofit", "Upgrade", "Energy-saving"]
    }
]

def seed_mounting_types():
    """Seed mounting types into MongoDB"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    
    # Clear existing
    db.mounting_types.delete_many({})
    
    # Insert new
    result = db.mounting_types.insert_many(MOUNTING_TYPES)
    
    print(f"✅ Seeded {len(result.inserted_ids)} mounting types")
    
    # Verify
    for mt in MOUNTING_TYPES[:7]:  # Show indoor types
        print(f"   • {mt['name']} ({mt['category']})")
    
    client.close()

if __name__ == '__main__':
    seed_mounting_types()
