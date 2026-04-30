import React from 'react';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { ChevronDown, ArrowRight } from 'lucide-react';

export const ApplicationHero = ({ config, onExploreCTA, onCatalogCTA }) => {
  const { kicker, hero, quickSpecChips } = config;

  return (
    <section 
      className="relative min-h-[70vh] flex items-center bg-gradient-to-br from-[hsl(40,33%,98%)] via-white to-[hsl(34,100%,97%)] overflow-hidden"
      data-testid="application-hero-section"
    >
      <div className="max-w-7xl mx-auto px-6 py-16 w-full">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Left: Editorial Copy */}
          <div className="space-y-8">
            <div className="space-y-4">
              <p 
                className="text-xs uppercase tracking-[0.25em] text-gray-500 font-medium"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                {kicker}
              </p>
              <h1 
                className="text-5xl sm:text-6xl lg:text-7xl font-bold uppercase leading-tight"
                style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em' }}
              >
                {hero.title}
              </h1>
              <p 
                className="text-xl sm:text-2xl text-gray-700 leading-relaxed italic"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                {hero.tagline}
              </p>
            </div>

            {/* Quick Spec Chips */}
            <div className="flex flex-wrap gap-2" data-testid="application-quick-specs">
              {quickSpecChips.map((chip, idx) => (
                <Badge 
                  key={idx}
                  variant="secondary"
                  className="px-3 py-1.5 text-xs font-medium bg-black text-white border-0"
                  data-testid={`quick-spec-chip-${idx}`}
                >
                  {chip}
                </Badge>
              ))}
            </div>

            {/* CTAs */}
            <div className="flex flex-col sm:flex-row gap-4">
              <Button
                size="lg"
                onClick={onExploreCTA}
                className="uppercase tracking-wider font-semibold group"
                data-testid="application-hero-primary-cta"
              >
                Explore Solutions by Zone
                <ChevronDown className="w-4 h-4 ml-2 group-hover:translate-y-0.5 transition-transform" />
              </Button>
              <Button
                size="lg"
                variant="outline"
                onClick={onCatalogCTA}
                className="uppercase tracking-wider font-semibold"
                data-testid="application-hero-secondary-cta"
              >
                View Full Catalog
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </div>
          </div>

          {/* Right: Mood Image */}
          <div className="relative" data-testid="application-hero-image">
            <div className="aspect-[4/3] rounded-lg overflow-hidden border border-gray-200 shadow-lg">
              <img
                src={hero.imageUrl}
                alt={hero.imageAlt}
                className="w-full h-full object-cover"
                loading="eager"
              />
              {/* Subtle noise overlay */}
              <div 
                className="absolute inset-0 bg-black/5 mix-blend-overlay pointer-events-none"
                style={{
                  backgroundImage: 'url("data:image/svg+xml,%3Csvg viewBox=\'0 0 256 256\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cfilter id=\'noiseFilter\'%3E%3CfeTurbulence type=\'fractalNoise\' baseFrequency=\'3.5\' numOctaves=\'3\' stitchTiles=\'stitch\'/%3E%3C/filter%3E%3Crect width=\'100%25\' height=\'100%25\' filter=\'url(%23noiseFilter)\'/%3E%3C/svg%3E")'
                }}
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
