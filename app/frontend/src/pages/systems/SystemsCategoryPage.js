/**
 * Systems Category Page — Editorial family listing
 * Full-width banner cards for each family with AI imagery
 * Breadcrumbs, search, thin/thick typography
 */
import React, { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Search, Zap, Cable, Plug2, ArrowRight, Layers, Grid3X3, Ruler,
  ChevronRight, Settings2, Sparkles
} from 'lucide-react';
import { useDebounce } from '../../hooks/useDebounce';
import SEO, { generateWebPageSchema, generateBreadcrumbSchema } from '../../components/SEO';

const API_BASE = process.env.REACT_APP_BACKEND_URL || '';

const CATEGORY_CONFIG = {
  magnetic: {
    name: 'Magnetic Systems',
    systemType: 'magnetic',
    subtitle: 'Track Lighting',
    description: 'Precision magnetic track lighting — fixtures snap in magnetically with zero tools. Endless configurations for retail, hospitality, and galleries.',
    heroImage: '/system-images/magnetic.png',
    accent: '#C89968',
    icon: Layers,
  },
  modular: {
    name: 'Modular Systems',
    systemType: 'modular',
    subtitle: 'Decorative & Pendant',
    description: 'Configurable modular pendant, braided cable, and decorative systems. Mix luminaire heads and accessories for bespoke architectural lighting.',
    heroImage: '/product-images/BRAID_app_53.jpeg',
    accent: '#B87333',
    icon: Grid3X3,
  },
  profile: {
    name: 'Profile Systems',
    systemType: 'profile',
    subtitle: 'Linear & Trunking',
    description: 'LED aluminium profiles and linear trunking — precision extrusions for recessed, surface, and suspended architectural lighting.',
    heroImage: '/system-images/linear-light.png',
    accent: '#4A90D9',
    icon: Ruler,
  },
};

/* Family banner images — real catalogue application photos for modular families,
   AI-generated images for magnetic families */
const CATALOGUE_IMAGES = {
  'BRAID':          '/product-images/BRAID_app_53.jpeg',
  'BISTRO':         '/product-images/BISTRO_p4.jpeg',
  'ELEMENT':        '/product-images/ELEMENT_p51_3.jpeg',
};

function getSystemImage(familyName) {
  const upper = familyName.toUpperCase();
  if (CATALOGUE_IMAGES[upper]) return CATALOGUE_IMAGES[upper];
  const slug = familyName.toLowerCase().replace(/\s+/g, '-').replace(/\//g, '-');
  return `/system-images/${slug}.png`;
}

export default function SystemsCategoryPage() {
  const { categoryId } = useParams();
  const navigate = useNavigate();
  const [families, setFamilies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const debouncedQuery = useDebounce(searchQuery, 250);

  const config = CATEGORY_CONFIG[categoryId];

  useEffect(() => {
    if (!config) return;
    setLoading(true);
    fetch(`${API_BASE}/api/systems/families?system_type=${config.systemType}`)
      .then(r => r.json())
      .then(data => setFamilies(data.families || []))
      .catch(() => setFamilies([]))
      .finally(() => setLoading(false));
  }, [categoryId]);

  const filteredFamilies = useMemo(() =>
    families.filter(f =>
      !debouncedQuery || f.family_name.toLowerCase().includes(debouncedQuery.toLowerCase())
    ), [families, debouncedQuery]
  );

  if (!config) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-[#1A1A1A] mb-4">Category not found</h1>
          <Button onClick={() => navigate('/systems')}>Back to Systems</Button>
        </div>
      </div>
    );
  }

  const Icon = config.icon;

  return (
    <div className="min-h-screen bg-white" data-testid="systems-category-page">
      <SEO
        title={`${config.name} | LUMIBRIGHT`}
        description={`Explore ${config.name} by LUMIBRIGHT. ${config.description}`}
        type="website"
        schema={[
          generateWebPageSchema(config.name, `${config.name} by LUMIBRIGHT`, API_BASE, `/systems/category/${categoryId}`),
          generateBreadcrumbSchema([
            { name: 'Home', url: `${API_BASE}/` },
            { name: 'Systems', url: `${API_BASE}/systems` },
            { name: config.name, url: `${API_BASE}/systems/category/${categoryId}` },
          ]),
        ]}
      />

      {/* Breadcrumb */}
      <div className="bg-white border-b border-[#F0F0F0]">
        <div className="max-w-[1400px] mx-auto px-6 lg:px-12 pt-24 pb-3">
          <nav className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-[0.15em]" data-testid="breadcrumb-nav">
            <Link to="/" className="text-[#999] hover:text-[#1A1A1A] transition-colors">Home</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <Link to="/systems" className="text-[#999] hover:text-[#1A1A1A] transition-colors">Systems</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <span className="text-[#1A1A1A] font-semibold">{config.name}</span>
          </nav>
        </div>
      </div>

      {/* Category Hero Banner */}
      <div className="relative overflow-hidden" style={{ minHeight: '320px' }}>
        <img
          src={config.heroImage}
          alt={config.name}
          className="absolute inset-0 w-full h-full object-cover"
          loading="eager"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#0A0A0A]/90 via-[#0A0A0A]/60 to-transparent" />
        <div className="relative z-10 max-w-[1400px] mx-auto px-6 lg:px-12 py-16 md:py-20 flex flex-col justify-center">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${config.accent}30` }}>
              <Icon className="w-4 h-4" style={{ color: config.accent }} />
            </div>
            <span className="text-[10px] font-bold uppercase tracking-[0.2em]" style={{ color: config.accent, fontFamily: "'IBM Plex Mono', monospace" }}>
              {filteredFamilies.length} Families Available
            </span>
          </div>

          <h1 className="text-3xl md:text-4xl lg:text-5xl tracking-tight text-white mb-3" style={{ fontFamily: "'Satoshi', sans-serif" }} data-testid="category-title">
            <span className="font-light text-white/50">{config.name.split(' ')[0]}</span>{' '}
            <span className="font-bold">{config.subtitle}</span>
          </h1>
          <p className="text-sm text-white/60 max-w-lg leading-relaxed mb-6" style={{ fontFamily: "'Inter', sans-serif" }}>
            {config.description}
          </p>

          {/* Search in hero */}
          <div className="relative w-full max-w-sm">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/40" />
            <input
              type="text"
              placeholder="Search families..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full h-10 pl-10 pr-4 bg-white/10 backdrop-blur-sm border border-white/20 rounded-lg text-sm text-white placeholder-white/40 focus:outline-none focus:border-white/40 focus:bg-white/15 transition-all"
              data-testid="family-search-input"
            />
          </div>
        </div>
      </div>

      {/* Family Listing */}
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12 py-12 pb-24" data-testid="families-section">
        {loading ? (
          <div className="space-y-6">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="rounded-2xl overflow-hidden bg-[#F8F8F8]">
                <Skeleton className="h-64 w-full" />
              </div>
            ))}
          </div>
        ) : filteredFamilies.length === 0 ? (
          <div className="py-20 text-center">
            <Search className="w-10 h-10 mx-auto mb-4 text-[#CCC]" />
            <p className="text-[#737373]">No families match "{searchQuery}"</p>
          </div>
        ) : (
          <div className="space-y-6">
            {filteredFamilies.map((family, index) => (
              <FamilyBannerCard
                key={family.family_name}
                family={family}
                index={index}
                accent={config.accent}
                onClick={() => navigate(`/systems/${family.family_name.toLowerCase()}`)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}


function FamilyBannerCard({ family, index, accent, onClick }) {
  const counts = family.counts;
  const totalProducts = counts.fixtures + counts.tracks + counts.connectors + counts.accessories;
  const [imgError, setImgError] = useState(false);
  const isEven = index % 2 === 0;

  const aiImage = getSystemImage(family.family_name);
  const heroFallback = family.hero_image || '/system-images/magnetic.png';

  return (
    <div
      className="group cursor-pointer rounded-2xl overflow-hidden transition-all duration-500 hover:shadow-2xl border border-[#E6E6E6] hover:border-[#CCC]"
      onClick={onClick}
      data-testid={`family-card-${family.family_name.toLowerCase()}`}
    >
      <div className={`flex flex-col ${isEven ? 'md:flex-row' : 'md:flex-row-reverse'} min-h-[280px] md:min-h-[320px]`}>
        {/* Image panel */}
        <div className="relative w-full md:w-[50%] min-h-[220px] md:min-h-0 overflow-hidden">
          <img
            src={imgError ? heroFallback : aiImage}
            alt={`${family.family_name} lighting system`}
            className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
            loading="lazy"
            onError={() => setImgError(true)}
          />
          <div className={`absolute inset-0 md:hidden bg-gradient-to-t from-white via-transparent to-transparent`} />

          {/* Product count badge */}
          <div className="absolute top-4 right-4 bg-black/70 backdrop-blur-sm text-white text-[10px] font-mono tracking-wider px-3 py-1.5 rounded-full">
            {totalProducts} products
          </div>
        </div>

        {/* Content panel */}
        <div className="w-full md:w-[50%] bg-white flex flex-col justify-center p-8 md:p-10 lg:p-14">
          {/* Family name */}
          <h3 className="text-2xl md:text-3xl lg:text-4xl tracking-tight text-[#1A1A1A] mb-3" style={{ fontFamily: "'Satoshi', sans-serif" }}>
            <span className="font-light text-[#999]">{family.family_name.split(' ')[0]}</span>
            {family.family_name.split(' ').length > 1 && (
              <span className="font-bold"> {family.family_name.split(' ').slice(1).join(' ')}</span>
            )}
            {family.family_name.split(' ').length === 1 && (
              <span className="font-bold"> System</span>
            )}
          </h3>

          {/* Stats */}
          <div className="flex flex-wrap items-center gap-4 mb-5">
            {counts.fixtures > 0 && (
              <div className="flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5" style={{ color: accent }} />
                <span className="text-xs text-[#737373]"><span className="font-bold text-[#1A1A1A]">{counts.fixtures}</span> Fixtures</span>
              </div>
            )}
            {counts.tracks > 0 && (
              <div className="flex items-center gap-1.5">
                <Cable className="w-3.5 h-3.5 text-[#4A90D9]" />
                <span className="text-xs text-[#737373]"><span className="font-bold text-[#1A1A1A]">{counts.tracks}</span> Tracks</span>
              </div>
            )}
            {counts.drivers > 0 && (
              <div className="flex items-center gap-1.5">
                <Settings2 className="w-3.5 h-3.5 text-[#6B7280]" />
                <span className="text-xs text-[#737373]"><span className="font-bold text-[#1A1A1A]">{counts.drivers}</span> Drivers</span>
              </div>
            )}
            {counts.connectors > 0 && (
              <div className="flex items-center gap-1.5">
                <Plug2 className="w-3.5 h-3.5 text-[#059669]" />
                <span className="text-xs text-[#737373]"><span className="font-bold text-[#1A1A1A]">{counts.connectors}</span> Connectors</span>
              </div>
            )}
            {counts.accessories > 0 && (
              <div className="flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-[#8B5CF6]" />
                <span className="text-xs text-[#737373]"><span className="font-bold text-[#1A1A1A]">{counts.accessories}</span> Accessories</span>
              </div>
            )}
          </div>

          {/* CCT options */}
          {family.cct_options?.length > 0 && (
            <div className="flex items-center gap-2 mb-6">
              <span className="text-[10px] uppercase tracking-wider text-[#999] font-mono">CCT</span>
              <div className="flex gap-1.5">
                {family.cct_options.slice(0, 4).map(cct => {
                  const warmth = parseInt(cct) <= 3000 ? '#FF9500' : parseInt(cct) <= 4000 ? '#FFD700' : '#E0E8F0';
                  return (
                    <span key={cct} className="flex items-center gap-1 text-[10px] px-2 py-0.5 bg-[#F5F5F5] text-[#737373] rounded-full font-mono">
                      <span className="w-2 h-2 rounded-full" style={{ backgroundColor: warmth }} />
                      {cct}
                    </span>
                  );
                })}
              </div>
            </div>
          )}

          {/* Finish options */}
          {family.finish_options?.length > 0 && (
            <div className="flex items-center gap-2 mb-6">
              <span className="text-[10px] uppercase tracking-wider text-[#999] font-mono">Finishes</span>
              <div className="flex gap-1">
                {family.finish_options.slice(0, 5).map(fin => {
                  const color = fin.toLowerCase().includes('black') ? '#1A1A1A' : fin.toLowerCase().includes('white') ? '#F5F5F0' : fin.toLowerCase().includes('gold') ? '#C89968' : '#888';
                  return <div key={fin} className="w-4 h-4 rounded-full border border-[#E6E6E6]" style={{ backgroundColor: color }} title={fin} />;
                })}
                {family.finish_options.length > 5 && (
                  <span className="text-[10px] text-[#999] ml-1">+{family.finish_options.length - 5}</span>
                )}
              </div>
            </div>
          )}

          {/* CTA row */}
          <div className="flex items-center gap-4 mt-auto">
            <div className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg text-xs font-bold uppercase tracking-[0.1em] text-white transition-all group-hover:gap-3"
              style={{ backgroundColor: accent }}>
              Explore Family
              <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-0.5" />
            </div>
            <span className="text-[10px] text-[#999] font-mono uppercase tracking-wider hidden lg:inline">
              {totalProducts} total components
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
