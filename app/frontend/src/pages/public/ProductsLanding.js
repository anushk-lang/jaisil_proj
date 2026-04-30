import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { ArrowRight } from 'lucide-react';
import BrandName from '../../components/BrandName';

export default function ProductsLanding() {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadBrands();
  }, []);

  const loadBrands = async () => {
    try {
      const data = await api.get('/public/brands');
      setBrands(data);
    } catch (err) {
      console.error('Failed to load brands:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Hero */}
      <section className="bg-black text-white py-20">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="max-w-4xl">
            <p className="text-sm uppercase tracking-widest text-white/70 mb-4 font-display">
              LUMIBRIGHT Product Families
            </p>
            <h1 className="font-display text-5xl sm:text-6xl lg:text-7xl font-bold mb-6 leading-tight">
              13 Sub-Brands.<br />
              Infinite Possibilities.
            </h1>
            <p className="text-xl text-white/80 max-w-2xl">
              From indoor architectural lighting to outdoor landscape solutions, 
              explore our comprehensive range of professional LED lighting systems.
            </p>
          </div>
        </div>
      </section>

      {/* Brands Grid */}
      <section className="py-20">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          {loading ? (
            <div className="flex items-center justify-center py-32">
              <div className="w-10 h-10 border-2 border-black border-t-transparent rounded-full animate-spin" />
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {brands.map((brand) => (
                <Link
                  key={brand.brand_id}
                  to={`/products/${brand.slug}`}
                  className="group relative aspect-[4/3] overflow-hidden bg-gray-100 hover:shadow-2xl transition-all duration-500"
                  data-testid={`brand-box-${brand.slug}`}
                >
                  {/* Brand Image */}
                  <img
                    src={brand.hero_image}
                    alt={`${brand.name} LED lighting collection showcase - Modern architectural fixtures`}
                    className="w-full h-full object-cover grayscale group-hover:grayscale-0 group-hover:scale-105 transition-all duration-700"
                  />
                  
                  {/* Overlay with brand name */}
                  <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/40 to-transparent flex flex-col justify-end p-6">
                    <div className="transform translate-y-2 group-hover:translate-y-0 transition-transform duration-300">
                      <h3 className="font-display text-2xl text-white mb-2">
                        <BrandName name={brand.name} />
                      </h3>
                      <p className="text-sm text-white/80 mb-3 line-clamp-2">
                        {brand.tagline}
                      </p>
                      <div className="flex items-center justify-between text-white/60 text-xs font-mono">
                        <span>{brand.category_count} Categories</span>
                        <span>{brand.product_count} Products</span>
                      </div>
                      <div className="flex items-center gap-2 mt-4 text-white opacity-0 group-hover:opacity-100 transition-opacity">
                        <span className="text-sm font-medium">Explore range</span>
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

      {/* Call to Action */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12 text-center">
          <h2 className="font-display text-4xl font-bold mb-6">
            Need help selecting the right lighting?
          </h2>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Our lighting specialists can guide you through our product range 
            and recommend the perfect solution for your project.
          </p>
          <a
            href="mailto:info@lumibright.co.uk"
            className="inline-block px-10 py-4 bg-black text-white font-semibold rounded-lg hover:bg-gray-800 transition-all text-lg"
          >
            Contact Us
          </a>
        </div>
      </section>
    </div>
  );
}
