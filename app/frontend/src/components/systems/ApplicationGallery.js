import React, { useState } from 'react';

/**
 * Generic Application Gallery for families with catalogue-extracted application images.
 * Displays images in a masonry-style grid with lightbox on click.
 */
export default function ApplicationGallery({ images, familyName }) {
  const [lightbox, setLightbox] = useState(null);

  if (!images || images.length === 0) return null;

  return (
    <section className="py-24 bg-[#F5F4F0]" data-testid="application-gallery">
      <div className="max-w-[1400px] mx-auto px-6 lg:px-12">
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#999] mb-3">Applications</p>
        <h2 className="text-4xl md:text-5xl tracking-tight uppercase mb-4" style={{ fontFamily: 'var(--font-display)' }}>
          <span style={{ fontWeight: 300 }}>Real </span>
          <span style={{ fontWeight: 700 }}>Installations</span>
        </h2>
        <p className="text-base text-[#777] max-w-xl mb-12">
          {familyName} in architectural applications — lighting spaces with precision and style.
        </p>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
          {images.map((img, i) => (
            <div
              key={i}
              className={`relative overflow-hidden cursor-pointer group ${
                i === 0 ? 'col-span-2 row-span-2' : ''
              }`}
              style={{ aspectRatio: i === 0 ? '1' : '4/3' }}
              onClick={() => setLightbox(i)}
            >
              <img
                src={img}
                alt={`${familyName} application ${i + 1}`}
                className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
                loading="lazy"
              />
              <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-colors duration-300" />
            </div>
          ))}
        </div>
      </div>

      {/* Lightbox */}
      {lightbox !== null && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/90 backdrop-blur-sm"
          onClick={() => setLightbox(null)}
        >
          <button
            onClick={(e) => { e.stopPropagation(); setLightbox(Math.max(0, lightbox - 1)); }}
            className="absolute left-4 top-1/2 -translate-y-1/2 w-10 h-10 flex items-center justify-center rounded-full bg-white/10 hover:bg-white/20 text-white text-xl transition-colors"
          >
            ‹
          </button>
          <img
            src={images[lightbox]}
            alt={`${familyName} application`}
            className="max-w-[90vw] max-h-[85vh] object-contain"
            onClick={(e) => e.stopPropagation()}
          />
          <button
            onClick={(e) => { e.stopPropagation(); setLightbox(Math.min(images.length - 1, lightbox + 1)); }}
            className="absolute right-4 top-1/2 -translate-y-1/2 w-10 h-10 flex items-center justify-center rounded-full bg-white/10 hover:bg-white/20 text-white text-xl transition-colors"
          >
            ›
          </button>
          <button
            onClick={() => setLightbox(null)}
            className="absolute top-4 right-4 w-10 h-10 flex items-center justify-center rounded-full bg-white/10 hover:bg-white/20 text-white text-lg transition-colors"
          >
            ✕
          </button>
          <p className="absolute bottom-6 left-1/2 -translate-x-1/2 text-white/60 text-xs tracking-[0.2em] uppercase">
            {lightbox + 1} / {images.length}
          </p>
        </div>
      )}
    </section>
  );
}
