import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import SEO, { organizationSchema } from '../../components/SEO';
import { optimizedSrc } from '../../lib/image-cdn';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/* ─── Flat grid: products + catalogues, no section headings ─── */
const GRID_ITEMS = [
  // Indoor
  { t: 'f', family: 'RAYOS', tag: 'Precision track light', col: 'lumi-indoor', slug: 'rayos' },
  { t: 'f', family: 'HIRA', tag: 'Focused brilliance', col: 'lumi-indoor', slug: 'hira' },
  { t: 'f', family: 'DUNA', tag: 'Subtle elegance', col: 'lumi-indoor', slug: 'duna' },
  { t: 'f', family: 'VHILSA 2', tag: 'Recessed clarity', col: 'lumi-indoor', slug: 'vhilsa-2' },
  { t: 'f', family: 'MISENO', tag: 'Architectural accent', col: 'lumi-indoor', slug: 'miseno' },
  { t: 'c', id: 1, catType: 'catalogues', title: 'Indoor Catalogue 2025', sub: '4,000+ Smart LED Solutions', thumb: '/catalogues/thumbnails/lbp.jpg' },
  // Outdoor
  { t: 'f', family: 'OCCHIO', tag: 'Outdoor precision', col: 'lumi-outdoor', slug: 'occhio' },
  { t: 'f', family: 'IMEX', tag: 'Rugged illumination', col: 'lumi-outdoor', slug: 'imex' },
  { t: 'f', family: 'SIRI', tag: 'Garden elegance', col: 'lumi-outdoor', slug: 'siri' },
  { t: 'f', family: 'EIBAR', tag: 'Path & bollard', col: 'lumi-outdoor', slug: 'eibar' },
  { t: 'f', family: 'BAIGIO', tag: 'Wall-mount accent', col: 'lumi-outdoor', slug: 'baigio' },
  { t: 'f', family: 'KILLIN', tag: 'Landscape power', col: 'lumi-outdoor', slug: 'killin' },
  { t: 'f', family: 'ASHER', tag: 'Architectural outdoor', col: 'lumi-outdoor', slug: 'asher' },
  { t: 'c', id: 16, catType: 'catalogues', title: 'Outdoor Catalogue', sub: 'IP-Rated Lighting Range', thumb: '/catalogues/thumbnails/outdoor-vol4.jpg' },
  // Pro (lumi-arc)
  { t: 'f', family: 'LIBEL', tag: 'Linear precision', col: 'lumi-arc', slug: 'libel' },
  { t: 'f', family: 'DUSTIN', tag: 'Profile innovation', col: 'lumi-arc', slug: 'dustin' },
  { t: 'f', family: 'HAWK', tag: 'Architectural flood', col: 'lumi-arc', slug: 'hawk' },
  { t: 'f', family: 'ENTRAZE', tag: 'Entrance lighting', col: 'lumi-arc', slug: 'entraze' },
  { t: 'c', id: 4, catType: 'catalogues', title: 'LUMIARC Concept', sub: 'Lighting Design Trends', thumb: '/catalogues/thumbnails/lumiarc-catelog.jpg' },
  // Deco
  { t: 'f', family: 'AZENDI', tag: 'Sculptural pendant', col: 'lumi-deco', slug: 'azendi' },
  { t: 'f', family: 'Floral', tag: 'Organic form', col: 'lumi-deco', slug: 'floral' },
  { t: 'f', family: 'Sailboat', tag: 'Nautical charm', col: 'lumi-deco', slug: 'sailboat' },
  { t: 'f', family: 'Danilo', tag: 'Modern classic', col: 'lumi-deco', slug: 'danilo' },
  { t: 'f', family: 'CLOUD', tag: 'Ethereal glow', col: 'lumi-deco', slug: 'cloud' },
  { t: 'c', id: 7, catType: 'catalogues', title: 'LUMIDECO Designer', sub: 'Premium Decorative Range', thumb: '/catalogues/thumbnails/lumideco-designer-collections.jpg' },
  { t: 'f', family: 'OMNIA', tag: 'Premium downlight', col: 'lumi-indoor', slug: 'omnia' },
  { t: 'c', id: 8, catType: 'quickbooks', title: 'LUMIPRO QuickBook', sub: 'Vol 5.1 Technical Guide', thumb: '/catalogues/thumbnails/lumipro-quickbook.jpg' },
  // Brick
  { t: 'f', family: 'BRICK', tag: 'Recessed wall light', col: 'lumi-brick', slug: 'brick' },
  { t: 'f', family: 'PIXNIC', tag: 'Compact brick LED', col: 'lumi-brick', slug: 'pixnic' },
  { t: 'c', id: 4, catType: 'quickbooks', title: 'LUMIBRICK QuickBook', sub: 'Brick & In-ground Range', thumb: '/catalogues/thumbnails/lumibrick-quickbook-2020.jpg' },
  // Flex
  { t: 'f', family: 'SMD 5050', tag: 'High-output strip', col: 'lumi-flex', slug: 'smd-5050' },
  { t: 'f', family: 'STANDARD SERIES', tag: 'Versatile LED strip', col: 'lumi-flex', slug: 'standard-series' },
  { t: 'f', family: 'COB STRIP', tag: 'Seamless dot-free', col: 'lumi-flex', slug: 'cob-strip' },
  { t: 'f', family: 'FLEXI GRAZER', tag: 'Wall grazing strip', col: 'lumi-flex', slug: 'flexi-grazer' },
  { t: 'c', id: 14, catType: 'catalogues', title: 'LUMIFLEX Catalogue', sub: 'Flexible LED Strip Range', thumb: '/catalogues/thumbnails/lumiflex-vol4.jpg' },
  // Acoustic (correct families)
  { t: 'f', family: 'AILES', tag: 'Acoustic baffle', col: 'lumi-acoustic', slug: 'ailes', img: '/product-images/LAC0004.jpg' },
  { t: 'f', family: 'CILINDRO', tag: 'Cylinder pendant', col: 'lumi-acoustic', slug: 'cilindro', img: '/product-images/LAC0006.jpg' },
  { t: 'f', family: 'FOCO', tag: 'Precision floodlight', col: 'lumi-arc', slug: 'foco' },
  { t: 'f', family: 'LINTO', tag: 'Linear profile', col: 'lumi-arc', slug: 'linto' },
  { t: 'f', family: 'NEXTRON', tag: 'High-power flood', col: 'lumi-arc', slug: 'nextron' },
  { t: 'c', id: 2, catType: 'catalogues', title: 'Acoustic Collections', sub: 'Sound & Light Integration', thumb: '/catalogues/thumbnails/acoustic-p.jpg' },
  // Tronix
  { t: 'f', family: 'LUMITRONIX', tag: 'Touch controller', col: 'lumi-tronix', slug: 'lumitronix', img: '/product-images/LTXRF2820RGBW.png' },
  { t: 'f', family: 'SMD 2835', tag: 'LED module', col: 'lumi-tronix', slug: 'smd-2835' },
  { t: 'c', id: 11, catType: 'quickbooks', title: 'LUMITRONIX QuickBook', sub: 'Modules & Drivers Guide', thumb: '/catalogues/thumbnails/lumitronix.jpg' },
];

function ExploreGrid() {
  const [imgMap, setImgMap] = useState({});

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/product-families?limit=1000`)
      .then(r => r.json())
      .then(data => {
        const m = {};
        (data.families || []).forEach(f => {
          if (!m[f.family]) m[f.family] = f.image_url;
        });
        setImgMap(m);
      })
      .catch(() => {});
  }, []);

  return (
    <section className="bg-white" data-testid="home-explore-grid">
      {/* Header */}
      <div className="text-center pt-24 pb-14 px-6">
        <p className="text-[11px] uppercase tracking-widest text-gray-400 mb-5" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
          PRODUCT RANGE
        </p>
        <h2 className="text-4xl sm:text-5xl leading-tight uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
          <span style={{ fontWeight: 300 }}>EXPLORE </span>
          <span style={{ fontWeight: 700 }}>PRODUCTS</span>
        </h2>
      </div>

      {/* Continuous 4-col grid — catalogues are the only visual separators */}
      <div className="max-w-[1400px] mx-auto px-4 sm:px-6">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          {GRID_ITEMS.map((item, i) =>
            item.t === 'c'
              ? <CatalogueCard key={`c${item.catType}${item.id}-${i}`} item={item} />
              : <FamilyCard key={`f${item.slug}`} item={item} image={item.img || imgMap[item.family]} />
          )}
        </div>
      </div>

      {/* Bottom actions */}
      <div className="flex flex-wrap items-center justify-center gap-4 py-16 px-6">
        <Link to="/products">
          <button className="px-10 py-4 bg-black text-white rounded-none hover:bg-gray-800 transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
            VIEW ALL FAMILIES
          </button>
        </Link>
        <Link to="/catalogues">
          <button className="px-10 py-4 bg-white text-black border border-black rounded-none hover:bg-black hover:text-white transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
            ALL CATALOGUES
          </button>
        </Link>
      </div>
    </section>
  );
}

/* ─── Family Card — clean white, bold name ─── */
function FamilyCard({ item, image }) {
  return (
    <Link
      to={`/${item.col}/${item.slug}`}
      className="group relative bg-white border border-gray-100 overflow-hidden"
      style={{ aspectRatio: '5 / 4' }}
      data-testid={`explore-family-${item.slug}`}
    >
      <div className="absolute top-3 left-3 z-10">
        <h4 className="text-sm sm:text-[15px] text-gray-900 leading-tight tracking-wide uppercase" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 800 }}>
          {item.family}
        </h4>
        <p className="text-[9px] sm:text-[10px] text-gray-400 mt-0.5" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, letterSpacing: '0.04em' }}>
          {item.tag}
        </p>
      </div>

      <div className="absolute inset-0 pt-12 p-3 overflow-hidden">
        {image ? (
          <img
            src={optimizedSrc(image, { w: 400 })}
            alt={item.family}
            className="w-full h-full object-contain group-hover:scale-105 transition-transform duration-500"
            loading="lazy"
            decoding="async"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <span className="text-gray-200 text-[10px] uppercase tracking-wider">{item.family}</span>
          </div>
        )}
      </div>
    </Link>
  );
}

/* ─── Catalogue Card — dark overlay ─── */
function CatalogueCard({ item }) {
  return (
    <Link
      to={`/catalogues/${item.catType}/${item.id}`}
      className="group relative bg-black overflow-hidden"
      style={{ aspectRatio: '5 / 4' }}
      data-testid={`explore-catalogue-${item.catType}-${item.id}`}
    >
      <img src={optimizedSrc(item.thumb, { w: 400 })} alt={item.title} className="absolute inset-0 w-full h-full object-cover opacity-55 group-hover:opacity-75 group-hover:scale-105 transition-all duration-500" loading="lazy" />
      <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />
      <div className="absolute bottom-4 left-3 right-3 z-10">
        <h4 className="text-xs sm:text-sm text-white leading-tight mb-0.5 tracking-wide uppercase" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 800 }}>
          {item.title}
        </h4>
        <p className="text-[9px] sm:text-[10px] text-white/50 mb-2" style={{ fontFamily: 'Inter, system-ui' }}>
          {item.sub}
        </p>
        <span className="inline-block px-3 py-1 border border-white/50 text-white text-[8px] uppercase tracking-widest group-hover:bg-white group-hover:text-black transition-colors duration-300">
          EXPLORE
        </span>
      </div>
    </Link>
  );
}

/* ═══════════════════════════════════════════════════════ */
export default function PublicHome() {
  return (
    <>
      <SEO
        title="LUMIBRIGHT | Professional LED Lighting Solutions | Architectural & Commercial"
        description="LUMIBRIGHT offers premium LED lighting solutions for architects, designers, and contractors. Explore 10 collections including track lighting, downlights, outdoor fixtures, and flexible LED systems."
        keywords="LED lighting, architectural lighting, commercial lighting, track lights, downlights, outdoor lighting, professional lighting, UK lighting manufacturer"
        type="website"
        schema={organizationSchema}
      />

      <div className="min-h-screen bg-white">
        {/* Hero Video */}
        <section className="relative h-[100svh] overflow-hidden" data-testid="home-hero">
          <div className="absolute inset-0 w-full h-full">
            <video autoPlay loop muted playsInline poster={optimizedSrc('/hero-poster.jpg', { w: 1920, q: 'high' })} className="absolute inset-0 w-full h-full object-cover" style={{ filter: 'brightness(0.55)' }} fetchPriority="high" preload="auto" data-testid="hero-video">
              <source src="/hero-video.mp4" type="video/mp4" />
            </video>
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-black/20" />
          </div>
          <div className="relative z-10 h-full flex items-center justify-center text-center px-6">
            <h1 className="text-6xl sm:text-7xl lg:text-8xl text-white leading-none uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em' }}>
              <span style={{ fontWeight: 300 }}>INSPIRED </span>
              <span className="lowercase text-5xl sm:text-6xl lg:text-7xl" style={{ fontWeight: 300, opacity: 0.7 }}>by</span>
              <span style={{ fontWeight: 700 }}> LIGHT</span>
            </h1>
          </div>
          <div className="absolute bottom-8 left-1/2 -translate-x-1/2 z-10">
            <div className="animate-bounce">
              <div className="w-6 h-10 border-2 border-white/50 rounded-full flex justify-center pt-2">
                <div className="w-1 h-2 bg-white/50 rounded-full" />
              </div>
            </div>
          </div>
        </section>

        {/* Explore Products Grid */}
        <ExploreGrid />

        {/* CTA */}
        <section className="py-32 bg-black text-center px-6">
          <div className="max-w-3xl mx-auto">
            <p className="text-[11px] uppercase tracking-widest text-white/50 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>GET STARTED</p>
            <h2 className="text-5xl sm:text-6xl text-white uppercase leading-tight mb-12" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
              <span style={{ fontWeight: 300 }}>ILLUMINATE YOUR </span>
              <span style={{ fontWeight: 700 }}>VISION</span>
            </h2>
            <Link to="/products">
              <button className="px-12 py-5 bg-white text-black rounded-none hover:bg-gray-100 transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
                EXPLORE PRODUCTS
              </button>
            </Link>
          </div>
        </section>
      </div>
    </>
  );
}
