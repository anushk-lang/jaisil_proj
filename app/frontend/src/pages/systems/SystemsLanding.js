/**
 * Systems Landing Page — Premium editorial layout
 * Full-viewport hero + editorial category banners with AI imagery
 * Thin/thick Satoshi typography, brass accent, breadcrumbs
 */
import React from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ChevronRight, Layers, Grid3X3, Ruler, ArrowRight } from 'lucide-react';
import SEO, { generateWebPageSchema, generateBreadcrumbSchema } from '../../components/SEO';

const API_BASE = process.env.REACT_APP_BACKEND_URL || '';

const SYSTEM_CATEGORIES = [
  {
    id: 'magnetic',
    name: 'Magnetic',
    subtitle: 'Track Systems',
    tagline: 'Precision magnetic track lighting for retail, hospitality, and gallery spaces',
    description: 'Fixtures snap in magnetically with zero tools. Endless reconfigurable layouts from a single track run. Available in recessed, surface-mounted, and suspended profiles with 48V SELV safety.',
    features: ['Tool-free fixture installation', 'Reconfigurable layouts', '48V SELV safety', 'Recessed, surface & suspended'],
    familyCount: 23,
    image: '/system-images/magneto.png',
    icon: Layers,
    accent: '#C89968',
  },
  {
    id: 'modular',
    name: 'Modular',
    subtitle: 'Decorative Systems',
    tagline: 'Configurable pendant and decorative modular systems for architectural interiors',
    description: 'Interchangeable luminaire modules on braided cables, copper frames, or ceiling mounts. Mix spot, pendant, and linear heads to create bespoke configurations for dining, hospitality, and commercial spaces.',
    features: ['Interchangeable modules', 'Braided cable & copper', 'Custom configurations', 'DC 24V / 48V systems'],
    familyCount: 4,
    image: '/product-images/BRAID_app_53.jpeg',
    icon: Grid3X3,
    accent: '#B87333',
  },
  {
    id: 'profile',
    name: 'Profile',
    subtitle: 'Linear Systems',
    tagline: 'Precision aluminium extrusions for architectural linear lighting',
    description: 'LED aluminium profiles and linear trunking systems. Recessed, surface, and suspended mounting options with continuous light lines, corner joints, and end-to-end connectivity for corridors, ceilings, and feature walls.',
    features: ['Continuous light lines', 'Corner & T-joints', 'Recessed, surface & suspended', 'End-to-end connectivity'],
    familyCount: 5,
    image: '/system-images/linear-light.png',
    icon: Ruler,
    accent: '#4A90D9',
  },
];

export default function SystemsLanding() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-white" data-testid="systems-landing">
      <SEO
        title="Lighting Systems | LUMIBRIGHT"
        description="Configure professional lighting systems. Magnetic track, modular, and profile systems designed for architects and specifiers."
        type="website"
        schema={[
          generateWebPageSchema('Lighting Systems', 'Professional lighting systems by LUMIBRIGHT', API_BASE, '/systems'),
          generateBreadcrumbSchema([
            { name: 'Home', url: `${API_BASE}/` },
            { name: 'Systems', url: `${API_BASE}/systems` },
          ]),
        ]}
      />

      {/* Breadcrumb */}
      <div className="bg-white border-b border-[#F0F0F0]">
        <div className="max-w-[1400px] mx-auto px-6 lg:px-12 pt-24 pb-3">
          <nav className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-[0.15em]" data-testid="breadcrumb-nav">
            <Link to="/" className="text-[#999] hover:text-[#1A1A1A] transition-colors">Home</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <span className="text-[#1A1A1A] font-semibold">Systems</span>
          </nav>
        </div>
      </div>

      {/* Hero Section */}
      <div className="bg-white">
        <div className="max-w-[1400px] mx-auto px-6 lg:px-12 pt-12 pb-16 md:pt-16 md:pb-20">
          <p className="text-[11px] font-mono uppercase tracking-[0.25em] text-[#C89968] mb-4" style={{ fontFamily: "'IBM Plex Mono', monospace" }}>
            Lighting Systems
          </p>
          <h1 className="text-4xl md:text-5xl lg:text-6xl tracking-tight text-[#1A1A1A] mb-5" style={{ fontFamily: "'Satoshi', sans-serif" }}>
            <span className="font-light text-[#999]">Configure.</span>{' '}
            <span className="font-bold text-[#1A1A1A]">Specify.</span>{' '}
            <span className="font-light text-[#CCC]">Install.</span>
          </h1>
          <p className="text-base text-[#737373] max-w-2xl leading-relaxed" style={{ fontFamily: "'Inter', sans-serif" }}>
            Three complete ecosystem solutions — magnetic tracks, modular pendants, and linear profiles.
            Each system includes fixtures, mounting hardware, drivers, and accessories designed for professional specification.
          </p>
        </div>
      </div>

      {/* Category Editorial Sections */}
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12 pb-24">
        {SYSTEM_CATEGORIES.map((category, index) => (
          <CategoryBanner
            key={category.id}
            category={category}
            index={index}
            onClick={() => navigate(`/systems/category/${category.id}`)}
          />
        ))}
      </div>
    </div>
  );
}


function CategoryBanner({ category, index, onClick }) {
  const Icon = category.icon;
  const isEven = index % 2 === 0;

  return (
    <div
      className="group cursor-pointer mb-6 last:mb-0"
      onClick={onClick}
      data-testid={`category-card-${category.id}`}
    >
      {/* Full-width banner */}
      <div className={`relative overflow-hidden rounded-2xl min-h-[400px] md:min-h-[480px] flex ${isEven ? 'flex-row' : 'flex-row-reverse'}`}>
        {/* Image side */}
        <div className="absolute inset-0 md:relative md:w-[55%] overflow-hidden">
          <img
            src={category.image}
            alt={category.name}
            className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
            loading="lazy"
          />
          {/* Mobile gradient overlay */}
          <div className="absolute inset-0 bg-gradient-to-t from-[#0A0A0A]/95 via-[#0A0A0A]/60 to-[#0A0A0A]/20 md:hidden" />
          {/* Desktop edge gradient */}
          <div className={`hidden md:block absolute inset-0 ${isEven ? 'bg-gradient-to-l' : 'bg-gradient-to-r'} from-[#0A0A0A]/30 to-transparent`} />
        </div>

        {/* Content side */}
        <div className="relative z-10 md:w-[45%] bg-[#0A0A0A] flex flex-col justify-center p-8 md:p-12 lg:p-16">
          {/* Category badge */}
          <div className="flex items-center gap-2 mb-6">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${category.accent}20` }}>
              <Icon className="w-4 h-4" style={{ color: category.accent }} />
            </div>
            <span className="text-[10px] font-bold uppercase tracking-[0.2em]" style={{ color: category.accent, fontFamily: "'IBM Plex Mono', monospace" }}>
              {category.familyCount} Families
            </span>
          </div>

          {/* Title */}
          <h2 className="text-3xl md:text-4xl lg:text-5xl tracking-tight text-white mb-2" style={{ fontFamily: "'Satoshi', sans-serif" }}>
            <span className="font-light text-white/50">{category.name}</span>
            <br />
            <span className="font-bold">{category.subtitle}</span>
          </h2>

          {/* Tagline */}
          <p className="text-sm text-white/60 mb-6 max-w-md leading-relaxed" style={{ fontFamily: "'Inter', sans-serif" }}>
            {category.tagline}
          </p>

          {/* Feature list */}
          <div className="grid grid-cols-2 gap-x-6 gap-y-2 mb-8">
            {category.features.map(feature => (
              <div key={feature} className="flex items-center gap-2">
                <div className="w-1 h-1 rounded-full flex-shrink-0" style={{ backgroundColor: category.accent }} />
                <span className="text-xs text-white/50" style={{ fontFamily: "'Inter', sans-serif" }}>{feature}</span>
              </div>
            ))}
          </div>

          {/* CTA */}
          <div className="flex items-center gap-4">
            <button className="inline-flex items-center gap-2 px-6 py-3 rounded-lg text-xs font-bold uppercase tracking-[0.12em] text-white transition-all duration-300 group-hover:gap-3"
              style={{ backgroundColor: category.accent }}
              data-testid={`explore-${category.id}-btn`}>
              Explore {category.name}
              <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-0.5" />
            </button>
            <span className="text-[10px] text-white/30 font-mono uppercase tracking-wider hidden md:inline">
              {category.description.substring(0, 60)}...
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
