import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { ArrowRight } from 'lucide-react';
import BrandName from '../../components/BrandName';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

// Collections page - 13 sub-brands (renamed from Brands)
export default function Collections() {
  const [collections, setCollections] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCollections();
  }, []);

  const loadCollections = async () => {
    try {
      const data = await api.get('/public/brands');
      // Transform to match expected format
      const transformed = (data || []).map(col => ({
        brand_id: col.brand_id,
        slug: col.slug,
        name: col.name,
        hero_image: col.hero_image || 'https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=800&q=80',
        category_count: col.category_count || 0
      }));
      setCollections(transformed);
    } catch (err) {
      console.error('Failed to load collections:', err);
    } finally {
      setLoading(false);
    }
  };

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Collections', url: 'https://flipbook-gallery-1.preview.emergentagent.com/collections' }
  ]);

  return (
    <>
      <SEO 
        title="Lighting Collections | 13 Professional LED Ranges"
        description="Explore LUMIBRIGHT's 13 lighting collections including LUMI INDOOR, LUMI OUTDOOR, LUMI PRO, and more. Premium LED solutions for commercial, architectural, and residential applications."
        keywords="LED lighting collections, track lighting, downlights, outdoor lighting, architectural lighting, commercial lighting systems"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]">
      {/* Hero Section with Background Image - Minimal Pattern */}
      <section 
        className="relative py-32 text-white text-center overflow-hidden"
        style={{
          backgroundImage: 'url(/hero-banner-5.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        {/* Dark overlay */}
        <div className="absolute inset-0 bg-black/60"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            PRODUCT FAMILIES
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 300}}>{collections.length} </span>
            <span style={{fontWeight: 700}}>COLLECTIONS</span>
          </h1>
          <p className="text-lg text-white/90 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Explore our complete range of LED lighting solutions
          </p>
        </div>
      </section>

      {/* Collections Grid */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-[1600px] mx-auto px-4 md:px-6 lg:px-12">
          {loading ? (
            <div className="flex items-center justify-center py-32">
              <div className="w-10 h-10 border-2 border-black border-t-transparent rounded-full animate-spin" />
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-0.5 bg-white">
              {collections.map((collection) => (
                <Link
                  key={collection.brand_id}
                  to={`/collections/${collection.slug}`}
                  className="group relative aspect-square overflow-hidden bg-gray-100"
                  data-testid={`collection-box-${collection.slug}`}
                >
                  <img
                    src={collection.hero_image}
                    alt={`${collection.name} LED lighting collection - Professional architectural and commercial solutions`}
                    className="w-full h-full object-cover transition-all duration-700"
                    style={{
                      filter: 'grayscale(100%) brightness(0.85) contrast(1.15)'
                    }}
                    loading="lazy"
                    decoding="async"
                  />
                  
                  {/* Dramatic light glow effect on hover - illuminates LED/light parts */}
                  <div 
                    className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                    style={{
                      background: 'radial-gradient(circle at 50% 50%, rgba(255, 235, 180, 0.85) 0%, rgba(255, 220, 120, 0.4) 30%, transparent 65%)',
                      mixBlendMode: 'screen',
                      filter: 'blur(30px)'
                    }}
                  />
                  
                  {/* Secondary glow for more intensity */}
                  <div 
                    className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                    style={{
                      background: 'radial-gradient(circle at 50% 50%, rgba(255, 255, 255, 0.6) 0%, transparent 40%)',
                      mixBlendMode: 'overlay',
                      filter: 'blur(15px)'
                    }}
                  />
                  
                  <div className="absolute inset-0 bg-black/20 group-hover:bg-black/40 transition-colors flex flex-col items-center justify-center p-6">
                    <div className="text-center">
                      <h3 className="text-2xl font-semibold text-white mb-3 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.05em'}}>
                        <BrandName name={collection.name} />
                      </h3>
                      <p className="text-xs text-white/80 uppercase tracking-wider mb-4" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.2em'}}>
                        {collection.category_count} CATEGORIES
                      </p>
                      <div className="flex items-center justify-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity text-white">
                        <span className="text-sm uppercase tracking-wider" style={{letterSpacing: '0.15em'}}>EXPLORE</span>
                        <ArrowRight className="w-4 h-4" />
                      </div>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </section>
    </div>
    </>
  );
}
