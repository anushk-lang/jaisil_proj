import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../../lib/api';
import { ArrowRight, Box } from 'lucide-react';
import BrandName from '../../components/BrandName';

export default function BrandDetail() {
  const { brandSlug } = useParams();
  const [brand, setBrand] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadBrand();
  }, [brandSlug]);

  const loadBrand = async () => {
    try {
      const data = await api.get(`/public/brands/${brandSlug}`);
      setBrand(data);
    } catch (err) {
      console.error('Failed to load brand:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-10 h-10 border-2 border-black border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!brand) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-2">Brand not found</h1>
          <Link to="/products" className="text-blue-600 hover:underline">
            Back to all brands
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Brand Hero */}
      <section className="relative h-[60vh] overflow-hidden">
        <img
          src={brand.hero_image}
          alt={`${brand.name} LED lighting collection hero image - Professional fixtures and systems`}
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent flex items-end">
          <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12 pb-16 w-full">
            <div className="max-w-3xl">
              <p className="text-sm uppercase tracking-widest text-white/80 mb-4 font-display">
                {brand.style === 'ledflex' ? 'LEDFlex Style' : 'DeltaLight Style'}
              </p>
              <h1 className="font-display text-5xl sm:text-6xl text-white mb-6">
                <BrandName name={brand.name} />
              </h1>
              <p className="text-xl text-white/90 mb-8">
                {brand.description}
              </p>
              <div className="flex items-center gap-8 text-white/70 text-sm font-mono">
                <div>
                  <span className="text-3xl font-bold text-white">{brand.categories_with_counts?.length || 0}</span>
                  <span className="ml-2">Categories</span>
                </div>
                <div>
                  <span className="text-3xl font-bold text-white">{brand.total_products || 0}</span>
                  <span className="ml-2">Products</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Categories Grid */}
      <section className="py-20">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="mb-12">
            <h2 className="font-display text-3xl font-bold mb-4">Product Categories</h2>
            <p className="text-gray-600 text-lg">
              Browse our <BrandName name={brand.name} /> collection by category
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {brand.categories_with_counts?.map((category) => (
              <Link
                key={category.slug}
                to={`/products/${brandSlug}/${category.slug}`}
                className="group bg-white border border-gray-200 hover:border-black hover:shadow-lg transition-all duration-300 p-6"
                data-testid={`category-card-${category.slug}`}
              >
                <div className="flex items-start justify-between mb-4">
                  <Box className="w-8 h-8 text-gray-400 group-hover:text-black transition-colors" />
                  <span className="text-xs font-mono text-gray-500">
                    {category.product_count} {category.product_count === 1 ? 'product' : 'products'}
                  </span>
                </div>
                
                <h3 className="font-display text-xl font-semibold mb-2 group-hover:text-gray-600 transition-colors">
                  {category.name}
                </h3>
                
                <div className="flex items-center gap-2 text-sm text-gray-500 group-hover:text-black transition-colors mt-4">
                  <span>View products</span>
                  <ArrowRight className="w-4 h-4" />
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Back CTA */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12 text-center">
          <Link
            to="/products"
            className="inline-flex items-center gap-2 text-gray-600 hover:text-black transition-colors"
          >
            <ArrowRight className="w-4 h-4 rotate-180" />
            <span>Back to all brands</span>
          </Link>
        </div>
      </section>
    </div>
  );
}
