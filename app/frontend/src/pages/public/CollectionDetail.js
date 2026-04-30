import React, { useState, useEffect } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Card, CardContent } from '../../components/ui/card';
import { Skeleton } from '../../components/ui/skeleton';
import { ArrowRight, Layers, Lightbulb } from 'lucide-react';
import BrandName from '../../components/BrandName';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function CollectionDetail() {
  const { collectionSlug } = useParams();
  const navigate = useNavigate();
  const [collection, setCollection] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadCollection();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [collectionSlug]);

  const loadCollection = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Fetch brand/collection details
      const brandData = await api.get(`/public/brands/${collectionSlug}`);
      
      if (!brandData) {
        setError('Collection not found');
        setLoading(false);
        return;
      }

      setCollection(brandData);
    } catch (err) {
      console.error('Failed to load collection:', err);
      setError('Failed to load collection details');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <div className="max-w-7xl mx-auto px-6 py-20">
          <Skeleton className="h-48 w-full mb-8" />
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-64" />
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error || !collection) {
    return (
      <div className="min-h-screen bg-white pt-[72px] flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">COLLECTION NOT FOUND</h1>
          <Button onClick={() => navigate('/collections')} variant="outline">
            BACK TO COLLECTIONS
          </Button>
        </div>
      </div>
    );
  }

  // Generate enhanced description using the brand's philosophy
  const enhancedDescription = collection.description || 
    `${collection.name} represents the pinnacle of architectural lighting design, seamlessly blending innovation with aesthetic refinement. Our curated collection features precision-engineered LED solutions that transform spaces through intelligent illumination. From commercial installations to bespoke residential projects, each fixture embodies our commitment to technical excellence and design integrity. Explore our comprehensive range of ${collection.category_count || 4} specialized categories, each crafted to illuminate your vision with uncompromising quality and performance.`;

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Collections', url: 'https://flipbook-gallery-1.preview.emergentagent.com/collections' },
    { name: collection.name, url: `https://flipbook-gallery-1.preview.emergentagent.com/collections/${collection.slug}` }
  ]);

  return (
    <>
      <SEO 
        title={`${collection.name} Collection | Professional LED Lighting`}
        description={`${collection.name}: ${collection.description?.substring(0, 150) || 'Premium LED lighting solutions for architectural and commercial applications'}. View ${collection.category_count || 4} categories with technical specs and instant quotes.`}
        keywords={`${collection.name}, LED ${collection.name.toLowerCase()}, professional lighting, architectural lighting, ${collection.slug}`}
        image={collection.hero_image}
        type="product.group"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="collection-detail-page">
      {/* Hero Section with Background Image */}
      <section 
        className="relative py-32 md:py-40 text-white overflow-hidden"
        style={{
          backgroundImage: `url(${collection.hero_image})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        {/* Dark overlay */}
        <div className="absolute inset-0 bg-black/70"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            PRODUCT COLLECTION
          </p>
          <h1 className="text-6xl sm:text-7xl lg:text-8xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em'}}>
            <BrandName name={collection.name} />
          </h1>
          {collection.tagline && (
            <p className="text-xl text-white/90 max-w-3xl mx-auto leading-relaxed mb-8" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, fontStyle: 'italic'}}>
              {collection.tagline}
            </p>
          )}
          
          {/* Quick stats */}
          <div className="flex justify-center gap-8 mt-8">
            <div>
              <div className="text-3xl font-bold text-white">{(collection.categories_with_counts || collection.categories || []).length}</div>
              <div className="text-xs text-white/70 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>CATEGORIES</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white">{collection.total_products || collection.product_count || '50+'}</div>
              <div className="text-xs text-white/70 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>PRODUCTS</div>
            </div>
          </div>
        </div>
      </section>

      {/* Collection Description */}
      <section className="py-16 bg-gray-50 border-b border-gray-200">
        <div className="max-w-5xl mx-auto px-6">
          <div className="flex items-start gap-4 mb-6">
            <Lightbulb className="w-6 h-6 text-black mt-1" />
            <div>
              <h2 className="text-2xl font-semibold mb-4 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em'}}>
                <span style={{fontWeight: 300}}>ABOUT </span>
                <BrandName name={collection.name} />
              </h2>
              <p className="text-base leading-relaxed text-gray-700" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.8}}>
                {enhancedDescription}
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Categories Grid */}
      <section className="py-16 md:py-20">
        <div className="max-w-7xl mx-auto px-4 md:px-6">
          <div className="mb-10">
            <h2 className="text-3xl font-semibold mb-3 uppercase text-center" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
              <span style={{fontWeight: 300}}>EXPLORE </span>
              <span style={{fontWeight: 700}}>CATEGORIES</span>
            </h2>
            <p className="text-center text-gray-600 text-sm uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>
              {(collection.categories_with_counts || collection.categories || []).length} SPECIALIZED PRODUCT CATEGORIES
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {(collection.categories_with_counts || collection.categories || []).map((category, index) => {
              const categorySlug = typeof category === 'string' 
                ? category.toLowerCase().replace(/\s+/g, '-')
                : category.slug;
              const categoryName = typeof category === 'string' ? category : category.name;
              const productCount = typeof category === 'object' ? category.product_count : 0;
              
              // Use placeholder images for categories
              const categoryImages = [
                'https://images.unsplash.com/photo-1600607687644-c7171b42498f?w=600&q=85',
                'https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=600&q=85',
                'https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?w=600&q=85',
                'https://images.unsplash.com/photo-1630756501347-ef4500bf6eb4?w=600&q=85',
                'https://images.unsplash.com/photo-1716346061641-480253493d94?w=600&q=85',
                'https://images.unsplash.com/photo-1652474149355-34341222e811?w=600&q=85'
              ];
              
              return (
                <Link
                  key={index}
                  to={`/products/catalog?collection=${collectionSlug}&category=${categorySlug}`}
                  className="group"
                  data-testid={`category-card-${categorySlug}`}
                >
                  <Card className="border border-gray-200 hover:border-black transition-all duration-300 overflow-hidden h-full">
                    {/* Category Image */}
                    <div className="aspect-[4/3] bg-gray-100 overflow-hidden relative">
                      <img
                        src={categoryImages[index % categoryImages.length]}
                        alt={`${categoryName} category - ${collection.name} LED lighting products and fixtures`}
                        className="w-full h-full object-cover grayscale group-hover:grayscale-0 group-hover:scale-105 transition-all duration-500"
                      />
                      <div className="absolute inset-0 bg-black/20 group-hover:bg-black/40 transition-colors" />
                      
                      {/* Category Icon Overlay */}
                      <div className="absolute top-4 right-4">
                        <Layers className="w-5 h-5 text-white" />
                      </div>
                    </div>
                    
                    {/* Category Info */}
                    <CardContent className="p-5">
                      <h3 className="text-lg font-semibold mb-2 uppercase group-hover:text-black transition-colors" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em'}}>
                        {categoryName}
                      </h3>
                      <div className="flex items-center justify-between">
                        <span className="text-xs text-gray-500 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui'}}>
                          {productCount > 0 ? `${productCount} Products` : 'View Products'}
                        </span>
                        <ArrowRight className="w-4 h-4 text-gray-400 group-hover:text-black group-hover:translate-x-1 transition-all" />
                      </div>
                    </CardContent>
                  </Card>
                </Link>
              );
            })}
          </div>

          {/* View All Products CTA */}
          <div className="mt-12 text-center">
            <Link 
              to={`/products/catalog?collection=${collectionSlug}`}
              data-testid="view-all-collection-link"
            >
              <Button
                size="lg"
                className="uppercase tracking-wider font-semibold"
                data-testid="view-all-products-btn"
              >
                VIEW ALL <BrandName name={collection.name} /> PRODUCTS
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
    </>
  );
}
