"""
Seed Projects Database with Quality Case Studies
"""
import asyncio
import os
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv
import uuid

load_dotenv()

client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

PROJECTS = [
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'the-westminster-hotel-london',
        'title': 'The Westminster Hotel',
        'excerpt': 'Luxury 5-star hotel lobby transformation with LUMI ARC architectural lighting creating dramatic ambient lighting and accent illumination',
        'location': 'London, United Kingdom',
        'sector': 'Hospitality',
        'hero_image': 'https://images.unsplash.com/photo-1758193783649-13371d7fb8dd?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1758193783649-13371d7fb8dd?w=1200&q=90',
            'https://images.unsplash.com/photo-1600607687644-c7171b42498f?w=1200&q=90',
            'https://images.unsplash.com/photo-1768396747960-ae6ba3c855bc?w=1200&q=90'
        ],
        'content': '''The Westminster Hotel required a complete lighting redesign to create an elegant, welcoming atmosphere in their grand lobby. We specified LUMI ARC recessed downlights for ambient illumination, complemented by LUMI DECO pendant fixtures over the reception area. Track-mounted accent lights highlight artwork and architectural features. The result is a sophisticated lighting scheme that enhances the luxury experience while maintaining energy efficiency with our LED solutions.''',
        'products_used': ['LUMI ARC', 'LUMI DECO'],
        'lighting_designer': 'Illuminate Studio',
        'architect': 'Foster + Partners',
        'year_completed': 2024,
        'total_fixtures': 180,
        'energy_savings': '65%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'silicon-valley-tech-campus',
        'title': 'Silicon Valley Tech Campus',
        'excerpt': 'Modern office campus featuring LUMI FLEX linear systems and LUMI TRONIX smart drivers for dynamic, human-centric workplace lighting',
        'location': 'San Francisco, USA',
        'sector': 'Workplace',
        'hero_image': 'https://images.unsplash.com/photo-1770993151375-0dee97eda931?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1770993151375-0dee97eda931?w=1200&q=90',
            'https://images.unsplash.com/photo-1740933084056-078fac872bff?w=1200&q=90',
            'https://images.unsplash.com/photo-1770992225308-154250075727?w=1200&q=90'
        ],
        'content': '''A state-of-the-art technology campus required flexible, intelligent lighting for collaborative workspaces. Our LUMI FLEX linear LED systems provide uniform task illumination, while LUMI TRONIX smart drivers enable tunable white light that adjusts throughout the day to support circadian rhythms. Track-mounted accent lights in meeting rooms offer flexibility for reconfigurable spaces.''',
        'products_used': ['LUMI FLEX', 'LUMI TRONIX'],
        'lighting_designer': 'Arup Lighting',
        'architect': 'Gensler',
        'year_completed': 2025,
        'total_fixtures': 450,
        'energy_savings': '72%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'paris-luxury-retail-gallery',
        'title': 'Paris Luxury Retail Gallery',
        'excerpt': 'Premium shopping destination illuminated with LUMI ARC track systems and LUMI DECO statement pendants for dramatic retail lighting',
        'location': 'Paris, France',
        'sector': 'Retail',
        'hero_image': 'https://images.unsplash.com/photo-1758448500717-2e4bcd79108b?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1758448500717-2e4bcd79108b?w=1200&q=90',
            'https://images.unsplash.com/photo-1714206466568-4bc91251252a?w=1200&q=90',
            'https://images.unsplash.com/photo-1764795850238-7a024db5e3ee?w=1200&q=90'
        ],
        'content': '''A luxury retail space demanded versatile lighting that highlights merchandise while creating an upscale ambiance. LUMI ARC track-mounted spotlights provide precise accent lighting for displays, adjustable to changing layouts. LUMI DECO pendant fixtures create visual interest in circulation areas. The lighting design enhances product presentation and encourages browsing.''',
        'products_used': ['LUMI ARC', 'LUMI DECO'],
        'lighting_designer': 'Lighting Design International',
        'architect': 'Herzog & de Meuron',
        'year_completed': 2024,
        'total_fixtures': 280,
        'energy_savings': '68%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'dubai-fine-dining-restaurant',
        'title': 'Zephyr Fine Dining',
        'excerpt': 'Intimate fine dining restaurant featuring LUMI DECO suspended pendants and LUMI ARC wall washers for warm, elegant ambiance',
        'location': 'Dubai, UAE',
        'sector': 'Bars & Restaurants',
        'hero_image': 'https://images.unsplash.com/photo-1760662435569-84a4fb1fa407?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1760662435569-84a4fb1fa407?w=1200&q=90'
        ],
        'content': '''An upscale dining venue required sophisticated lighting to create intimacy without sacrificing visibility. Custom LUMI DECO pendant lights over each table provide focused task lighting with dimming control. LUMI ARC wall washers create soft ambient illumination on textured walls. The lighting creates distinct zones while maintaining a cohesive, elegant atmosphere.''',
        'products_used': ['LUMI DECO', 'LUMI ARC'],
        'lighting_designer': 'Studio N',
        'architect': 'Zaha Hadid Architects',
        'year_completed': 2024,
        'total_fixtures': 95,
        'energy_savings': '58%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'malibu-beach-residence',
        'title': 'Malibu Beach Residence',
        'excerpt': 'Contemporary coastal home with LUMI INDOOR recessed lighting, LUMI OUTDOOR landscape fixtures, and LUMI DECO decorative pendants',
        'location': 'Los Angeles, USA',
        'sector': 'Residential',
        'hero_image': 'https://images.unsplash.com/photo-1761499102697-17f54b78fba2?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1761499102697-17f54b78fba2?w=1200&q=90',
            'https://images.unsplash.com/photo-1765767056681-9583b29007cf?w=1200&q=90'
        ],
        'content': '''A modern oceanfront residence showcasing integrated lighting throughout. LUMI INDOOR recessed downlights provide clean ambient lighting in living spaces. LUMI OUTDOOR spike-mounted fixtures illuminate landscape features and pathways. LUMI DECO pendants add sculptural elegance to the dining area. Smart controls enable scene setting for entertaining and relaxation.''',
        'products_used': ['LUMI INDOOR', 'LUMI OUTDOOR', 'LUMI DECO'],
        'lighting_designer': 'Resident Design',
        'architect': 'Richard Meier & Partners',
        'year_completed': 2025,
        'total_fixtures': 120,
        'energy_savings': '70%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'tokyo-hotel-corridor',
        'title': 'Sakura Hotel Tokyo',
        'excerpt': 'Boutique hotel featuring LUMI INDOOR wall-mounted fixtures and LUMI BRICK recessed path lights creating serene corridor lighting',
        'location': 'Tokyo, Japan',
        'sector': 'Hospitality',
        'hero_image': 'https://images.unsplash.com/photo-1768396747960-ae6ba3c855bc?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1768396747960-ae6ba3c855bc?w=1200&q=90'
        ],
        'content': '''A minimalist Japanese hotel required understated lighting that guides guests while creating tranquility. LUMI BRICK floor-recessed lights define the path along corridors. LUMI INDOOR wall-mounted sconces provide soft ambient lighting. The result is a serene, spa-like atmosphere throughout the guest floors.''',
        'products_used': ['LUMI INDOOR', 'LUMI BRICK'],
        'lighting_designer': 'YamagiWa Design',
        'architect': 'Kengo Kuma',
        'year_completed': 2024,
        'total_fixtures': 340,
        'energy_savings': '62%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'milan-fashion-boutique',
        'title': 'Milano Fashion Boutique',
        'excerpt': 'High-end fashion store with LUMI ARC track lighting and LUMI INDOOR ceiling fixtures creating dynamic retail illumination',
        'location': 'Milan, Italy',
        'sector': 'Retail',
        'hero_image': 'https://images.unsplash.com/photo-1714206466568-4bc91251252a?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1714206466568-4bc91251252a?w=1200&q=90'
        ],
        'content': '''A high-fashion boutique required flexible, gallery-quality lighting. LUMI ARC track-mounted spotlights with adjustable beam angles highlight merchandise and mannequins. LUMI INDOOR recessed downlights provide uniform ambient light. All fixtures use high CRI LEDs to accurately render fabric colors and textures.''',
        'products_used': ['LUMI ARC', 'LUMI INDOOR'],
        'lighting_designer': 'iGuzzini',
        'architect': 'OMA',
        'year_completed': 2024,
        'total_fixtures': 165,
        'energy_savings': '65%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'berlin-collaborative-workspace',
        'title': 'Berlin Co-Working Hub',
        'excerpt': 'Modern collaborative workspace with LUMI FLEX linear systems and LUMI INDOOR magnetic track lights for flexible, productive environments',
        'location': 'Berlin, Germany',
        'sector': 'Workplace',
        'hero_image': 'https://images.unsplash.com/photo-1740933084077-edca148dbd5a?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1740933084077-edca148dbd5a?w=1200&q=90'
        ],
        'content': '''A flexible co-working space needed adaptable lighting for diverse work modes. LUMI FLEX continuous linear systems deliver uniform task lighting over desks. LUMI INDOOR magnetic track spotlights in collaboration areas can be repositioned as spaces evolve. Tunable white technology supports focus and creativity throughout the day.''',
        'products_used': ['LUMI FLEX', 'LUMI INDOOR'],
        'lighting_designer': 'Licht Kunst Licht',
        'architect': 'MVRDV',
        'year_completed': 2025,
        'total_fixtures': 220,
        'energy_savings': '75%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'singapore-waterfront-plaza',
        'title': 'Marina Bay Waterfront Plaza',
        'excerpt': 'Public plaza featuring LUMI OUTDOOR pole-mounted fixtures, LUMI BRICK floor-recessed path lights, and LUMI VILLE facade lighting',
        'location': 'Singapore',
        'sector': 'Workplace',
        'hero_image': 'https://images.unsplash.com/photo-1758448721149-aa0ce8e1b2c9?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1758448721149-aa0ce8e1b2c9?w=1200&q=90'
        ],
        'content': '''A waterfront plaza development required robust, weather-resistant lighting for both function and ambiance. LUMI OUTDOOR pole-mounted luminaires provide area lighting for pathways. LUMI BRICK floor-recessed uplights define edges and create architectural accents. LUMI VILLE facade washers illuminate building surfaces. All fixtures are IP65-rated for tropical climate durability.''',
        'products_used': ['LUMI OUTDOOR', 'LUMI BRICK', 'LUMI VILLE'],
        'lighting_designer': 'Lighting Planners Associates',
        'architect': 'Moshe Safdie',
        'year_completed': 2024,
        'total_fixtures': 520,
        'energy_savings': '68%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'soho-cocktail-bar-nyc',
        'title': 'Soho Cocktail Lounge',
        'excerpt': 'Intimate cocktail bar with LUMI DECO custom pendants, LUMI INDOOR wall sconces, and LUMI FLEX cove lighting',
        'location': 'New York, USA',
        'sector': 'Bars & Restaurants',
        'hero_image': 'https://images.unsplash.com/photo-1760662435569-84a4fb1fa407?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1760662435569-84a4fb1fa407?w=1200&q=90'
        ],
        'content': '''An upscale cocktail lounge required moody, layered lighting to create intimacy and drama. LUMI DECO custom pendant fixtures provide focal points above the bar. LUMI INDOOR wall sconces create soft ambient layers. LUMI FLEX LED strips in coves and shelving add architectural emphasis. Dimming controls enable transformation from early evening to late night ambiance.''',
        'products_used': ['LUMI DECO', 'LUMI INDOOR', 'LUMI FLEX'],
        'lighting_designer': 'Focus Lighting',
        'architect': 'AvroKO',
        'year_completed': 2024,
        'total_fixtures': 85,
        'energy_savings': '60%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'barcelona-penthouse',
        'title': 'Barcelona Modernist Penthouse',
        'excerpt': 'Luxury penthouse apartment featuring LUMI INDOOR recessed and track systems, LUMI DECO statement fixtures, and smart lighting control',
        'location': 'Barcelona, Spain',
        'sector': 'Residential',
        'hero_image': 'https://images.unsplash.com/photo-1761499102697-17f54b78fba2?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1761499102697-17f54b78fba2?w=1200&q=90',
            'https://images.unsplash.com/photo-1765767056681-9583b29007cf?w=1200&q=90'
        ],
        'content': '''A historic building penthouse renovation blending contemporary lighting with architectural heritage. LUMI INDOOR recessed fixtures preserve ceiling aesthetics while providing ambient light. LUMI DECO pendants serve as sculptural focal points. LUMI FLEX cove lighting emphasizes vaulted ceilings. Integrated smart controls enable personalized lighting scenes.''',
        'products_used': ['LUMI INDOOR', 'LUMI DECO', 'LUMI FLEX'],
        'lighting_designer': 'Santa & Cole',
        'architect': 'Ricardo Bofill',
        'year_completed': 2025,
        'total_fixtures': 145,
        'energy_savings': '73%',
        'is_featured': False,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    },
    {
        'project_id': str(uuid.uuid4()),
        'slug': 'shanghai-corporate-tower',
        'title': 'Shanghai Financial Tower',
        'excerpt': '60-story office tower with LUMI FLEX, LUMI TRONIX smart controls, and LUMI ARC accent lighting across 120,000 sqm',
        'location': 'Shanghai, China',
        'sector': 'Workplace',
        'hero_image': 'https://images.unsplash.com/photo-1770992225308-154250075727?w=1920&q=90',
        'gallery_images': [
            'https://images.unsplash.com/photo-1770992225308-154250075727?w=1200&q=90',
            'https://images.unsplash.com/photo-1740933084056-078fac872bff?w=1200&q=90'
        ],
        'content': '''One of Asia's largest corporate tower projects featuring comprehensive LUMIBRIGHT lighting. LUMI FLEX continuous runs provide efficient, glare-free task lighting across open-plan floors. LUMI TRONIX intelligent drivers enable building-wide dimming and scheduling. LUMI ARC track systems in executive areas offer flexibility. The installation achieved LEED Platinum certification.''',
        'products_used': ['LUMI FLEX', 'LUMI TRONIX', 'LUMI ARC'],
        'lighting_designer': 'Isometrix Lighting + Design',
        'architect': 'KPF',
        'year_completed': 2024,
        'total_fixtures': 2800,
        'energy_savings': '78%',
        'is_featured': True,
        'published': True,
        'published_at': datetime.now(timezone.utc),
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    }
]

def seed_projects():
    """Seed projects database"""
    # Clear existing projects
    result = db.projects.delete_many({})
    print(f"Cleared {result.deleted_count} existing projects")
    
    # Insert new projects
    db.projects.insert_many(PROJECTS)
    print(f"✓ Inserted {len(PROJECTS)} projects")
    
    # Verify
    count = db.projects.count_documents({"published": True})
    print(f"✓ Total published projects: {count}")

if __name__ == "__main__":
    seed_projects()
    print("\n✓ Projects database seeded successfully!")
