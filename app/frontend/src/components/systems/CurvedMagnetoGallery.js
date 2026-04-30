/**
 * CURVED MAGNETO Application Gallery — Editorial image sections
 * Images extracted from PDF catalogue.
 * Only rendered on the CURVED MAGNETO system detail page.
 */
import React, { useState } from 'react';
import { X, ChevronLeft, ChevronRight, Maximize2 } from 'lucide-react';

const BASE = '/images/systems/curved-magneto/application';

/* Gallery images — UNIQUE set, no overlap with category banners below */
const CURVED_IMAGES = [
  { src: `${BASE}/page3_img1.jpg`, caption: 'Curved Magnetic Track — Interior Application' },
  { src: `${BASE}/page4_img5.jpg`, caption: 'Curved Track — Modern Living Space' },
  { src: `${BASE}/page5_img1.jpg`, caption: 'Curved Track System — Ambient Lighting' },
  { src: `${BASE}/page10_img1.jpg`, caption: 'Curved Magneto — Architectural Installation' },
  { src: `${BASE}/page3_img6.jpg`, caption: 'Curved Track — Product Detail' },
  { src: `${BASE}/page4_img1.jpg`, caption: 'Suspended Curved System — Close Up' },
  { src: `${BASE}/page4_img2.jpg`, caption: 'Surface Mounted Curved Track' },
  { src: `${BASE}/page3_img3.jpg`, caption: 'Linear Module — Track Detail' },
  { src: `${BASE}/page3_img5.jpg`, caption: 'Full Circle Track — Ceiling Installation' },
];

/* Category banners — UNIQUE set, no overlap with gallery above */
export const CURVED_CATEGORY_BANNERS = {
  'Magnetic Spot Light': { src: `${BASE}/page1_img1.jpg`, caption: 'Precision directional spotlights on curved magnetic track' },
  'Magnetic Linear Light': { src: `${BASE}/page1_img2.jpg`, caption: 'Diffused linear modules for continuous illumination' },
  'Magnetic Wall Washer': { src: `${BASE}/page2_img1.jpg`, caption: 'Wide-beam wall wash panels for uniform lighting' },
  'Magnetic Pendant Light': { src: `${BASE}/page10_img2.jpg`, caption: 'Suspended decorative fixtures for statement interiors' },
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

export default function CurvedMagnetoGallery() {
  const [lightbox, setLightbox] = useState(null);

  return (
    <section className="py-24 bg-white" data-testid="curved-magneto-gallery-section">
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
        <div className="mb-12">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Application Gallery</p>
          <h2 className="text-4xl md:text-5xl tracking-tight uppercase" style={{ fontFamily: 'var(--font-display)' }}>
            <span style={{ fontWeight: 300 }}>Curved </span><span style={{ fontWeight: 700 }}>Magneto</span>
          </h2>
          <p className="text-base text-[#777] mt-4 max-w-2xl">
            A minimalistic 24V curved track lighting system with magnetic connection.
            Available in full circle, half, and quarter curve configurations with custom RAL finishes.
          </p>
        </div>

        {/* Editorial grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {/* Hero — spans 2 cols */}
          <button onClick={() => setLightbox({ images: CURVED_IMAGES, startIndex: 0 })} className="relative group overflow-hidden col-span-2 row-span-2 aspect-[4/3] bg-[#F5F5F5]">
            <img src={CURVED_IMAGES[0].src} alt={CURVED_IMAGES[0].caption} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" loading="lazy" />
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
            <div className="absolute bottom-0 left-0 right-0 p-5 translate-y-2 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
              <p className="text-white text-sm font-medium">{CURVED_IMAGES[0].caption}</p>
            </div>
            <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity duration-300"><Maximize2 className="w-5 h-5 text-white/80" /></div>
          </button>

          {CURVED_IMAGES.slice(1).map((img, i) => (
            <button key={i} onClick={() => setLightbox({ images: CURVED_IMAGES, startIndex: i + 1 })} className="relative group overflow-hidden aspect-square bg-[#F5F5F5]">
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
