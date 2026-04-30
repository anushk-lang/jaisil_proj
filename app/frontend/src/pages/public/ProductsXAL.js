import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { ChevronRight } from 'lucide-react';

export default function ProductsXAL() {
  // XAL-style category structure
  const categories = [
    {
      id: 1,
      name: 'Ceiling luminaires',
      image: '/category-ceiling-luminaires.png',
      slug: 'ceiling-luminaires',
      subcategories: ['Recessed', 'Semi-recessed', 'Surface mounted', 'Suspended']
    },
    {
      id: 2,
      name: 'Wallwasher',
      image: '/category-wallwasher.png',
      slug: 'wallwasher',
      subcategories: ['Linear', 'Adjustable', 'Recessed']
    },
    {
      id: 3,
      name: 'Ceiling spotlights',
      image: '/category-ceiling-spotlights.png',
      slug: 'ceiling-spotlights',
      subcategories: ['Fixed', 'Adjustable', 'Gimbal', 'Track-mounted']
    },
    {
      id: 4,
      name: 'Wall luminaires',
      image: '/category-wall-luminaires.png',
      slug: 'wall-luminaires',
      subcategories: ['Recessed', 'Surface mounted', 'Decorative']
    },
    {
      id: 5,
      name: 'Track-mounted spotlights',
      image: '/category-track-spotlights.png',
      slug: 'track-spotlights',
      subcategories: ['1-Phase', '3-Phase', 'Magnetic', 'Fixtures']
    },
    {
      id: 6,
      name: 'Profile & system luminaires',
      image: '/category-profile-systems.png',
      slug: 'profile-systems',
      subcategories: ['Linear profiles', 'Corner profiles', 'Suspended systems', 'Recessed systems']
    },
    {
      id: 7,
      name: 'Free-standing luminaires',
      image: '/category-free-standing.png',
      slug: 'free-standing',
      subcategories: ['Floor lamps', 'Table lamps', 'Task lights']
    },
    {
      id: 8,
      name: 'Showcase lighting',
      image: '/category-showcase-lighting.png',
      slug: 'showcase-lighting',
      subcategories: ['Display', 'Museum', 'Retail', 'Cabinet']
    },
    {
      id: 9,
      name: 'Acoustic lighting',
      image: '/category-acoustic-lighting.png',
      slug: 'acoustic-lighting',
      subcategories: ['Panels', 'Suspended', 'Baffles', 'Clouds']
    },
    {
      id: 10,
      name: 'Outdoor lighting IP44-IP65',
      image: '/category-outdoor-lighting.png',
      slug: 'outdoor-lighting',
      subcategories: ['Wall mounted', 'Pole', 'Ground recessed', 'Bollards']
    }
  ];

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Hero Section */}
      <section className="py-20 bg-gray-50 text-center">
        <div className="max-w-7xl mx-auto px-6">
          <p className="text-xs uppercase tracking-widest text-gray-400 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            PRODUCT CATEGORIES
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 400}}>DISCOVER THE </span>
            <span style={{fontWeight: 700}}>FAMILIES</span>
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Explore our comprehensive range of architectural LED lighting solutions organized by product type and installation method.
          </p>
        </div>
      </section>

      {/* Main Categories Grid - XAL Style */}
      <section className="py-16">
        <div className="max-w-7xl mx-auto px-6">
          {/* Top Row (5 categories) */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-8 mb-16">
            {categories.slice(0, 5).map(category => (
              <Link
                key={category.id}
                to={`/products/category/${category.slug}`}
                className="group text-center"
                data-testid={`category-${category.slug}`}
              >
                {/* Product Image */}
                <div className="aspect-square bg-gray-100 mb-4 overflow-hidden flex items-center justify-center p-8">
                  <img
                    src={category.image}
                    alt={category.name}
                    className="w-full h-full object-contain group-hover:scale-105 transition-transform duration-500"
                  />
                </div>
                
                {/* Category Name */}
                <h3 className="text-base font-normal group-hover:underline transition-all" style={{fontFamily: 'system-ui', letterSpacing: '0.01em'}}>
                  {category.name}
                </h3>
              </Link>
            ))}
          </div>

          {/* Bottom Row (5 categories) */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-8">
            {categories.slice(5, 10).map(category => (
              <Link
                key={category.id}
                to={`/products/category/${category.slug}`}
                className="group text-center"
                data-testid={`category-${category.slug}`}
              >
                {/* Product Image */}
                <div className="aspect-square bg-gray-100 mb-4 overflow-hidden flex items-center justify-center p-8">
                  <img
                    src={category.image}
                    alt={category.name}
                    className="w-full h-full object-contain group-hover:scale-105 transition-transform duration-500"
                  />
                </div>
                
                {/* Category Name */}
                <h3 className="text-base font-normal group-hover:underline transition-all" style={{fontFamily: 'system-ui', letterSpacing: '0.01em'}}>
                  {category.name}
                </h3>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Hierarchical Navigation Preview */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <h2 className="text-3xl uppercase text-center mb-12" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 400}}>BROWSE BY </span>
            <span style={{fontWeight: 700}}>APPLICATION</span>
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Indoor Lighting */}
            <div className="bg-white p-8">
              <h3 className="text-xl font-semibold mb-6 uppercase" style={{letterSpacing: '0.05em'}}>Indoor lighting fixtures</h3>
              <div className="space-y-3">
                {['Ceiling recessed', 'Ceiling semi-recessed', 'Ceiling surface mounted', 'Ceiling suspended', 'Wall recessed', 'Wall surface mounted', 'Floor / stand-alone', 'Table lamps'].map((sub, i) => (
                  <Link key={i} to="/products/indoor" className="flex items-center justify-between group text-sm text-gray-700 hover:text-black transition-colors">
                    <span>{sub}</span>
                    <ChevronRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </Link>
                ))}
                <Link to="/products/indoor" className="inline-flex items-center gap-2 text-sm font-semibold mt-4 hover:gap-3 transition-all">
                  View all <ChevronRight className="w-4 h-4" />
                </Link>
              </div>
            </div>

            {/* Outdoor Lighting */}
            <div className="bg-white p-8">
              <h3 className="text-xl font-semibold mb-6 uppercase" style={{letterSpacing: '0.05em'}}>Outdoor lighting fixtures</h3>
              <div className="space-y-3">
                {['Ceiling recessed', 'Ceiling surface mounted', 'Wall recessed', 'Wall surface mounted', 'Floor recessed', 'Floor surface mounted / bollards', 'Pole lighting fixtures', 'Poles'].map((sub, i) => (
                  <Link key={i} to="/products/outdoor" className="flex items-center justify-between group text-sm text-gray-700 hover:text-black transition-colors">
                    <span>{sub}</span>
                    <ChevronRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </Link>
                ))}
                <Link to="/products/outdoor" className="inline-flex items-center gap-2 text-sm font-semibold mt-4 hover:gap-3 transition-all">
                  View all <ChevronRight className="w-4 h-4" />
                </Link>
              </div>
            </div>

            {/* Tracks & Systems */}
            <div className="bg-white p-8">
              <h3 className="text-xl font-semibold mb-6 uppercase" style={{letterSpacing: '0.05em'}}>Tracks & Systems</h3>
              <div className="space-y-3">
                {['Track systems', 'Fixtures for track', 'Magnetic systems', 'Low voltage systems', 'Fixtures for low voltage'].map((sub, i) => (
                  <Link key={i} to="/products/tracks" className="flex items-center justify-between group text-sm text-gray-700 hover:text-black transition-colors">
                    <span>{sub}</span>
                    <ChevronRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </Link>
                ))}
                <Link to="/products/tracks" className="inline-flex items-center gap-2 text-sm font-semibold mt-4 hover:gap-3 transition-all">
                  View all <ChevronRight className="w-4 h-4" />
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 text-center">
        <div className="max-w-3xl mx-auto px-6">
          <h2 className="text-4xl uppercase leading-tight mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 400}}>NEED </span>
            <span style={{fontWeight: 700}}>HELP?</span>
          </h2>
          <p className="text-base text-gray-600 mb-8" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.7}}>
            Our lighting specialists can help you find the perfect solution for your project
          </p>
          <a href="mailto:info@lumibright.co.uk">
            <button className="px-12 py-4 bg-black text-white rounded-none hover:bg-gray-800 transition-all uppercase tracking-wider text-sm" style={{fontWeight: 500, letterSpacing: '0.15em'}}>
              Contact Specialist
            </button>
          </a>
        </div>
      </section>
    </div>
  );
}