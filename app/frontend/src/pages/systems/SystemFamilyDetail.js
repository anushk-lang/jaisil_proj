import React, { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import Marquee from 'react-fast-marquee';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Skeleton } from '../../components/ui/skeleton';
import { ArrowRight, Zap, Layers, Settings, Box, Gauge, Shield, Cpu, Grid3X3, ChevronLeft, ChevronRight } from 'lucide-react';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';
import OmniaApplicationGallery, { OMNIA_CATEGORY_BANNERS } from '../../components/systems/OmniaGallery';
import TazyinGallery, { TAZYIN_CATEGORY_BANNERS } from '../../components/systems/TazyinGallery';
import CurvedMagnetoGallery, { CURVED_CATEGORY_BANNERS } from '../../components/systems/CurvedMagnetoGallery';
import BraidGallery, { BRAID_CATEGORY_BANNERS } from '../../components/systems/BraidGallery';
import BistroGallery, { BISTRO_CATEGORY_BANNERS } from '../../components/systems/BistroGallery';
import ApplicationGallery from '../../components/systems/ApplicationGallery';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/* System type config for contextual content */
const SYSTEM_TYPE_MAP = {
  OMNIA:'magnetic','ILUME-DIM':'magnetic','CURVED MAGNETO':'magnetic',
  SLIMPSY:'magnetic',TAZYIN:'magnetic',ECOMAX:'magnetic',
  MAGNETIC:'magnetic',MAGNETO:'magnetic','MAGNETO COMBO':'magnetic',
  BLEED:'magnetic',NARROW:'magnetic',BASEUS:'magnetic',
  'MARHET-48V':'magnetic',ARRAY:'magnetic','ARRAY-DIM':'magnetic',
  WISMAR:'magnetic',LITHGOW:'magnetic',LARKHALL:'magnetic',
  SILGO:'magnetic',SLOTT:'magnetic',IPSWICH:'magnetic',
  HYBEC:'magnetic',LOOP:'magnetic',
  'MODULAR-EVO':'modular',BRAID:'modular',BISTRO:'modular',ELEMENT:'modular',
  LUMISYS:'profile','LINEAR LIGHT':'profile','LINEAR TRUNKING':'profile',
  HILINK:'profile','TRACK ACCESSORIES':'profile',
};

const SYSTEM_TYPE_INFO = {
  magnetic: {
    label: 'Magnetic Track System',
    description: (name) => `48V Magnetic Track Lighting System. DALI compatible. Infinite configurations.`,
    voltage: '48V DC',
    mounting: 'Magnetic',
    categoryPath: '/systems/category/magnetic',
  },
  modular: {
    label: 'Modular System',
    description: (name) => `Configurable modular lighting system. Interchangeable decorative components. Architectural design freedom.`,
    voltage: '220-240V AC',
    mounting: 'Modular',
    categoryPath: '/systems/category/modular',
  },
  profile: {
    label: 'Profile System',
    description: (name) => `LED aluminium profile system. Precision extrusions for recessed, surface, and suspended architectural lighting.`,
    voltage: '24V / 48V DC',
    mounting: 'Channel Mount',
    categoryPath: '/systems/category/profile',
  },
};

function getHeroImage(familyName) {
  const slug = familyName.toLowerCase().replace(/\s+/g, '-').replace(/\//g, '-');
  if (slug === 'omnia') return '/system-images/omnia-hero.jpg';
  if (slug === 'tazyin') return '/system-images/tazyin-hero.jpg';
  if (slug === 'curved-magneto') return '/system-images/curved-magneto-hero.jpg';
  if (slug === 'braid') return '/system-images/braid-hero.jpg';
  if (slug === 'bistro') return '/system-images/bistro-hero.jpeg';
  if (slug === 'element') return '/system-images/element-hero.jpeg';
  return `/system-images/${slug}.png`;
}

const FadeUp = ({ children, className = '', delay = 0, ...props }) => (
  <div className={`animate-fadeUp ${className}`} style={{ animationDelay: `${delay}ms`, animationFillMode: 'both' }} {...props}>
    {children}
  </div>
);

const ProductImage = ({ src, alt, className = '' }) => {
  const [err, setErr] = useState(false);
  if (!src || err) return <div className={`w-full h-full flex items-center justify-center bg-[#F5F5F5] ${className}`}><Layers className="w-6 h-6 text-[#CCC]" /></div>;
  return <img src={src} alt={alt} className={`w-full h-full object-contain ${className}`} loading="lazy" onError={() => setErr(true)} />;
};

function SystemFamilyDetail() {
  const { familyName } = useParams();
  const navigate = useNavigate();
  const [systemData, setSystemData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [heroError, setHeroError] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch(`${BACKEND_URL}/api/systems/families/${familyName}`);
        if (res.ok) setSystemData(await res.json());
      } catch (err) {
        console.error('Failed to fetch system data:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [familyName]);

  const fixtureGroups = useMemo(() => {
    if (!systemData?.components) return {};
    const fixtures = systemData.components.find(c => c.component_type === 'fixtures')?.options || [];
    const groups = {};
    for (const f of fixtures) {
      const cat = f.specs?.sub_category || 'Other';
      if (!groups[cat]) groups[cat] = [];
      groups[cat].push(f);
    }
    return groups;
  }, [systemData]);

  const handleStartConfigurator = () => navigate(`/systems/${familyName}/configure`);

  if (loading) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <Skeleton className="h-12 w-64 bg-gray-100" />
      </div>
    );
  }

  const meta = systemData?.metadata || {};
  const counts = meta.counts || {};
  const components = systemData?.components || [];
  const tracks = components.find(c => c.component_type === 'tracks')?.options || [];
  const drivers = components.find(c => c.component_type === 'drivers')?.options || [];
  const connectors = components.find(c => c.component_type === 'connectors')?.options || [];
  const accessories = components.find(c => c.component_type === 'accessories')?.options || [];
  const displayName = (systemData?.family_name || familyName || '').replace(/-/g, ' ').toUpperCase();
  
  const systemType = SYSTEM_TYPE_MAP[displayName] || 'magnetic';
  const typeInfo = SYSTEM_TYPE_INFO[systemType];
  const heroImage = getHeroImage(displayName);
  const totalComponents = (counts.fixtures || 0) + (counts.tracks || 0) + (counts.connectors || 0) + drivers.length + accessories.length;

  // Build specs based on system type
  const getSpecs = () => {
    const base = [
      { icon: Zap, label: typeInfo.voltage, desc: systemType === 'magnetic' ? 'Low voltage safety' : 'System voltage' },
      { icon: Shield, label: meta.ip_rating || 'IP20', desc: 'Protection rated' },
      { icon: Layers, label: typeInfo.mounting, desc: systemType === 'magnetic' ? 'Tool-free mounting' : 'Mounting type' },
    ];
    
    if (systemType === 'magnetic') {
      base.splice(1, 0, { icon: Cpu, label: 'DALI', desc: 'Smart control ready' });
      base.push(
        { icon: Grid3X3, label: `${counts.fixtures || 0}+`, desc: 'Luminaire options' },
        { icon: Settings, label: `${counts.connectors || 0}`, desc: 'Connector types' },
        { icon: Gauge, label: 'Up to 200W', desc: 'Driver power' },
        { icon: Box, label: `${counts.tracks || 0} Track`, desc: 'Profiles available' },
      );
    } else if (systemType === 'modular') {
      base.push(
        { icon: Grid3X3, label: `${totalComponents}+`, desc: 'Components' },
        { icon: Settings, label: `${drivers.length}`, desc: 'Driver options' },
        { icon: Gauge, label: `${accessories.length}`, desc: 'Decorative elements' },
        { icon: Box, label: 'Modular', desc: 'Configurable layout' },
      );
    } else {
      base.push(
        { icon: Grid3X3, label: `${counts.fixtures || 0}+`, desc: 'Profile types' },
        { icon: Settings, label: `${counts.tracks || 0}`, desc: 'Channel options' },
        { icon: Gauge, label: `${accessories.length}`, desc: 'Accessories' },
        { icon: Box, label: 'Linear', desc: 'Continuous light' },
      );
    }
    return base;
  };

  // Build marquee items based on system type
  const getMarqueeItems = () => {
    if (systemType === 'magnetic') {
      return [`${typeInfo.voltage} System`, 'DALI Compatible', `${counts.fixtures||0} Luminaires`, `${counts.tracks||0} Track Options`, `${meta.ip_rating||'IP20'} Rated`, 'Magnetic Mounting', `${counts.connectors||0} Connectors`];
    } else if (systemType === 'modular') {
      return ['Modular System', `${totalComponents} Components`, `${drivers.length} Driver Options`, `${accessories.length} Design Elements`, 'Interchangeable', 'Architectural Design'];
    } else {
      return ['Profile System', `${counts.fixtures||0} Profile Types`, `${counts.tracks||0} Channels`, 'Recessed & Surface', 'Continuous Light Lines', `${accessories.length} Accessories`];
    }
  };

  return (
    <div className="bg-white text-[#1A1A1A] min-h-screen" data-testid="system-detail-page">
      <SEO
        title={`${displayName} - ${typeInfo.label} | LUMIBRIGHT`}
        description={typeInfo.description(displayName)}
        type="product"
        schema={generateBreadcrumbSchema([
          { name: 'Home', url: `${BACKEND_URL}/` },
          { name: 'Systems', url: `${BACKEND_URL}/systems` },
          { name: displayName, url: `${BACKEND_URL}/systems/${familyName}` },
        ])}
      />
      <style>{`
        @keyframes fadeUp {
          from { opacity: 0; transform: translateY(30px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fadeUp { animation: fadeUp 0.6s cubic-bezier(0.25,0.46,0.45,0.94); }
      `}</style>

      {/* Breadcrumb */}
      <div className="fixed top-16 left-0 right-0 z-30 bg-white/80 backdrop-blur-sm border-b border-[#F0F0F0]/50">
        <div className="max-w-[1400px] mx-auto px-6 lg:px-12 py-2">
          <nav className="flex items-center gap-2 text-[10px] font-mono uppercase tracking-[0.15em]" data-testid="family-breadcrumb">
            <Link to="/" className="text-[#999] hover:text-[#1A1A1A] transition-colors">Home</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <Link to="/systems" className="text-[#999] hover:text-[#1A1A1A] transition-colors">Systems</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <Link to={typeInfo.categoryPath} className="text-[#999] hover:text-[#1A1A1A] transition-colors">{typeInfo.label}</Link>
            <ChevronRight className="w-3 h-3 text-[#CCC]" />
            <span className="text-[#1A1A1A] font-semibold">{displayName}</span>
          </nav>
        </div>
      </div>

      {/* === HERO with family-specific AI image === */}
      <section className="relative min-h-[85vh] flex items-end overflow-hidden" data-testid="system-hero">
        <div className="absolute inset-0">
          <img
            src={heroError ? '/system-images/omnia.png' : heroImage}
            alt={`${displayName} system installation`}
            className="w-full h-full object-cover"
            loading="eager"
            onError={() => setHeroError(true)}
          />
          {/* Consistent gradient for all families — matches OMNIA style */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-black/20 to-black/10" />
        </div>
        <div className="relative z-10 w-full max-w-[1400px] mx-auto px-6 lg:px-12 pb-20 pt-32">
          <FadeUp>
            <Link
              to={typeInfo.categoryPath}
              className="inline-flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-[0.2em] text-zinc-500 hover:text-white transition-colors mb-6"
            >
              <ChevronLeft className="w-3 h-3" />
              {typeInfo.label}s
            </Link>
          </FadeUp>
          <FadeUp delay={100}>
            <h1 className="text-3xl md:text-4xl lg:text-[4.5vw] tracking-tighter leading-none uppercase mb-6 text-white"
              style={{fontFamily:"var(--font-display)"}} data-testid="system-title">
              {displayName}
            </h1>
          </FadeUp>
          <FadeUp delay={200}>
            <p className="text-lg md:text-xl font-light tracking-wide text-zinc-400 max-w-2xl mb-8" style={{fontFamily:"var(--font-body)"}}>
              {typeInfo.description(displayName)}
            </p>
          </FadeUp>
          <FadeUp delay={300}>
            <div className="flex gap-4 flex-wrap">
              <Button onClick={handleStartConfigurator}
                className="bg-white text-black hover:bg-zinc-200 rounded-none px-8 py-6 text-sm font-bold uppercase tracking-wider"
                data-testid="hero-configure-btn">
                Start Configurator <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
              <Button variant="outline"
                className="border-white/20 text-white hover:bg-white/10 rounded-none px-8 py-6 text-sm font-bold uppercase tracking-wider"
                onClick={() => document.getElementById('product-lines')?.scrollIntoView({ behavior: 'smooth' })}
                data-testid="hero-explore-btn">
                Explore {systemType === 'modular' ? 'Components' : 'Products'}
              </Button>
            </div>
          </FadeUp>
        </div>
      </section>

      {/* === MARQUEE === */}
      <section className="border-y border-[#E8E8E8] py-4 bg-white">
        <Marquee speed={30} gradient={false}>
          {getMarqueeItems().map((item, i) => (
            <span key={i} className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mx-12">
              {item} <span className="text-[#DDD] mx-6">·</span>
            </span>
          ))}
        </Marquee>
      </section>

      {/* === SYSTEM OVERVIEW === */}
      <section className="max-w-[1400px] mx-auto px-6 lg:px-12 py-24">
        <FadeUp>
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">System Overview</p>
          <h2 className="text-4xl md:text-5xl tracking-tight uppercase mb-16" style={{fontFamily:"var(--font-display)"}}>
            <span style={{fontWeight: 300}}>Why </span><span style={{fontWeight: 700}}>{displayName}</span>
          </h2>
        </FadeUp>
        <div className={`grid grid-cols-2 md:grid-cols-4 gap-px bg-[#E8E8E8] border border-[#E8E8E8]`} data-testid="system-specs-grid">
          {getSpecs().map((spec, i) => (
            <FadeUp key={i} delay={i*60}
              className="bg-white p-8 flex flex-col gap-3 group hover:bg-[#FAFAFA] transition-colors duration-300">
              <spec.icon className="w-5 h-5 text-[#BBB] group-hover:text-[#1A1A1A] transition-colors duration-300" />
              <p className="text-2xl font-bold tracking-tight" style={{fontFamily:"var(--font-display)"}}>{spec.label}</p>
              <p className="text-sm text-[#999]">{spec.desc}</p>
            </FadeUp>
          ))}
        </div>
      </section>

      {/* === OMNIA APPLICATION GALLERY (only for OMNIA) === */}
      {displayName === 'OMNIA' && <OmniaApplicationGallery />}

      {/* === TAZYIN GALLERY (only for TAZYIN) === */}
      {displayName === 'TAZYIN' && <TazyinGallery />}

      {/* === CURVED MAGNETO GALLERY === */}
      {displayName === 'CURVED MAGNETO' && <CurvedMagnetoGallery />}

      {/* === BRAID GALLERY === */}
      {displayName === 'BRAID' && <BraidGallery />}

      {/* === BISTRO GALLERY === */}
      {displayName === 'BISTRO' && <BistroGallery />}

      {/* === GENERIC APPLICATION GALLERY (for families with catalogue images but no custom gallery) === */}
      {!['OMNIA', 'TAZYIN', 'CURVED MAGNETO', 'BRAID', 'BISTRO'].includes(displayName) && 
       meta.application_images?.length > 0 && (
        <ApplicationGallery images={meta.application_images} familyName={displayName} />
      )}

      {/* === PRODUCT LINES (fixtures) === */}
      {Object.keys(fixtureGroups).length > 0 && (
        <section id="product-lines" className="bg-[#FAFAFA] py-24">
          <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
            <FadeUp>
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Product Lines</p>
              <h2 className="text-4xl md:text-5xl tracking-tight uppercase" style={{fontFamily:"var(--font-display)"}}>
                <span style={{fontWeight: 300}}>{counts.fixtures||0} </span><span style={{fontWeight: 700}}>Luminaires</span>
              </h2>
              <p className="text-base text-[#777] mt-4 max-w-xl mb-16">
                {systemType === 'magnetic' ? 'Choose from spotlights, linear modules, pendants, and more — all magnetically mounted on a single track.' :
                 systemType === 'modular' ? 'Interchangeable luminaire modules for complete design flexibility.' :
                 'Profile-mounted LED modules for continuous architectural lighting.'}
              </p>
            </FadeUp>
            {Object.entries(fixtureGroups).map(([category, fixtures], idx) => (
              <FadeUp key={category} delay={idx*100} className="mb-16">
                {/* OMNIA / TAZYIN category banner */}
                {displayName === 'OMNIA' && OMNIA_CATEGORY_BANNERS[category] && (
                  <div className="relative overflow-hidden rounded-lg mb-6 h-48 md:h-64">
                    <img src={OMNIA_CATEGORY_BANNERS[category].src} alt={category} className="w-full h-full object-cover" loading="lazy" />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />
                    <div className="absolute bottom-0 left-0 p-6 md:p-8">
                      <h3 className="text-2xl md:text-3xl uppercase tracking-tight text-white" style={{ fontFamily: 'var(--font-display)' }}>{category}</h3>
                      <p className="text-sm text-white/70 mt-1 max-w-md">{OMNIA_CATEGORY_BANNERS[category].caption}</p>
                      <p className="text-xs text-white/50 mt-2">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                    </div>
                  </div>
                )}
                {displayName === 'TAZYIN' && TAZYIN_CATEGORY_BANNERS[category] && (
                  <div className="relative overflow-hidden rounded-lg mb-6 h-48 md:h-64">
                    <img src={TAZYIN_CATEGORY_BANNERS[category].src} alt={category} className="w-full h-full object-cover" loading="lazy" />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />
                    <div className="absolute bottom-0 left-0 p-6 md:p-8">
                      <h3 className="text-2xl md:text-3xl uppercase tracking-tight text-white" style={{ fontFamily: 'var(--font-display)' }}>{category}</h3>
                      <p className="text-sm text-white/70 mt-1 max-w-md">{TAZYIN_CATEGORY_BANNERS[category].caption}</p>
                      <p className="text-xs text-white/50 mt-2">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                    </div>
                  </div>
                )}
                {displayName === 'CURVED MAGNETO' && CURVED_CATEGORY_BANNERS[category] && (
                  <div className="relative overflow-hidden rounded-lg mb-6 h-48 md:h-64">
                    <img src={CURVED_CATEGORY_BANNERS[category].src} alt={category} className="w-full h-full object-cover" loading="lazy" />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />
                    <div className="absolute bottom-0 left-0 p-6 md:p-8">
                      <h3 className="text-2xl md:text-3xl uppercase tracking-tight text-white" style={{ fontFamily: 'var(--font-display)' }}>{category}</h3>
                      <p className="text-sm text-white/70 mt-1 max-w-md">{CURVED_CATEGORY_BANNERS[category].caption}</p>
                      <p className="text-xs text-white/50 mt-2">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                    </div>
                  </div>
                )}
                {displayName === 'BRAID' && BRAID_CATEGORY_BANNERS[category] && (
                  <div className="relative overflow-hidden rounded-lg mb-6 h-48 md:h-64">
                    <img src={BRAID_CATEGORY_BANNERS[category].src} alt={category} className="w-full h-full object-cover" loading="lazy" />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />
                    <div className="absolute bottom-0 left-0 p-6 md:p-8">
                      <h3 className="text-2xl md:text-3xl uppercase tracking-tight text-white" style={{ fontFamily: 'var(--font-display)' }}>{category}</h3>
                      <p className="text-sm text-white/70 mt-1 max-w-md">{BRAID_CATEGORY_BANNERS[category].caption}</p>
                      <p className="text-xs text-white/50 mt-2">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                    </div>
                  </div>
                )}
                {displayName === 'BISTRO' && BISTRO_CATEGORY_BANNERS[category] && (
                  <div className="relative overflow-hidden rounded-lg mb-6 h-48 md:h-64">
                    <img src={BISTRO_CATEGORY_BANNERS[category].src} alt={category} className="w-full h-full object-cover" loading="lazy" />
                    <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/30 to-transparent" />
                    <div className="absolute bottom-0 left-0 p-6 md:p-8">
                      <h3 className="text-2xl md:text-3xl uppercase tracking-tight text-white" style={{ fontFamily: 'var(--font-display)' }}>{category}</h3>
                      <p className="text-sm text-white/70 mt-1 max-w-md">{BISTRO_CATEGORY_BANNERS[category].caption}</p>
                      <p className="text-xs text-white/50 mt-2">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                    </div>
                  </div>
                )}
                {/* Non-enhanced or no banner: show original header */}
                {!((displayName === 'OMNIA' && OMNIA_CATEGORY_BANNERS[category]) || (displayName === 'TAZYIN' && TAZYIN_CATEGORY_BANNERS[category]) || (displayName === 'CURVED MAGNETO' && CURVED_CATEGORY_BANNERS[category]) || (displayName === 'BRAID' && BRAID_CATEGORY_BANNERS[category]) || (displayName === 'BISTRO' && BISTRO_CATEGORY_BANNERS[category])) && (
                <div className="flex justify-between items-end mb-6">
                  <div>
                    <h3 className="text-2xl uppercase tracking-tight" style={{fontFamily:"var(--font-display)"}}>
                      {category}
                    </h3>
                    <p className="text-sm text-[#999] mt-1">{fixtures.length} product{fixtures.length !== 1 ? 's' : ''}</p>
                  </div>
                  <Badge className="bg-[#1A1A1A] text-white border-0 rounded-sm text-xs px-3 py-1">{fixtures.length}</Badge>
                </div>
                )}
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                  {fixtures.map((f, fi) => (
                    <ProductCard key={fi} item={f} familySlug={familyName.toLowerCase()} />
                  ))}
                </div>
              </FadeUp>
            ))}
          </div>
        </section>
      )}

      {/* === COMPONENTS SECTION (for modular systems without fixtures — show drivers + accessories as main content) === */}
      {systemType === 'modular' && Object.keys(fixtureGroups).length === 0 && (
        <section id="product-lines" className="bg-[#FAFAFA] py-24">
          <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
            <FadeUp>
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">System Components</p>
              <h2 className="text-4xl md:text-5xl tracking-tight uppercase" style={{fontFamily:"var(--font-display)"}}>
                <span style={{fontWeight: 300}}>{totalComponents} </span><span style={{fontWeight: 700}}>Components</span>
              </h2>
              <p className="text-base text-[#777] mt-4 max-w-xl mb-16">
                Canopies, drivers, decorative cables, wires, and pendants — mix and match to create your unique modular installation.
              </p>
            </FadeUp>

            {/* Drivers as "Power & Canopy" */}
            {drivers.length > 0 && (
              <FadeUp className="mb-16">
                <div className="flex justify-between items-end mb-6">
                  <div>
                    <h3 className="text-2xl uppercase tracking-tight" style={{fontFamily:"var(--font-display)"}}>
                      Power & Canopy Units
                    </h3>
                    <p className="text-sm text-[#999] mt-1">{drivers.length} options</p>
                  </div>
                  <Badge className="bg-[#1A1A1A] text-white border-0 rounded-sm text-xs px-3 py-1">{drivers.length}</Badge>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                  {drivers.map((d, i) => (
                    <ProductCard key={i} item={d} familySlug={familyName.toLowerCase()} />
                  ))}
                </div>
              </FadeUp>
            )}

            {/* Accessories as "Decorative Elements" */}
            {accessories.length > 0 && (
              <FadeUp delay={200} className="mb-16">
                <div className="flex justify-between items-end mb-6">
                  <div>
                    <h3 className="text-2xl uppercase tracking-tight" style={{fontFamily:"var(--font-display)"}}>
                      Decorative Elements
                    </h3>
                    <p className="text-sm text-[#999] mt-1">{accessories.length} options — cables, wires, pendants & finishes</p>
                  </div>
                  <Badge className="bg-[#1A1A1A] text-white border-0 rounded-sm text-xs px-3 py-1">{accessories.length}</Badge>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                  {accessories.map((a, i) => (
                    <ProductCard key={i} item={a} familySlug={familyName.toLowerCase()} />
                  ))}
                </div>
              </FadeUp>
            )}
          </div>
        </section>
      )}

      {/* === INFRASTRUCTURE (for all systems with tracks/drivers/connectors/accessories) === */}
      {(tracks.length > 0 || drivers.length > 0 || connectors.length > 0 || (systemType === 'modular' && accessories.length > 0)) && Object.keys(fixtureGroups).length > 0 && (
        <section className="max-w-[1400px] mx-auto px-6 lg:px-12 py-24 border-t border-[#E8E8E8]">
          <FadeUp>
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Infrastructure</p>
            <h2 className="text-4xl md:text-5xl tracking-tight uppercase mb-16" style={{fontFamily:"var(--font-display)"}}>
              {systemType === 'profile'
                ? <><span style={{fontWeight:300}}>Channels · </span><span style={{fontWeight:700}}>Drivers</span><span style={{fontWeight:300}}> · </span><span style={{fontWeight:700}}>Accessories</span></>
                : <><span style={{fontWeight:300}}>Tracks · </span><span style={{fontWeight:700}}>Drivers</span><span style={{fontWeight:300}}> · </span><span style={{fontWeight:700}}>Connectors</span></>
              }
            </h2>
          </FadeUp>

          {tracks.length > 0 && (
            <div className="mb-16">
              <h3 className="text-sm font-bold uppercase tracking-[0.15em] text-[#999] mb-6">
                {systemType === 'profile' ? 'Channel Profiles' : 'Track Profiles'} ({tracks.length})
              </h3>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4" data-testid="tracks-grid">
                {tracks.map((t, i) => (
                  <FadeUp key={i} delay={i*50} className="bg-white border border-[#EAEAEA] rounded-lg overflow-hidden hover:shadow-md transition-all duration-300">
                    <div className="aspect-square bg-[#F8F8F8] p-3 flex items-center justify-center">
                      <ProductImage src={t.image} alt={t.base_code} className="p-1" />
                    </div>
                    <div className="p-3 border-t border-[#F0F0F0]">
                      <p className="text-xs font-bold text-center">{t.base_code}</p>
                      <p className="text-[10px] text-[#999] text-center mt-0.5 line-clamp-1">{t.name}</p>
                    </div>
                  </FadeUp>
                ))}
              </div>
            </div>
          )}

          {drivers.length > 0 && (
            <div className="mb-16">
              <h3 className="text-sm font-bold uppercase tracking-[0.15em] text-[#999] mb-6">Power Supplies ({drivers.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {drivers.map((d, i) => (
                  <FadeUp key={i} delay={i*100} className="bg-white border border-[#EAEAEA] rounded-lg p-5 hover:shadow-md transition-all duration-300 flex items-center gap-4">
                    <div className="w-20 h-20 flex-shrink-0 bg-[#F8F8F8] rounded-lg flex items-center justify-center overflow-hidden">
                      <ProductImage src={d.image} alt={d.base_code} className="p-1" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-sm font-bold">{d.base_code}</p>
                      <p className="text-xs text-[#777] mt-1 line-clamp-2">{d.name}</p>
                    </div>
                  </FadeUp>
                ))}
              </div>
            </div>
          )}

          {connectors.length > 0 && (
            <div className="mb-16">
              <h3 className="text-sm font-bold uppercase tracking-[0.15em] text-[#999] mb-6">Connectors & Joiners ({connectors.length})</h3>
              <div className="grid grid-cols-3 md:grid-cols-5 lg:grid-cols-7 gap-3" data-testid="connectors-grid">
                {connectors.slice(0, 21).map((c, i) => (
                  <FadeUp key={i} delay={i*30} className="bg-white border border-[#EAEAEA] rounded-lg overflow-hidden hover:shadow-md transition-all duration-300">
                    <div className="aspect-square bg-[#F8F8F8] p-2 flex items-center justify-center">
                      <ProductImage src={c.image} alt={c.base_code} />
                    </div>
                    <div className="p-2 border-t border-[#F0F0F0]">
                      <p className="text-[10px] font-bold text-center truncate">{c.base_code}</p>
                    </div>
                  </FadeUp>
                ))}
              </div>
            </div>
          )}

          {accessories.length > 0 && (
            <div>
              <h3 className="text-sm font-bold uppercase tracking-[0.15em] text-[#999] mb-6">Accessories ({accessories.length})</h3>
              <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-3">
                {accessories.slice(0, 24).map((a, i) => (
                  <FadeUp key={i} delay={i*30} className="bg-white border border-[#EAEAEA] rounded-lg overflow-hidden hover:shadow-md transition-all duration-300">
                    <div className="aspect-square bg-[#F8F8F8] p-2 flex items-center justify-center">
                      <ProductImage src={a.image} alt={a.base_code} />
                    </div>
                    <div className="p-1.5 border-t border-[#F0F0F0]">
                      <p className="text-[9px] font-bold text-center truncate">{a.base_code}</p>
                    </div>
                  </FadeUp>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* === CTA === */}
      <section className="max-w-[1400px] mx-auto px-6 lg:px-12 py-32">
        <FadeUp>
          <div className="bg-[#1A1A1A] rounded-xl p-12 md:p-20 text-center relative overflow-hidden" data-testid="cta-configurator">
            <div className="relative z-10">
              <p className="text-xs font-bold uppercase tracking-[0.2em] text-zinc-500 mb-6">Ready to Build?</p>
              <h2 className="text-4xl md:text-5xl tracking-tight uppercase mb-6 text-white" style={{fontFamily:"var(--font-display)"}}>
                <span style={{fontWeight: 300}}>Configure </span><span style={{fontWeight: 700}}>Your System</span>
              </h2>
              <p className="text-base text-zinc-400 max-w-xl mx-auto mb-10">
                {systemType === 'modular'
                  ? 'Select canopies, cables, pendants, and finishes. Design your unique modular installation.'
                  : 'Select tracks, luminaires, drivers, and connectors. Get a complete specification in minutes.'}
              </p>
              <Button onClick={handleStartConfigurator}
                className="bg-white text-black hover:bg-zinc-200 rounded-none px-12 py-7 text-sm font-bold uppercase tracking-wider"
                data-testid="start-configurator-btn">
                Start Configurator <ArrowRight className="w-5 h-5 ml-3" />
              </Button>
            </div>
          </div>
        </FadeUp>
      </section>

    </div>
  );
}


function ProductCard({ item, familySlug }) {
  const linkPath = `/lumi-sys/${familySlug}/${item.base_code.toLowerCase()}`;
  return (
    <Link to={linkPath} className="bg-white border border-[#EAEAEA] rounded-lg overflow-hidden group hover:shadow-lg hover:border-[#DDD] transition-all duration-300 cursor-pointer block" data-testid={`product-card-${item.base_code}`}>
      <div className="aspect-square bg-[#F8F8F8] p-3 flex items-center justify-center relative">
        <ProductImage src={item.image} alt={item.base_code} className="p-1" />
        {item.specs?.variant_count > 1 && (
          <span className="absolute top-2 right-2 bg-black/80 text-white text-[10px] font-bold px-1.5 py-0.5 rounded">
            {item.specs.variant_count} SKUs
          </span>
        )}
      </div>
      <div className="p-3 border-t border-[#F0F0F0]">
        <p className="text-[11px] font-mono text-[#999] tracking-wider">{item.base_code}</p>
        <p className="text-xs text-[#555] mt-0.5 line-clamp-2">{item.name}</p>
        {item.specs?.power && (
          <p className="text-[10px] text-[#999] mt-1">{item.specs.power}</p>
        )}
      </div>
    </Link>
  );
}


export default SystemFamilyDetail;