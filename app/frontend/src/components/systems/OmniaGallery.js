/**
 * OMNIA Application Gallery — Editorial image sections
 * Uses real application/installation photos provided by client.
 * Only rendered on the OMNIA system detail page.
 */
import React, { useState } from 'react';
import { X, ChevronLeft, ChevronRight, Maximize2 } from 'lucide-react';

const BASE = '/images/systems/omnia/application';

/* Image data with categories and captions */
const OMNIA_IMAGES = {
  spotlights: [
    { src: `${BASE}/omniaaa-01.jpg`, caption: 'Living Room — Accent Spotlighting', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-02.jpg`, caption: 'Bedroom — Ambient Track Lighting', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-03.jpg`, caption: 'Open Plan Living — Directional Spots', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-10.jpg`, caption: 'Lounge Area — Feature Lighting', aspect: 'square' },
    { src: `${BASE}/omniaaa-11.jpg`, caption: 'Dining Space — Ceiling Track Design', aspect: 'square' },
  ],
  pendants: [
    { src: `${BASE}/omniaaa-05.jpg`, caption: 'Decorative Pendants — Colour Collection', aspect: 'square' },
    { src: `${BASE}/omniaaa-06.jpg`, caption: 'Sculptural Pendants — Mountain Series', aspect: 'square' },
    { src: `${BASE}/omniaaa-08.jpg`, caption: 'Pendant Cluster — Entrance Hall', aspect: 'square' },
    { src: `${BASE}/omniaaa-12.jpg`, caption: 'Outdoor Terrace — Suspended Pendants', aspect: 'square' },
    { src: `${BASE}/omniaaa-13.jpg`, caption: 'Gold Pendants — Minimalist Interior', aspect: 'square' },
    { src: `${BASE}/omniaaa-14.jpg`, caption: 'Pendant Globe Collection', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-15.jpg`, caption: 'Bedroom — Hanging Spot Pendants', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-16.jpg`, caption: 'Suite — Pendant Track Lighting', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-20.jpg`, caption: 'Dining Table — Pendant Arrangement', aspect: 'square' },
    { src: `${BASE}/omniaaa-21.jpg`, caption: 'Dining Detail — Pendant Composition', aspect: 'square' },
    { src: `${BASE}/omniaaa-23.jpg`, caption: 'Modern Living — Black Pendant', aspect: 'square' },
    { src: `${BASE}/omniaaa-28.jpg`, caption: 'Minimalist — Geometric Pendant', aspect: 'square' },
  ],
  linear: [
    { src: `${BASE}/omniaaa-22.jpg`, caption: 'Kitchen Island — Linear Track Ceiling', aspect: 'square' },
    { src: `${BASE}/omniaaa-24.jpg`, caption: 'Modern Kitchen — Architectural Tracks', aspect: 'square' },
    { src: `${BASE}/omniaaa-25.jpg`, caption: 'Corridor — Recessed Linear System', aspect: 'square' },
    { src: `${BASE}/omniaaa-29.jpg`, caption: 'Living Room — Clean Linear Installation', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-30.jpg`, caption: 'Open Plan — Linear Track Design', aspect: 'square' },
    { src: `${BASE}/omniaaa-31.jpg`, caption: 'Residential — Continuous Light Lines', aspect: 'square' },
    { src: `${BASE}/omniaaa-32.jpg`, caption: 'Showroom — Architectural Track Lighting', aspect: 'square' },
    { src: `${BASE}/omniaaa-33.jpg`, caption: 'Interior — Warm Linear Illumination', aspect: 'square' },
    { src: `${BASE}/omniaaa-34.jpg`, caption: 'Kitchen — Overhead Linear System', aspect: 'square' },
    { src: `${BASE}/omniaaa-35.jpg`, caption: 'Kitchen Dining — Integrated Tracks', aspect: 'square' },
  ],
  mixed: [
    { src: `${BASE}/omniaaa-09.jpg`, caption: 'Mixed Installation — Spots & Pendants', aspect: 'square' },
    { src: `${BASE}/omniaaa-18.jpg`, caption: 'Dining — Pendant & Spot Combination', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-19.jpg`, caption: 'Living Room — Full System Integration', aspect: 'landscape' },
    { src: `${BASE}/omniaaa-26.jpg`, caption: 'Lounge — Combined Track Fixtures', aspect: 'square' },
    { src: `${BASE}/omniaaa-27.jpg`, caption: 'Dining Room — Multi-Fixture Design', aspect: 'square' },
  ],
};

/* Category banner images for product line sections */
export const OMNIA_CATEGORY_BANNERS = {
  'Magnetic Spot Light': { src: `${BASE}/omniaaa-04.jpg`, caption: 'Precision directional lighting for architectural spaces' },
  'Magnetic Pendant Light': { src: `${BASE}/omniaaa-17.jpg`, caption: 'Decorative suspended luminaires for statement interiors' },
  'Magnetic Linear Light': { src: `${BASE}/omniaaa-29.jpg`, caption: 'Continuous light lines for clean architectural aesthetics' },
};

/* Configurator step context images */
export const OMNIA_CONFIGURATOR_IMAGES = {
  mounting: {
    recessed: `${BASE}/omniaaa-01.jpg`,
    surface: `${BASE}/omniaaa-24.jpg`,
    suspended: `${BASE}/omniaaa-12.jpg`,
  },
  lightingType: {
    spotlight: `${BASE}/omniaaa-03.jpg`,
    pendant: `${BASE}/omniaaa-13.jpg`,
    linear: `${BASE}/omniaaa-29.jpg`,
  },
  fixtures: `${BASE}/omniaaa-14.jpg`,
  general: `${BASE}/omniaaa-19.jpg`,
};

const TABS = [
  { id: 'all', label: 'All' },
  { id: 'spotlights', label: 'Spotlights' },
  { id: 'pendants', label: 'Pendants' },
  { id: 'linear', label: 'Linear' },
  { id: 'mixed', label: 'Combined' },
];

function Lightbox({ images, startIndex, onClose }) {
  const [idx, setIdx] = useState(startIndex);
  const img = images[idx];
  if (!img) return null;

  return (
    <div className="fixed inset-0 z-[9999] bg-black/95 flex items-center justify-center" onClick={onClose} data-testid="lightbox-overlay">
      <button onClick={onClose} className="absolute top-6 right-6 text-white/60 hover:text-white z-10" data-testid="lightbox-close">
        <X className="w-6 h-6" />
      </button>
      <button
        onClick={(e) => { e.stopPropagation(); setIdx(i => Math.max(0, i - 1)); }}
        className="absolute left-4 md:left-8 text-white/40 hover:text-white z-10 p-2"
        style={{ display: idx === 0 ? 'none' : 'block' }}
        data-testid="lightbox-prev"
      >
        <ChevronLeft className="w-8 h-8" />
      </button>
      <button
        onClick={(e) => { e.stopPropagation(); setIdx(i => Math.min(images.length - 1, i + 1)); }}
        className="absolute right-4 md:right-8 text-white/40 hover:text-white z-10 p-2"
        style={{ display: idx === images.length - 1 ? 'none' : 'block' }}
        data-testid="lightbox-next"
      >
        <ChevronRight className="w-8 h-8" />
      </button>
      <div className="max-w-[90vw] max-h-[85vh] flex flex-col items-center" onClick={(e) => e.stopPropagation()}>
        <img src={img.src} alt={img.caption} className="max-w-full max-h-[80vh] object-contain" />
        <p className="text-white/70 text-sm mt-4 text-center">{img.caption}</p>
        <p className="text-white/30 text-xs mt-1">{idx + 1} / {images.length}</p>
      </div>
    </div>
  );
}

export default function OmniaApplicationGallery() {
  const [activeTab, setActiveTab] = useState('all');
  const [lightbox, setLightbox] = useState(null);

  const getImages = () => {
    if (activeTab === 'all') {
      return [...OMNIA_IMAGES.spotlights, ...OMNIA_IMAGES.pendants.slice(0, 6), ...OMNIA_IMAGES.linear.slice(0, 5), ...OMNIA_IMAGES.mixed];
    }
    return OMNIA_IMAGES[activeTab] || [];
  };

  const images = getImages();

  const openLightbox = (globalIdx) => {
    setLightbox({ images, startIndex: globalIdx });
  };

  return (
    <section className="py-24 bg-white" data-testid="omnia-gallery-section">
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
        {/* Section Header */}
        <div className="mb-12">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Application Gallery</p>
          <h2 className="text-4xl md:text-5xl tracking-tight uppercase" style={{ fontFamily: 'var(--font-display)' }}>
            <span style={{ fontWeight: 300 }}>OMNIA in </span><span style={{ fontWeight: 700 }}>Context</span>
          </h2>
          <p className="text-base text-[#777] mt-4 max-w-2xl">
            Explore how OMNIA magnetic track lighting transforms residential and commercial spaces 
            with spotlights, pendants, and linear modules — all on a single 48V track.
          </p>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-10 overflow-x-auto pb-2" data-testid="gallery-tabs">
          {TABS.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-5 py-2 text-xs font-bold uppercase tracking-[0.15em] transition-all duration-200 whitespace-nowrap ${
                activeTab === tab.id
                  ? 'bg-[#1A1A1A] text-white'
                  : 'bg-[#F5F5F5] text-[#999] hover:bg-[#EAEAEA] hover:text-[#666]'
              }`}
              data-testid={`gallery-tab-${tab.id}`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Featured Hero (first 2 images large) */}
        {images.length >= 2 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
            {images.slice(0, 2).map((img, i) => (
              <button
                key={i}
                onClick={() => openLightbox(i)}
                className="relative group overflow-hidden aspect-[4/3] bg-[#F5F5F5]"
                data-testid={`gallery-featured-${i}`}
              >
                <img src={img.src} alt={img.caption} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" loading="lazy" />
                <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                <div className="absolute bottom-0 left-0 right-0 p-5 translate-y-2 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
                  <p className="text-white text-sm font-medium">{img.caption}</p>
                </div>
                <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                  <Maximize2 className="w-5 h-5 text-white/80" />
                </div>
              </button>
            ))}
          </div>
        )}

        {/* Grid (remaining images) */}
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
          {images.slice(2).map((img, i) => (
            <button
              key={i + 2}
              onClick={() => openLightbox(i + 2)}
              className="relative group overflow-hidden aspect-square bg-[#F5F5F5]"
              data-testid={`gallery-item-${i + 2}`}
            >
              <img src={img.src} alt={img.caption} className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" loading="lazy" />
              <div className="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-colors duration-300" />
              <div className="absolute bottom-0 left-0 right-0 p-3 translate-y-1 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
                <p className="text-white text-xs">{img.caption}</p>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Lightbox */}
      {lightbox && (
        <Lightbox
          images={lightbox.images}
          startIndex={lightbox.startIndex}
          onClose={() => setLightbox(null)}
        />
      )}
    </section>
  );
}
