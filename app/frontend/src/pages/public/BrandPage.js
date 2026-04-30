import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { ArrowRight } from 'lucide-react';

export default function Brands() {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadBrands();
  }, []);

  const loadBrands = async () => {
    try {
      const data = await api.get('/public/filters');
      setBrands(data.brands || []);
    } catch (err) {
      console.error('Failed to load brands');
    } finally {
      setLoading(false);
    }
  };

  // Editorial brand content (different from products!)
  const brandStories = {
    'Default Brand': {
      story: 'A legacy of illumination excellence',
      description: 'For over two decades, delivering precision-engineered lighting solutions that transform architectural spaces.',
      hero: 'https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=1600&q=90'
    }
  };

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Hero - Editorial Style */}
      <section className="relative h-[60vh] overflow-hidden">
        <img
          src="https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=1920&q=90"
          alt="Brands"
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent flex items-end">
          <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12 pb-16 w-full">
            <div className="max-w-3xl">
              <p className="text-sm uppercase tracking-widest text-white/80 mb-4 font-display">Our Partners</p>
              <h1 className="font-display text-5xl sm:text-6xl font-bold text-white mb-6">
                Lighting Brands<br />We Trust
              </h1>
              <p className="text-xl text-white/90 font-editorial italic">
                Curated partnerships with world-leading lighting manufacturers
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Brands Timeline - Editorial Layout */}
      <section className="py-20">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="space-y-32">
            {loading ? (
              <div className="text-center py-20">
                <div className="w-8 h-8 border-2 border-black border-t-transparent rounded-full animate-spin mx-auto" />
              </div>
            ) : brands.length === 0 ? (
              <div className="text-center py-20">
                <p className="text-gray-500">No brands available</p>
              </div>
            ) : (
              brands.map((brand, index) => {
                const story = brandStories[brand] || brandStories['Default Brand'];
                const isEven = index % 2 === 0;
                
                return (
                  <div key={brand} className={`grid grid-cols-1 lg:grid-cols-2 gap-12 items-center ${!isEven ? 'lg:flex-row-reverse' : ''}`}>
                    {/* Image */}
                    <div className={`${!isEven ? 'lg:order-2' : ''}`}>
                      <div className="aspect-[4/3] rounded-2xl overflow-hidden shadow-xl">
                        <img
                          src={story.hero}
                          alt={brand}
                          className="w-full h-full object-cover"
                        />
                      </div>
                    </div>

                    {/* Content - Editorial Style */}
                    <div className={`space-y-6 ${!isEven ? 'lg:order-1' : ''}`}>
                      <div>
                        <p className="text-sm uppercase tracking-widest text-gray-400 mb-3">Brand Story</p>
                        <h2 className="font-display text-4xl sm:text-5xl font-bold mb-4">
                          {brand}
                        </h2>
                        <p className="text-2xl font-editorial italic text-gray-600 mb-6">
                          {story.story}
                        </p>
                      </div>
                      <p className="text-lg text-gray-600 leading-relaxed">
                        {story.description}
                      </p>
                      <div className="flex flex-col sm:flex-row gap-4 pt-4">
                        <Link to={`/catalog?brand=${encodeURIComponent(brand)}`}>
                          <button className="px-8 py-3 bg-black text-white font-semibold rounded-lg hover:bg-gray-800 transition-all flex items-center gap-2">
                            View Products <ArrowRight className="w-4 h-4" />
                          </button>
                        </Link>
                        <Link to={`/projects?brand=${encodeURIComponent(brand)}`}>
                          <button className="px-8 py-3 border-2 border-black text-black font-semibold rounded-lg hover:bg-black hover:text-white transition-all">
                            Case Studies
                          </button>
                        </Link>
                      </div>
                      
                      {/* Brand Stats */}
                      <div className="grid grid-cols-3 gap-6 pt-6 border-t border-gray-200">
                        <div>
                          <div className="text-3xl font-bold mb-1">50+</div>
                          <div className="text-sm text-gray-500">Products</div>
                        </div>
                        <div>
                          <div className="text-3xl font-bold mb-1">15</div>
                          <div className="text-sm text-gray-500">Projects</div>
                        </div>
                        <div>
                          <div className="text-3xl font-bold mb-1">10yr</div>
                          <div className="text-sm text-gray-500">Partnership</div>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-[1400px] mx-auto px-6 sm:px-8 lg:px-12 text-center">
          <h2 className="font-display text-4xl font-bold mb-6">
            Can't find what you need?
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Our team can help you select the perfect lighting solution
          </p>
          <Link to="/catalog">
            <button className="px-10 py-4 bg-black text-white font-semibold rounded-lg hover:bg-gray-800 transition-all text-lg">
              Browse Full Catalogue
            </button>
          </Link>
        </div>
      </section>
    </div>
  );
}
