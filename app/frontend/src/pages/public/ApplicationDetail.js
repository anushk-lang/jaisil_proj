import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Skeleton } from '../../components/ui/skeleton';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';
import { ArrowRight, ExternalLink } from 'lucide-react';
import { getProductUrl } from '../../utils/productUrl';

// Zone configurations with environmental images
const zoneConfigs = {
  office: {
    hero: {
      title: 'Office',
      tagline: 'Human-centric lighting for productivity and wellbeing',
      imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2026/01/LTD_Echo-Project-Development-Office-Dubai-3-864x576.jpg',
      quickSpecs: ['Tunable White', 'UGR <19', 'Circadian', 'Acoustic-Ready']
    },
    zones: [
      {
        id: 'acoustic-panels',
        title: 'Integrated Acoustic Lighting Systems',
        intent: 'Sound-absorbing ceiling panels with embedded LED technology for quiet, comfortable workspaces',
        imageUrl: 'https://images.unsplash.com/photo-1671561038639-d9a20eac6750?w=1600&q=85',
        imagePosition: 'right',
        specs: ['Acoustic Integration', 'Indirect Glow', 'NRC 0.8+'],
        categorySlug: 'panel'
      },
      {
        id: 'cove-indirect',
        title: 'Cove & Indirect Ceiling Lighting',
        intent: 'Architectural LED systems creating soft ambient glow with zero glare for focus work',
        imageUrl: 'https://images.unsplash.com/photo-1770948967436-b517ee12cee2?w=1600&q=85',
        imagePosition: 'left',
        specs: ['Indirect', 'UGR <16', 'Warm Glow'],
        categorySlug: 'linear'
      },
      {
        id: 'open-plan-dubai',
        title: 'Dubai Open Plan - Exposed Ceiling Systems',
        intent: 'Onplan Real Estate Office showcasing exposed structural ceilings with integrated track and pendant lighting',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2026/01/06-on-plan-864x576.jpg',
        imagePosition: 'right',
        specs: ['Layered', 'Track + Pendant', 'Biophilic'],
        categorySlug: 'track-light'
      },
      {
        id: 'collaboration-dubai',
        title: 'UAE Reception - Curved Panels with Concealed LED',
        intent: 'Al Thuriah Sharjah Office featuring sculptural GRC elements with integrated LED wash lighting',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2026/01/AT-Sales-Office_Ground-Floor-Reception-Desk-864x576.jpg',
        imagePosition: 'left',
        specs: ['Concealed LED', 'Warm Glow', 'Sculptural'],
        categorySlug: 'linear'
      }
    ]
  },
  healthcare: {
    hero: {
      title: 'Healthcare',
      tagline: 'Healing environments through human-centric illumination',
      imageUrl: 'https://images.unsplash.com/photo-1751182782142-000e62239d85?w=1600&q=85',
      quickSpecs: ['CRI 95+', 'Circadian', 'Tunable White', 'Low Glare']
    },
    zones: [
      {
        id: 'patient-rooms',
        title: 'Patient Rooms with Circadian Lighting',
        intent: 'Tunable white LED systems adapting throughout the day to support healing and rest cycles',
        imageUrl: 'https://images.unsplash.com/photo-1584884013345-88b9cf247c0c?w=1600&q=85',
        imagePosition: 'right',
        specs: ['100-500 lux', '2700K-5000K', 'Scene Control'],
        categorySlug: 'panel'
      },
      {
        id: 'corridors',
        title: 'Corridors with Indirect Ambient Lighting',
        intent: 'Calming LED ceiling systems reducing stress and providing safe wayfinding',
        imageUrl: 'https://images.unsplash.com/photo-1764345676856-eaf84d541dc9?w=1600&q=85',
        imagePosition: 'left',
        specs: ['200-300 lux', 'Indirect', 'Warm Glow'],
        categorySlug: 'linear'
      },
      {
        id: 'examination',
        title: 'Examination Rooms with Clinical Precision',
        intent: 'High-output shadow-free illumination for accurate diagnostics and procedures',
        imageUrl: 'https://images.unsplash.com/photo-1766299892549-b56b257d1ddd?w=1600&q=85',
        imagePosition: 'right',
        specs: ['1000 lux', 'CRI 97+', 'Shadow-Free'],
        categorySlug: 'panel'
      }
    ]
  },
  retail: {
    hero: {
      title: 'Retail',
      tagline: 'Illuminate products and create compelling shopping experiences',
      imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2021/06/Love-That-Design-THAT-Concept-Store-Dubai-10.jpg',
      quickSpecs: ['CRI 95+', 'Accent Lighting', 'Track Systems', 'Dimmable']
    },
    zones: [
      {
        id: 'accent-track',
        title: 'Track & Accent Lighting for Displays',
        intent: 'THAT Concept Store Dubai showcasing precision spotlights with high CRI for true color rendering',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2021/06/Love-That-Design-THAT-Concept-Store-Dubai-08.jpg',
        imagePosition: 'right',
        specs: ['800-1000 lux', 'Narrow Beam', 'CRI 97+'],
        categorySlug: 'track-light'
      },
      {
        id: 'ambient-general',
        title: 'General Ambient Ceiling Lighting',
        intent: 'Welcoming atmosphere with decorative pendant features and soft ambient glow encouraging browsing',
        imageUrl: 'https://images.unsplash.com/photo-1563359250-880e1021a977?w=1600&q=85',
        imagePosition: 'left',
        specs: ['300-500 lux', 'Warm Tones', 'Layered'],
        categorySlug: 'pendant'
      },
      {
        id: 'storefront',
        title: 'Window & Storefront Display Lighting',
        intent: 'High-impact illumination with adjustable beam control showcasing products and attracting foot traffic',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2021/06/Love-That-Design-THAT-Concept-Store-Dubai-05.jpg',
        imagePosition: 'right',
        specs: ['1000+ lux', 'Adjustable Beam', 'Color Control'],
        categorySlug: 'spot-light'
      }
    ]
  },
  hospitality: {
    hero: {
      title: 'Hospitality',
      tagline: 'Ambient luxury creating memorable guest experiences',
      imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2025/02/Khansaheb-I-Delano-I-45.-Lobby-864x576.jpg',
      quickSpecs: ['Warm Ambiance', 'Dimmable', 'Scene Control', 'CRI 90+']
    },
    zones: [
      {
        id: 'dining-restaurant',
        title: 'Restaurant & Dining with Feature Pendants',
        intent: 'Delano Dubai showcasing dramatic decorative lighting creating intimate dining atmosphere',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2025/02/Khansaheb-I-Delano-I-3.-Tutto-Passa-864x576.jpg',
        imagePosition: 'right',
        specs: ['150-300 lux', 'Warm Dim', 'Feature Lighting'],
        categorySlug: 'pendant'
      },
      {
        id: 'lounge-bar',
        title: 'Lounge & Bar Areas with Accent Lighting',
        intent: 'Rose Bar Delano featuring layered lighting with accent spotlights and ambient ceiling wash',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2025/02/Khansaheb-I-Delano-I-24.-Rose-Bar-864x576.jpg',
        imagePosition: 'left',
        specs: ['100-200 lux', 'Accent Layers', 'Track Systems'],
        categorySlug: 'track-light'
      },
      {
        id: 'guest-rooms',
        title: 'Guest Rooms with Scene Lighting',
        intent: 'Delano suites featuring multi-scene control with bedside reading lights and ambient ceiling glow',
        imageUrl: 'https://www1.lovethatdesign.com/wp-content/uploads/2025/02/Khansaheb-I-Delano-I-18.-2BR-Guest-Suite-531-864x576.jpg',
        imagePosition: 'right',
        specs: ['100-300 lux', '2700K-4000K', 'Scene Presets'],
        categorySlug: 'downlight'
      }
    ]
  },
  residential: {
    hero: {
      title: 'Residential',
      tagline: 'Transform living spaces with intelligent illumination',
      imageUrl: 'https://images.unsplash.com/photo-1755288556498-0aa1eb1f16f3?w=1600&q=85',
      quickSpecs: ['Smart Control', 'Warm Tones', 'Dimmable', 'Scene Setting']
    },
    zones: [
      {
        id: 'living-cove',
        title: 'Living Spaces with Cove Lighting',
        intent: 'Integrated LED cove systems creating soft ambient wash and architectural emphasis',
        imageUrl: 'https://images.unsplash.com/photo-1723641277669-5cedfe665ca3?w=1600&q=85',
        imagePosition: 'right',
        specs: ['200-300 lux', '2700K-3000K', 'Indirect'],
        categorySlug: 'linear'
      },
      {
        id: 'kitchen-task',
        title: 'Kitchen Task & Under-Cabinet Lighting',
        intent: 'Bright uniform illumination for food preparation with layered ambient and task zones',
        imageUrl: 'https://images.unsplash.com/photo-1751806524889-0e52f8d55ec3?w=1600&q=85',
        imagePosition: 'left',
        specs: ['500 lux', 'CRI 90+', 'Under-Cabinet'],
        categorySlug: 'linear'
      },
      {
        id: 'feature-pendants',
        title: 'Statement Pendants & Feature Lighting',
        intent: 'Decorative lighting creating focal points and personal expression in living areas',
        imageUrl: 'https://images.unsplash.com/photo-1772475329856-7c7de908b44e?w=1600&q=85',
        imagePosition: 'right',
        specs: ['Decorative', 'Warm Glow', 'Dimmable'],
        categorySlug: 'pendant'
      }
    ]
  },
  education: {
    hero: {
      title: 'Education',
      tagline: 'Illumination designed for learning and concentration',
      imageUrl: 'https://images.unsplash.com/photo-1739671191237-120292a4527b?w=1600&q=85',
      quickSpecs: ['Flicker-Free', 'CRI 90+', 'Uniform', '500 lux']
    },
    zones: [
      {
        id: 'classrooms',
        title: 'Classrooms with Flicker-Free LED Panels',
        intent: 'Uniform ceiling illumination reducing eye strain and supporting extended focus for students',
        imageUrl: 'https://images.unsplash.com/photo-1727859688237-b77db0146293?w=1600&q=85',
        imagePosition: 'right',
        specs: ['500 lux', 'Flicker-Free', 'CRI 90+'],
        categorySlug: 'panel'
      },
      {
        id: 'library',
        title: 'Libraries with Task & Ambient Layers',
        intent: 'Comfortable dual-layer lighting combining general illumination with focused task lights for reading',
        imageUrl: 'https://images.unsplash.com/photo-1699412767185-67a33d119983?w=1600&q=85',
        imagePosition: 'left',
        specs: ['300-500 lux', 'CRI 90+', 'Layered'],
        categorySlug: 'linear'
      }
    ]
  },
  industrial: {
    hero: {
      title: 'Industrial',
      tagline: 'Robust illumination for demanding work environments',
      imageUrl: 'https://images.unsplash.com/photo-1747085040719-55282cc206b9?w=1600&q=92',
      quickSpecs: ['IP65', 'High Output', 'Emergency Ready', 'Impact Resistant']
    },
    zones: [
      {
        id: 'manufacturing',
        title: 'Manufacturing Floors',
        intent: 'High-output uniform lighting for precision work',
        imageUrl: 'https://images.unsplash.com/photo-1747085040719-55282cc206b9?w=1600&q=92',
        imagePosition: 'right',
        specs: ['500-750 lux', 'IP54', 'CRI 80+'],
        categorySlug: 'highbay'
      },
      {
        id: 'warehouse',
        title: 'Warehouses & Storage',
        intent: 'Energy-efficient illumination for logistics and safety',
        imageUrl: 'https://images.unsplash.com/photo-1715783058277-812b50959e10?w=1600&q=92',
        imagePosition: 'left',
        specs: ['200-400 lux', 'Wide Distribution', 'Motion Sensing'],
        categorySlug: 'highbay'
      }
    ]
  },
  outdoor: {
    hero: {
      title: 'Outdoor',
      tagline: 'Landscape illumination creating safe, beautiful spaces',
      imageUrl: 'https://images.unsplash.com/photo-1764515836698-8cd6cce80c35?w=1600&q=85',
      quickSpecs: ['IP65', 'Weather Resistant', 'Pathway', 'Accent']
    },
    zones: [
      {
        id: 'pathway-bollards',
        title: 'Pathway Lighting & Bollards',
        intent: 'Safe wayfinding with dramatic LED pathway illumination creating ambient glow and visual guidance',
        imageUrl: 'https://images.unsplash.com/photo-1764515836577-dd5bbc81cff4?w=1600&q=85',
        imagePosition: 'right',
        specs: ['20-50 lux', 'IP65', 'Low Glare'],
        categorySlug: 'bollard'
      },
      {
        id: 'landscape-accent',
        title: 'Landscape & Garden Accent Lighting',
        intent: 'Dramatic uplighting and spotlights showcasing architectural elements and natural features',
        imageUrl: 'https://images.unsplash.com/photo-1764515836558-65828594f9e9?w=1600&q=85',
        imagePosition: 'left',
        specs: ['Accent', 'IP67', 'RGBW'],
        categorySlug: 'spot-light'
      }
    ]
  },
  'museum-gallery': {
    hero: {
      title: 'Museum & Gallery',
      tagline: 'Precision illumination protecting and showcasing art',
      imageUrl: 'https://images.unsplash.com/photo-1769971361754-c3dfd578ac0e?w=1600&q=85',
      quickSpecs: ['CRI 95+', 'UV-Free', 'Narrow Beam', 'Dimming']
    },
    zones: [
      {
        id: 'exhibition',
        title: 'Exhibition Track Lighting Systems',
        intent: 'Precision spotlights with narrow beams highlighting artworks while preventing UV damage',
        imageUrl: 'https://images.unsplash.com/photo-1764922168474-8048361bc764?w=1600&q=85',
        imagePosition: 'right',
        specs: ['150-300 lux', 'CRI 97+', 'UV-Free'],
        categorySlug: 'track-light'
      },
      {
        id: 'circulation',
        title: 'Circulation & Ambient Gallery Lighting',
        intent: 'Indirect LED systems creating wayfinding and visual hierarchy without competing with exhibits',
        imageUrl: 'https://images.unsplash.com/photo-1761403692053-4d9a9c0284dc?w=1600&q=85',
        imagePosition: 'left',
        specs: ['100-200 lux', 'Indirect', 'Warm Tones'],
        categorySlug: 'linear'
      }
    ]
  }
};

export default function ApplicationDetailNew() {
  const { applicationSlug } = useParams();
  const navigate = useNavigate();
  const [application, setApplication] = useState(null);
  const [featuredProducts, setFeaturedProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [productsLoading, setProductsLoading] = useState(true);

  const config = zoneConfigs[applicationSlug];

  useEffect(() => {
    loadApplication();
    loadFeaturedProducts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [applicationSlug]);

  const loadApplication = async () => {
    try {
      setLoading(true);
      const data = await api.get(`/public/applications/${applicationSlug}`);
      setApplication(data.application);
    } catch (err) {
      console.error('Failed to load application:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadFeaturedProducts = async () => {
    try {
      setProductsLoading(true);
      const data = await api.get(`/products?application=${applicationSlug}&limit=6`);
      setFeaturedProducts(data.items || []);
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setProductsLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <Skeleton className="h-[70vh] w-full" />
      </div>
    );
  }

  // If no config exists for this application, show a minimal fallback
  if (!config && application) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <div className="max-w-5xl mx-auto px-8 py-20 text-center">
          <h1 className="text-5xl font-bold uppercase mb-4">{application.name}</h1>
          <p className="text-xl text-gray-700 mb-12">{application.tagline}</p>
          <Button 
            onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
            size="lg"
          >
            View All Products
            <ArrowRight className="ml-2 h-5 w-5" />
          </Button>
        </div>
      </div>
    );
  }

  if (!config) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <Skeleton className="h-[70vh] w-full" />
      </div>
    );
  }

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Applications', url: 'https://flipbook-gallery-1.preview.emergentagent.com/applications' },
    { name: config.hero.title, url: `https://flipbook-gallery-1.preview.emergentagent.com/applications/${applicationSlug}` }
  ]);

  return (
    <>
      <SEO 
        title={`${config.hero.title} Lighting | LUMIBRIGHT`}
        description={config.hero.tagline}
        image={config.hero.imageUrl}
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="application-detail-page">
        
        {/* HERO - Minimal, Image-Driven */}
        <section 
          className="relative h-[85vh] overflow-hidden"
          data-testid="application-hero"
          style={{
            backgroundImage: `url(${config.hero.imageUrl})`,
            backgroundSize: 'cover',
            backgroundPosition: 'center'
          }}
        >
          {/* Subtle overlay */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/30 to-transparent"></div>
          
          {/* Minimal content overlay */}
          <div className="absolute inset-0 flex flex-col justify-end">
            <div className="max-w-7xl mx-auto w-full px-8 md:px-12 pb-16 md:pb-20">
              <h1 
                className="text-6xl md:text-7xl lg:text-8xl uppercase text-white mb-6"
                style={{fontFamily: 'Satoshi, system-ui', fontWeight: 700, letterSpacing: '-0.02em'}}
              >
                {config.hero.title}
              </h1>
              <p 
                className="text-xl md:text-2xl text-white/90 mb-10 max-w-3xl italic"
                style={{fontFamily: 'Inter, system-ui', fontWeight: 300, lineHeight: 1.5}}
              >
                {config.hero.tagline}
              </p>
              
              {/* Quick spec chips */}
              <div className="flex flex-wrap gap-3 mb-8">
                {config.hero.quickSpecs.map((spec, idx) => (
                  <Badge 
                    key={idx}
                    variant="secondary"
                    className="bg-white/20 backdrop-blur-sm text-white border-white/30 px-4 py-1.5 text-sm"
                  >
                    {spec}
                  </Badge>
                ))}
              </div>

              {/* CTAs */}
              <div className="flex flex-wrap gap-4">
                <Button 
                  onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
                  size="lg"
                  className="bg-white text-gray-900 hover:bg-white/90"
                  data-testid="hero-view-catalog-btn"
                >
                  View All Products
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* ZONES - Immersive Image Sections */}
        {config.zones.map((zone, idx) => (
          <section 
            key={zone.id}
            className="relative h-[70vh] md:h-[75vh] overflow-hidden"
            data-testid={`zone-section-${zone.id}`}
          >
            {/* Full-width zone image */}
            <img
              src={zone.imageUrl}
              alt={`${zone.title} lighting environment`}
              className="absolute inset-0 w-full h-full object-cover"
            />
            
            {/* Directional overlay based on imagePosition */}
            <div 
              className={`absolute inset-0 ${
                zone.imagePosition === 'left' 
                  ? 'bg-gradient-to-r from-black/80 via-black/40 to-transparent' 
                  : 'bg-gradient-to-l from-black/80 via-black/40 to-transparent'
              }`}
            ></div>
            
            {/* Content overlay */}
            <div 
              className={`absolute inset-0 flex items-center ${
                zone.imagePosition === 'left' ? 'justify-start' : 'justify-end'
              }`}
            >
              <div 
                className={`max-w-2xl px-8 md:px-12 ${
                  zone.imagePosition === 'left' ? 'text-left' : 'text-right'
                }`}
              >
                <h2 
                  className="text-4xl md:text-5xl lg:text-6xl uppercase text-white mb-4"
                  style={{fontFamily: 'Satoshi, system-ui', fontWeight: 700, letterSpacing: '-0.01em'}}
                >
                  {zone.title}
                </h2>
                <p 
                  className="text-lg md:text-xl text-white/90 mb-8 italic"
                  style={{fontFamily: 'Inter, system-ui', fontWeight: 300, lineHeight: 1.6}}
                >
                  {zone.intent}
                </p>
                
                {/* Spec chips */}
                <div className={`flex flex-wrap gap-2 mb-8 ${zone.imagePosition === 'left' ? 'justify-start' : 'justify-end'}`}>
                  {zone.specs.map((spec, specIdx) => (
                    <Badge 
                      key={specIdx}
                      className="bg-white/20 backdrop-blur-sm text-white border-white/30 text-xs px-3 py-1"
                    >
                      {spec}
                    </Badge>
                  ))}
                </div>

                {/* CTA */}
                <Button 
                  onClick={() => navigate(`/products/catalog?application=${applicationSlug}&category=${zone.categorySlug}`)}
                  variant="secondary"
                  className="bg-white/90 text-gray-900 hover:bg-white backdrop-blur-sm"
                  data-testid={`zone-cta-${zone.id}`}
                >
                  View Solutions
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </div>
            </div>
          </section>
        ))}

        {/* FEATURED PRODUCTS - Single Row, Minimal */}
        <section className="py-20 bg-gray-50" data-testid="featured-products-section">
          <div className="max-w-7xl mx-auto px-8 md:px-12">
            <div className="text-center mb-12">
              <h2 
                className="text-3xl md:text-4xl uppercase mb-3"
                style={{fontFamily: 'Satoshi, system-ui', fontWeight: 600}}
              >
                <span className="font-light text-gray-700">Featured </span>
                <span className="font-bold text-gray-900">Solutions</span>
              </h2>
              <p 
                className="text-sm text-gray-600"
                style={{fontFamily: 'Inter, system-ui'}}
              >
                Curated products for {config.hero.title.toLowerCase()} applications
              </p>
            </div>

            {productsLoading ? (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="aspect-square rounded-md" />
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
                {featuredProducts.slice(0, 6).map((product) => (
                  <Link
                    key={product.product_id}
                    to={getProductUrl(product)}
                    className="group bg-white rounded-md overflow-hidden border border-gray-200 hover:border-gray-300 hover:shadow-md transition-all duration-300"
                    data-testid={`featured-product-${product.slug}`}
                  >
                    <div className="aspect-square bg-gray-100 flex items-center justify-center overflow-hidden">
                      {product.image_url ? (
                        <img 
                          src={product.image_url} 
                          alt={product.name}
                          className="w-full h-full object-contain p-4 group-hover:scale-105 transition-transform duration-500"
                        />
                      ) : (
                        <div className="w-full h-full bg-gradient-to-br from-gray-100 to-gray-200"></div>
                      )}
                    </div>
                    <div className="p-3">
                      <p 
                        className="text-xs font-medium text-gray-900 line-clamp-2"
                        style={{fontFamily: 'Inter, system-ui'}}
                      >
                        {product.name}
                      </p>
                    </div>
                  </Link>
                ))}
              </div>
            )}

            {/* View all CTA */}
            <div className="text-center">
              <Button 
                onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
                variant="outline"
                size="lg"
                data-testid="view-all-products-btn"
              >
                View All Products
                <ExternalLink className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </div>
        </section>

      </div>
    </>
  );
}
