/**
 * BRAID Application Gallery — Real application photos from MODULAR.pdf pages 52-60
 */
import React, { useState } from 'react';
import { X, ChevronLeft, ChevronRight, Maximize2 } from 'lucide-react';

const BASE = '/product-images';

const BRAID_IMAGES = {
  pendants: [
    { src: `${BASE}/BRAID_app_53.jpeg`, caption: 'Braided Cable Pendant — Warm Ambiance' },
    { src: `${BASE}/BRAID_app_54.png`, caption: 'Pendant Cluster — Hospitality Interior' },
    { src: `${BASE}/BRAID_app_55.png`, caption: 'Multi-Level Pendant Arrangement' },
  ],
  installations: [
    { src: `${BASE}/BRAID_app_56.png`, caption: 'Commercial Space — Mixed Heights' },
    { src: `${BASE}/BRAID_app_57.png`, caption: 'Restaurant Feature Lighting' },
    { src: `${BASE}/BRAID_app_58.png`, caption: 'Bar Counter — Ambient Pendants' },
  ],
  details: [
    { src: `${BASE}/BRAID_app_52.png`, caption: 'BRAID System Overview' },
    { src: `${BASE}/BRAID_app_59.png`, caption: 'Braided Cable Detail' },
    { src: `${BASE}/BRAID_app_60.png`, caption: 'Modular Components Array' },
  ],
};

export const BRAID_CATEGORY_BANNERS = {
  'Modular Pendant Light': { src: `${BASE}/BRAID_app_54.png`, caption: 'Decorative braided cable pendants for atmospheric spaces' },
};

const allImages = [...BRAID_IMAGES.pendants, ...BRAID_IMAGES.installations, ...BRAID_IMAGES.details];

export default function BraidGallery() {
  const [lightbox, setLightbox] = useState(null);
  const closeLightbox = () => setLightbox(null);
  const prevImage = () => setLightbox((lightbox - 1 + allImages.length) % allImages.length);
  const nextImage = () => setLightbox((lightbox + 1) % allImages.length);

  return (
    <section className="max-w-[1400px] mx-auto px-6 lg:px-12 py-24" data-testid="braid-gallery">
      <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Application Gallery</p>
      <h2 className="text-4xl md:text-5xl tracking-tight uppercase mb-4" style={{ fontFamily: 'var(--font-display)' }}>
        <span style={{ fontWeight: 300 }}>BRAID </span><span style={{ fontWeight: 700 }}>in Context</span>
      </h2>
      <p className="text-base text-[#777] max-w-xl mb-16">
        Braided cable pendants and modular components in hospitality, residential, and commercial interiors.
      </p>

      {Object.entries(BRAID_IMAGES).map(([category, images]) => (
        <div key={category} className="mb-16">
          <h3 className="text-sm font-bold uppercase tracking-[0.15em] text-[#999] mb-6">
            {category === 'pendants' ? 'Pendant Designs' : category === 'installations' ? 'Installations' : 'System Details'}
          </h3>
          <div className={`grid gap-3 ${category === 'details' ? 'grid-cols-1 md:grid-cols-3' : 'grid-cols-1 md:grid-cols-3'}`}>
            {images.map((img, i) => {
              const globalIdx = allImages.findIndex(a => a.src === img.src);
              return (
                <div key={i} className="group relative overflow-hidden rounded-lg cursor-pointer bg-[#F5F5F5]"
                  onClick={() => setLightbox(globalIdx)} data-testid={`braid-gallery-img-${i}`}>
                  <div className="aspect-[4/3]">
                    <img src={img.src} alt={img.caption} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" loading="lazy" />
                  </div>
                  <div className="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-all duration-300 flex items-end">
                    <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-300 p-3 w-full">
                      <p className="text-white text-xs font-medium">{img.caption}</p>
                    </div>
                    <Maximize2 className="absolute top-3 right-3 w-4 h-4 text-white opacity-0 group-hover:opacity-80 transition-opacity" />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}

      {lightbox !== null && (
        <div className="fixed inset-0 z-50 bg-black/95 flex items-center justify-center" onClick={closeLightbox} data-testid="braid-lightbox">
          <button onClick={(e) => { e.stopPropagation(); closeLightbox(); }} className="absolute top-6 right-6 text-white/70 hover:text-white z-50"><X className="w-6 h-6" /></button>
          <button onClick={(e) => { e.stopPropagation(); prevImage(); }} className="absolute left-6 text-white/50 hover:text-white z-50"><ChevronLeft className="w-8 h-8" /></button>
          <button onClick={(e) => { e.stopPropagation(); nextImage(); }} className="absolute right-6 text-white/50 hover:text-white z-50"><ChevronRight className="w-8 h-8" /></button>
          <div className="max-w-[90vw] max-h-[85vh]" onClick={(e) => e.stopPropagation()}>
            <img src={allImages[lightbox].src} alt={allImages[lightbox].caption} className="max-w-full max-h-[80vh] object-contain" />
            <p className="text-white/70 text-sm text-center mt-4">{allImages[lightbox].caption}</p>
          </div>
        </div>
      )}
    </section>
  );
}
