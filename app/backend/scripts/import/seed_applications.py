#!/usr/bin/env python3
"""
Seed script for Applications/Sectors data
Creates comprehensive application categories with descriptions and product recommendations
"""

from pymongo import MongoClient
import os
from datetime import datetime, timezone

# Connect to MongoDB
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Clear existing applications
db.applications.delete_many({})
print("✓ Cleared existing applications")

applications = [
    {
        "application_id": "office",
        "slug": "office",
        "name": "OFFICE",
        "tagline": "Precision workspace lighting",
        "hero_image": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1600&q=85",
        "description": "Transform workspaces into productive, comfortable environments with our precision-engineered office lighting solutions. Designed to meet stringent workplace standards, our systems deliver optimal illumination for focus, collaboration, and wellbeing. From open-plan areas to private offices, meeting rooms to breakout spaces, LUMIBRIGHT office solutions combine energy efficiency with human-centric design. Advanced controls enable circadian rhythm support, reducing eye strain while maximizing productivity. Our systems integrate seamlessly with building management platforms, offering intelligent scheduling, occupancy sensing, and daylight harvesting for peak performance.",
        "key_benefits": [
            "Circadian rhythm support",
            "Glare-free illumination",
            "Energy efficiency up to 90%",
            "Flicker-free operation",
            "Customizable zoning"
        ],
        "recommended_categories": [
            {"name": "Panel Lights", "slug": "panel-lights", "description": "Uniform ambient lighting for open-plan offices"},
            {"name": "Track Systems", "slug": "track-systems", "description": "Flexible accent and task lighting"},
            {"name": "Downlights", "slug": "downlights", "description": "Focused illumination for individual workstations"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Architectural continuous lighting for corridors"}
        ],
        "featured_collections": ["LB PRO", "LUMISYS", "LUMIINDOOR"],
        "typical_requirements": "500 lux @ desk level, CRI>90, UGR<19",
        "display_order": 1,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "retail",
        "slug": "retail",
        "name": "RETAIL",
        "tagline": "Product-focused illumination",
        "hero_image": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=1600&q=85",
        "description": "Create compelling retail experiences that drive engagement and sales with our sophisticated lighting solutions. Precision optics and superior color rendering bring merchandise to life, while dynamic control systems adapt to changing displays and seasons. From flagship stores to boutiques, shopping centers to showrooms, LUMIBRIGHT retail lighting enhances visual merchandising while maintaining energy efficiency. Our track systems offer unmatched flexibility, allowing instant reconfiguration as layouts evolve. Accent lighting highlights hero products, while ambient systems create inviting atmospheres that encourage browsing and extend dwell time.",
        "key_benefits": [
            "CRI 95+ for true color rendering",
            "Narrow beam options for accent",
            "Flexible track mounting",
            "Low heat emission protects merchandise",
            "Dimming for ambiance control"
        ],
        "recommended_categories": [
            {"name": "Track Lights", "slug": "track-lights", "description": "Adjustable accent lighting for displays"},
            {"name": "Spot Lights", "slug": "spot-lights", "description": "Focused product highlighting"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Architectural perimeter lighting"},
            {"name": "Magnetic Systems", "slug": "magnetic-systems", "description": "Modular reconfigurable lighting"}
        ],
        "featured_collections": ["LB PRO", "LUMIARC", "LUMIINDOOR"],
        "typical_requirements": "750-1000 lux @ display, CRI>95, Multiple beam angles",
        "display_order": 2,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "hospitality",
        "slug": "hospitality",
        "name": "HOSPITALITY",
        "tagline": "Ambient atmosphere creation",
        "hero_image": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=1600&q=85",
        "description": "Craft unforgettable guest experiences through expertly designed lighting that sets the mood and elevates ambiance. Our hospitality solutions balance functional requirements with atmospheric design, creating spaces that guests remember. From hotel lobbies to restaurants, bars to spa environments, LUMIBRIGHT systems offer precise dimming control and warm color temperatures that enhance comfort and intimacy. Decorative fixtures provide signature aesthetics, while hidden architectural lighting creates depth and drama. Our robust commercial-grade construction ensures reliability in demanding 24/7 environments, while sophisticated controls enable scene programming for different times of day.",
        "key_benefits": [
            "Warm white options (2200K-3000K)",
            "Smooth dimming to 1%",
            "Decorative statement pieces",
            "Robust 24/7 operation",
            "Scene programming capabilities"
        ],
        "recommended_categories": [
            {"name": "Pendant Lights", "slug": "pendant-lights", "description": "Statement lighting for dining and bars"},
            {"name": "Wall Lights", "slug": "wall-lights", "description": "Ambient illumination and wayfinding"},
            {"name": "Downlights", "slug": "downlights", "description": "General ambient lighting"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Cove and architectural lighting"}
        ],
        "featured_collections": ["LUMIARC", "LUMIDECO", "LUMIINDOOR"],
        "typical_requirements": "200-300 lux ambient, CRI>90, Warm white spectrum",
        "display_order": 3,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "residential",
        "slug": "residential",
        "name": "RESIDENTIAL",
        "tagline": "Luxury home lighting",
        "hero_image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=1600&q=85",
        "description": "Elevate residential interiors with lighting solutions that combine elegance, comfort, and intelligent control. Our residential portfolio offers homeowners and designers a curated selection of fixtures that enhance daily living while adding architectural interest. From subtle recessed downlights to dramatic pendant features, each product is selected for aesthetic refinement and enduring quality. Smart home integration enables intuitive control via app or voice, while circadian lighting supports natural sleep-wake cycles. Energy-efficient LED technology reduces running costs without compromising on warmth or ambiance. Perfect for luxury apartments, private villas, renovations, and new builds seeking specification-grade illumination.",
        "key_benefits": [
            "Designer aesthetic options",
            "Smart home integration",
            "Circadian lighting support",
            "Ultra-quiet operation",
            "Premium finishes and materials"
        ],
        "recommended_categories": [
            {"name": "Downlights", "slug": "downlights", "description": "Discreet ambient and accent lighting"},
            {"name": "Pendant Lights", "slug": "pendant-lights", "description": "Decorative statement pieces"},
            {"name": "Track Systems", "slug": "track-systems", "description": "Gallery and artwork lighting"},
            {"name": "Wall Lights", "slug": "wall-lights", "description": "Decorative and reading lights"}
        ],
        "featured_collections": ["LUMIARC", "LUMIDECO", "LB PRO"],
        "typical_requirements": "100-300 lux per room, CRI>90, Warm white 2700-3000K",
        "display_order": 4,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "education",
        "slug": "education",
        "name": "EDUCATION",
        "tagline": "Learning-focused environments",
        "hero_image": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?w=1600&q=85",
        "description": "Support learning excellence with lighting solutions designed specifically for educational environments. Our education-focused systems deliver consistent, comfortable illumination that reduces eye fatigue and supports concentration across classrooms, lecture halls, libraries, and laboratories. Compliance with educational lighting standards is built-in, ensuring proper lux levels and uniformity. Robust construction withstands the demands of high-traffic environments, while intuitive controls enable teachers to adjust lighting for different activities—from presentations to group work. Energy-efficient operation and long lifespans minimize maintenance disruption and lifecycle costs for institutions.",
        "key_benefits": [
            "Meets educational standards (EN 12464)",
            "Flicker-free for concentration",
            "Robust vandal-resistant design",
            "Easy classroom controls",
            "Low maintenance requirements"
        ],
        "recommended_categories": [
            {"name": "Panel Lights", "slug": "panel-lights", "description": "Uniform classroom illumination"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Continuous lighting for corridors"},
            {"name": "Downlights", "slug": "downlights", "description": "Focused lighting for reading areas"},
            {"name": "Industrial Lights", "slug": "industrial-lights", "description": "High-output lighting for halls and gyms"}
        ],
        "featured_collections": ["LUMISYS", "LB PRO", "LUMIINDOOR"],
        "typical_requirements": "300-500 lux, CRI>80, UGR<19, IP20+",
        "display_order": 5,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "healthcare",
        "slug": "healthcare",
        "name": "HEALTHCARE",
        "tagline": "Clinical precision lighting",
        "hero_image": "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=1600&q=85",
        "description": "Deliver patient-centered care with lighting systems engineered for clinical precision and healing environments. Our healthcare solutions meet rigorous medical standards while supporting staff efficiency and patient wellbeing. From surgical suites to patient rooms, diagnostic areas to public spaces, each fixture is specified for hygiene, reliability, and appropriate light quality. Antibacterial finishes, easy-clean surfaces, and sealed construction ensure infection control compliance. Tunable white systems support circadian health in patient rooms, while high CRI ensures accurate color assessment for clinical procedures. Emergency backup integration and robust operation ensure continuous service in critical environments.",
        "key_benefits": [
            "Medical-grade hygiene standards",
            "Tunable white for patient wellbeing",
            "High CRI for color accuracy",
            "Emergency backup integration",
            "Antibacterial surface finishes"
        ],
        "recommended_categories": [
            {"name": "Panel Lights", "slug": "panel-lights", "description": "Cleanroom-compatible ceiling lighting"},
            {"name": "Downlights", "slug": "downlights", "description": "General ward and corridor lighting"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Examination room task lighting"},
            {"name": "Wall Lights", "slug": "wall-lights", "description": "Patient room bedside lighting"}
        ],
        "featured_collections": ["LUMISYS", "LB PRO", "LUMIINDOOR"],
        "typical_requirements": "500-1000 lux clinical areas, CRI>90, IP54+, Medical certification",
        "display_order": 6,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "industrial",
        "slug": "industrial",
        "name": "INDUSTRIAL",
        "tagline": "Robust high-output solutions",
        "hero_image": "https://images.unsplash.com/photo-1565008576549-57569a49371d?w=1600&q=85",
        "description": "Power demanding industrial environments with lighting systems built for extreme conditions and maximum output. Our industrial range delivers exceptional lumen packages, wide-area coverage, and bulletproof reliability for warehouses, manufacturing facilities, logistics centers, and heavy industry. Robust die-cast construction, impact-resistant lenses, and IP65+ ratings ensure operation in challenging environments with dust, moisture, and temperature extremes. High-bay configurations provide uniform illumination at heights up to 20 meters, while intelligent controls enable zone management and energy optimization across large facilities. Long lifespans and reduced maintenance requirements minimize downtime and operational costs.",
        "key_benefits": [
            "High lumen output (up to 30,000lm)",
            "IP65-IP67 environmental protection",
            "Wide operating temperature range",
            "Impact-resistant IK08+ construction",
            "5-10 year warranty coverage"
        ],
        "recommended_categories": [
            {"name": "Industrial Lights", "slug": "industrial-lights", "description": "High-bay and low-bay warehouse lighting"},
            {"name": "Flood Lights", "slug": "flood-lights", "description": "Perimeter and yard illumination"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Production line task lighting"},
            {"name": "Panel Lights", "slug": "panel-lights", "description": "Clean room and facility lighting"}
        ],
        "featured_collections": ["LUMIPRO", "LUMISYS", "LUMIOUTDOOR"],
        "typical_requirements": "200-500 lux, IP65+, IK08+, Wide temperature range",
        "display_order": 7,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "outdoor",
        "slug": "outdoor",
        "name": "OUTDOOR",
        "tagline": "Exterior architectural lighting",
        "hero_image": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1600&q=85",
        "description": "Illuminate outdoor spaces with weatherproof systems engineered for beauty, durability, and performance. Our outdoor portfolio transforms facades, landscapes, pathways, and architectural features with precision optics and robust construction. From subtle accent lighting to powerful floodlighting, each fixture withstands environmental extremes while delivering consistent output year after year. Marine-grade finishes resist corrosion in coastal locations, while advanced thermal management ensures stable operation from -40°C to +50°C. Sophisticated controls enable programming of dynamic scenes, seasonal adjustments, and integration with security and landscape management systems for comprehensive outdoor illumination strategies.",
        "key_benefits": [
            "IP65-IP68 weatherproof ratings",
            "UV-resistant materials",
            "Corrosion-resistant finishes",
            "Extreme temperature operation",
            "Long-life LED modules (100,000h)"
        ],
        "recommended_categories": [
            {"name": "Flood Lights", "slug": "flood-lights", "description": "Building and facade illumination"},
            {"name": "Inground Lights", "slug": "inground-lights", "description": "Pathway and uplighting"},
            {"name": "Bollard Lights", "slug": "bollard-lights", "description": "Pathway and perimeter lighting"},
            {"name": "Wall Lights", "slug": "wall-lights", "description": "Entrance and facade accent lighting"}
        ],
        "featured_collections": ["LUMIOUTDOOR", "LUMIPRO", "LUMIBRICK"],
        "typical_requirements": "20-150 lux pathways, IP65+, IK08+, UV-stable",
        "display_order": 8,
        "created_at": datetime.now(timezone.utc)
    },
    {
        "application_id": "museum-gallery",
        "slug": "museum-gallery",
        "name": "MUSEUM & GALLERY",
        "tagline": "Artwork preservation lighting",
        "hero_image": "https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=1600&q=85",
        "description": "Showcase art and artifacts with museum-grade lighting that balances visual impact with conservation requirements. Our gallery solutions deliver exceptional color rendering (CRI 98+, R9>90) to reveal artwork as artists intended, while minimizing harmful UV and IR radiation that accelerates degradation. Precision beam angles and anti-glare optics eliminate reflections on glazed surfaces. Track-mounted systems offer three-dimensional flexibility for exhibitions that change, while discrete recessed fixtures provide permanent gallery illumination. Dimming capabilities enable light level management to meet conservation targets, and our documentation includes photometric data and spectral analysis for curatorial approval.",
        "key_benefits": [
            "Museum-grade CRI 98+",
            "Zero UV/IR emission",
            "Precise beam control (6°-60°)",
            "Minimal heat generation",
            "Conservation-friendly output"
        ],
        "recommended_categories": [
            {"name": "Track Systems", "slug": "track-systems", "description": "Flexible exhibition lighting"},
            {"name": "Spot Lights", "slug": "spot-lights", "description": "Precision artwork highlighting"},
            {"name": "Linear Systems", "slug": "linear-systems", "description": "Display case lighting"},
            {"name": "Downlights", "slug": "downlights", "description": "General gallery ambient lighting"}
        ],
        "featured_collections": ["LUMIARC", "LB PRO", "LUMIINDOOR"],
        "typical_requirements": "150-300 lux, CRI>98, R9>90, UV-free, Dimmable",
        "display_order": 9,
        "created_at": datetime.now(timezone.utc)
    }
]

# Insert applications
result = db.applications.insert_many(applications)
print(f"✓ Seeded {len(result.inserted_ids)} applications")

# Verify
for app in db.applications.find({}, {"_id": 0, "name": 1, "slug": 1, "recommended_categories": 1}):
    cat_count = len(app.get('recommended_categories', []))
    print(f"  - {app['name']}: {cat_count} categories")

print(f"\n✅ Total applications in database: {db.applications.count_documents({})}")
