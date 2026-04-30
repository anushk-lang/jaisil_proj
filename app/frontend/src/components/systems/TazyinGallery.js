/**
 * TAZYIN Application Gallery — Editorial image sections
 * Uses real product/family photos provided by client.
 * Only rendered on the TAZYIN system detail page.
 */
import React, { useState } from 'react';
import { X, ChevronLeft, ChevronRight, Maximize2 } from 'lucide-react';

const BASE = '/images/systems/tazyin/application';

const TAZYIN_IMAGES = [
  { src: `${BASE}/tazyin-family.jpg`, caption: 'TAZYIN Series — Complete Family Overview', aspect: 'landscape' },
  { src: `${BASE}/tazyin.jpg`, caption: 'TAZYIN — Magnetic Track Lighting System', aspect: 'landscape' },
  { src: `${BASE}/tazyin-series.jpg`, caption: 'TAZYIN Series — Product Range', aspect: 'landscape' },
  { src: `${BASE}/tazyin-family2.jpg`, caption: 'TAZYIN — Full System Components', aspect: 'portrait' },
  { src: `${BASE}/tazyin-diecasting-aluminum.jpg`, caption: 'Precision Die-Cast Aluminium Construction', aspect: 'landscape' },
  { src: `${BASE}/1.jpg`, caption: 'TAZYIN — Interior Application', aspect: 'landscape' },
  { src: `${BASE}/lbmg435.jpg`, caption: 'LBMG435 — Magnetic Globe Pendant', aspect: 'square' },
];

export const TAZYIN_CATEGORY_BANNERS = {
  'Magnetic Spot Light': { src: `${BASE}/tazyin.jpg`, caption: 'Precision spotlights with OSRAM & Everlight chips' },
  'Magnetic Linear Spot': { src: `${BASE}/tazyin-series.jpg`, caption: 'Directional linear modules for focused illumination' },
  'Magnetic Wall Washer': { src: `${BASE}/tazyin-diecasting-aluminum.jpg`, caption: 'Uniform wall washing with PC diffuser technology' },
  'Magnetic Linear Light': { src: `${BASE}/tazyin-family.jpg`, caption: 'Continuous linear light bars for architectural lines' },
  'Magnetic Pendant Light': { src: `${BASE}/lbmg435.jpg`, caption: 'Suspended decorative fixtures for statement interiors' },
};

function Lightbox({ images, startIndex, onClose }) {
  const [idx, setIdx] = useState(startIndex);
  const img = images[idx];
  if (!img) return null;
  return (
    <div className="fixed inset-0 z-[9999] bg-black/95 flex items-center justify-center" onClick={onClose}>
      <button onClick={onClose} className="absolute top-6 right-6 text-white/60 hover:text-white z-10"><X className="w-6 h-6" /></button>
      <button onClick={(e) => { e.stopPropagation(); setIdx(i => Math.max(0, i - 1)); }} className="absolute left-4 md:left-8 text-white/40 hover:text-white z-10 p-2" style={{ display: idx === 0 ? 'none' : 'block' }}><ChevronLeft className="w-8 h-8" /></button>
      <button onClick={(e) => { e.stopPropagation(); setIdx(i => Math.min(images.length - 1, i + 1)); }} className="absolute right-4 md:right-8 text-white/40 hover:text-white z-10 p-2" style={{ display: idx === images.length - 1 ? 'none' : 'block' }}><ChevronRight className="w-8 h-8" /></button>
      <div className="max-w-[90vw] max-h-[85vh] flex flex-col items-center" onClick={(e) => e.stopPropagation()}>
        <img src={img.src} alt={img.caption} className="max-w-full max-h-[80vh] object-contain" />
        <p className="text-white/70 text-sm mt-4 text-center">{img.caption}</p>
        <p className="text-white/30 text-xs mt-1">{idx + 1} / {images.length}</p>
      </div>
    </div>
  );
}

export default function TazyinGallery() {
  const [lightbox, setLightbox] = useState(null);

  return (
    <section className="py-24 bg-white" data-testid="tazyin-gallery-section">
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
        <div className="mb-12">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Product Gallery</p>
          <h2 className="text-4xl md:text-5xl tracking-tight uppercase" style={{ fontFamily: 'var(--font-display)' }}>
            <span style={{ fontWeight: 300 }}>TAZYIN </span><span style={{ fontWeight: 700 }}>Series</span>
          </h2>
          <p className="text-base text-[#777] mt-4 max-w-2xl">
            Die-cast aluminium magnetic track system with OSRAM and Everlight chip options.
            Available in spotlights, linear modules, wall washers, and pendant configurations.
          </p>
        </div>

        {/* Editorial grid: 1 hero + 2 side + 4 small */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {/* Hero image - spans 2 cols */}
          <button onClick={() => setLightbox({ images: TAZYIN_IMAGES, startIndex: 0 })} className="relative group overflow-hidden col-span-2 row-span-2 aspect-[4/3] bg-[#F5F5F5]">
            <img src={TAZYIN_IMAGES[0].src} alt={TAZYIN_IMAGES[0].caption} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" loading="lazy" />
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
            <div className="absolute bottom-0 left-0 right-0 p-5 translate-y-2 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
              <p className="text-white text-sm font-medium">{TAZYIN_IMAGES[0].caption}</p>
            </div>
            <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300"><Maximize2 className="w-5 h-5 text-white/80" /></div>
          </button>

          {/* Remaining images */}
          {TAZYIN_IMAGES.slice(1).map((img, i) => (
            <button key={i} onClick={() => setLightbox({ images: TAZYIN_IMAGES, startIndex: i + 1 })} className="relative group overflow-hidden aspect-square bg-[#F5F5F5]">
              <img src={img.src} alt={img.caption} className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" loading="lazy" />
              <div className="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-colors duration-300" />
              <div className="absolute bottom-0 left-0 right-0 p-3 translate-y-1 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
                <p className="text-white text-xs">{img.caption}</p>
              </div>
            </button>
          ))}
        </div>
      </div>

      {lightbox && <Lightbox images={lightbox.images} startIndex={lightbox.startIndex} onClose={() => setLightbox(null)} />}
    </section>
  );
}
