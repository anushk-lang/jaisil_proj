import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Building2, Home, Store, Utensils, Hotel, Warehouse, ArrowRight } from 'lucide-react';
import SEO, { generateWebPageSchema } from '../../components/SEO';

export default function ConfiguratorLanding() {
  const navigate = useNavigate();
  const [selectedRoom, setSelectedRoom] = useState(null);

  // Industry-leading room types with detailed parameters
  const roomTypes = [
    {
      id: 'office',
      name: 'Office & Workplace',
      icon: Building2,
      description: 'Open plan offices, meeting rooms, private offices',
      image: '/application-office.png',
      requirements: ['Task lighting', 'Ambient', 'Video conferencing compatible']
    },
    {
      id: 'retail',
      name: 'Retail & Showroom',
      icon: Store,
      description: 'Boutiques, showrooms, display areas',
      image: '/application-retail.png',
      requirements: ['Accent lighting', 'High CRI', 'Adjustable spotlights']
    },
    {
      id: 'hospitality',
      name: 'Hospitality & Restaurant',
      icon: Utensils,
      description: 'Restaurants, bars, hotel lobbies',
      image: '/application-hospitality.png',
      requirements: ['Warm ambiance', 'Dimmable', 'Layered lighting']
    },
    {
      id: 'residential',
      name: 'Residential',
      icon: Home,
      description: 'Living rooms, bedrooms, kitchens',
      image: '/application-residential.png',
      requirements: ['Smart control', 'Energy efficient', 'Multi-zone']
    },
    {
      id: 'hotel',
      name: 'Hotels & Luxury',
      icon: Hotel,
      description: 'Hotel rooms, suites, spa areas',
      image: '/boutique-hotel-room.png',
      requirements: ['Mood lighting', 'Smart scenes', 'Premium finish']
    },
    {
      id: 'industrial',
      name: 'Industrial & Warehouse',
      icon: Warehouse,
      description: 'Warehouses, factories, storage',
      image: '/office-corridor.png',
      requirements: ['High output', 'IP65', 'Motion sensors']
    }
  ];

  const handleRoomSelect = (roomId) => {
    navigate(`/configurator/${roomId}`);
  };

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      <SEO
        title="Lighting Configurator"
        description="Design your lighting layout with LUMIBRIGHT's intelligent configurator. Select room type, calculate lux levels and get product recommendations."
        type="website"
        schema={generateWebPageSchema('Lighting Configurator', 'Intelligent lighting design tool by LUMIBRIGHT', process.env.REACT_APP_BACKEND_URL || '', '/configurator')}
      />
      {/* Hero - Industry Leading Design */}
      <section className="py-24 bg-gradient-to-br from-gray-900 to-black text-white text-center relative overflow-hidden">
        {/* Animated background pattern */}
        <div className="absolute inset-0 opacity-10">
          <div className="absolute inset-0" style={{
            backgroundImage: 'radial-gradient(circle at 2px 2px, white 1px, transparent 0)',
            backgroundSize: '40px 40px'
          }}></div>
        </div>
        
        <div className="max-w-7xl mx-auto px-6 relative z-10">
          <div className="inline-block px-4 py-2 bg-white/10 backdrop-blur-sm rounded-full mb-6">
            <span className="text-xs uppercase tracking-widest text-white/90" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
              AI-POWERED CONFIGURATOR
            </span>
          </div>
          
          <h1 className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 400}}>DESIGN YOUR </span>
            <span style={{fontWeight: 700}}>LIGHTING</span>
          </h1>
          
          <p className="text-xl text-white/90 max-w-3xl mx-auto leading-relaxed mb-12" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Select your space type and let our intelligent system recommend the perfect lighting solution.
            Real-time visualization, instant quotes, and expert recommendations.
          </p>

          {/* Stats */}
          <div className="grid grid-cols-3 gap-8 max-w-2xl mx-auto">
            <div>
              <div className="text-4xl font-bold mb-2" style={{fontFamily: 'Satoshi, system-ui'}}>2M+</div>
              <div className="text-sm text-white/70 uppercase" style={{letterSpacing: '0.1em'}}>Configurations</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2" style={{fontFamily: 'Satoshi, system-ui'}}>98%</div>
              <div className="text-sm text-white/70 uppercase" style={{letterSpacing: '0.1em'}}>Accuracy</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2" style={{fontFamily: 'Satoshi, system-ui'}}>&lt;5min</div>
              <div className="text-sm text-white/70 uppercase" style={{letterSpacing: '0.1em'}}>Avg Time</div>
            </div>
          </div>
        </div>
      </section>

      {/* Room Selection Grid */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <p className="text-xs uppercase tracking-widest text-gray-400 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
              STEP 1: SELECT YOUR SPACE
            </p>
            <h2 className="text-4xl sm:text-5xl leading-tight uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
              <span style={{fontWeight: 400}}>WHAT ARE YOU </span>
              <span style={{fontWeight: 700}}>LIGHTING?</span>
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {roomTypes.map((room) => {
              const Icon = room.icon;
              return (
                <button
                  key={room.id}
                  onClick={() => handleRoomSelect(room.id)}
                  className="group relative overflow-hidden bg-white border-2 border-gray-200 hover:border-black transition-all duration-300 text-left"
                  data-testid={`room-${room.id}`}
                >
                  {/* Room Image */}
                  <div className="aspect-[4/3] overflow-hidden bg-gray-100">
                    <img
                      src={room.image}
                      alt={room.name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                    />
                  </div>

                  {/* Content */}
                  <div className="p-6">
                    <div className="flex items-center gap-3 mb-3">
                      <div className="w-12 h-12 bg-black rounded-full flex items-center justify-center group-hover:scale-110 transition-transform">
                        <Icon className="w-6 h-6 text-white" />
                      </div>
                      <h3 className="text-xl uppercase" style={{fontFamily: 'Satoshi, system-ui', fontWeight: 600, letterSpacing: '0.02em'}}>
                        {room.name}
                      </h3>
                    </div>
                    
                    <p className="text-sm text-gray-600 mb-4" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.6}}>
                      {room.description}
                    </p>

                    {/* Requirements */}
                    <div className="space-y-2 mb-4">
                      {room.requirements.slice(0, 3).map((req, i) => (
                        <div key={i} className="flex items-center gap-2 text-xs text-gray-500">
                          <div className="w-1 h-1 bg-gray-400 rounded-full"></div>
                          <span>{req}</span>
                        </div>
                      ))}
                    </div>

                    {/* CTA */}
                    <div className="flex items-center gap-2 text-sm font-semibold text-black group-hover:gap-4 transition-all">
                      <span className="uppercase" style={{letterSpacing: '0.1em'}}>Start Configuration</span>
                      <ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-4xl uppercase leading-tight mb-4" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
              <span style={{fontWeight: 400}}>HOW IT </span>
              <span style={{fontWeight: 700}}>WORKS</span>
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            {[
              { step: '01', title: 'Select Space', desc: 'Choose your room type and size' },
              { step: '02', title: 'Define Requirements', desc: 'Ceiling height, lux levels, usage' },
              { step: '03', title: 'AI Recommendations', desc: 'Smart product suggestions' },
              { step: '04', title: 'Get Quote', desc: 'Instant pricing and export' }
            ].map((item, i) => (
              <div key={i} className="text-center">
                <div className="w-16 h-16 bg-black text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4" style={{fontFamily: 'Satoshi, system-ui'}}>
                  {item.step}
                </div>
                <h3 className="text-xl uppercase mb-2" style={{fontFamily: 'Satoshi, system-ui', fontWeight: 600}}>
                  {item.title}
                </h3>
                <p className="text-sm text-gray-600" style={{fontFamily: 'Inter, system-ui'}}>
                  {item.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}