import React from 'react';
import { Layers } from 'lucide-react';

export function CollectionHero({ collection, totalProducts }) {
  return (
    <div className="relative mt-[72px]">
      <div className="relative h-[50vh] overflow-hidden">
        {collection.hero_image && (
          <img
            src={collection.hero_image}
            alt={collection.name}
            className="absolute inset-0 w-full h-full object-cover"
            fetchPriority="high"
            decoding="async"
          />
        )}
        <div className="absolute inset-0 bg-gradient-to-r from-black/90 via-black/60 to-black/30" />
        <div className="relative h-full max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 flex flex-col justify-center">
          <p className="text-xs uppercase tracking-[0.2em] text-[hsl(var(--accent))] mb-4 font-medium">COLLECTION</p>
          <h1 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-4 max-w-3xl leading-tight text-white">
            {collection.name.split(' ').map((word, i) => (
              <React.Fragment key={i}>
                {i > 0 && ' '}
                <span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span>
              </React.Fragment>
            ))}
          </h1>
          {collection.tagline && (
            <p className="text-sm tracking-wide text-white/80 mb-8 uppercase">{collection.tagline}</p>
          )}
          <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur-sm border border-white/20 rounded-md px-4 py-2 text-white w-fit">
            <Layers className="w-4 h-4" />
            <span className="text-sm font-medium">{totalProducts} Products</span>
          </div>
        </div>
      </div>
    </div>
  );
}
