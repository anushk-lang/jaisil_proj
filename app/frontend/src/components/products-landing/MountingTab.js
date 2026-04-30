import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../ui/card';
import { ArrowRight, MapPin } from 'lucide-react';

export function MountingTab({ mountingTypes }) {
  return (
    <div>
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-4 leading-tight">
          <span className="thin">BROWSE BY</span><br/>
          <span className="bold">MOUNTING TYPE</span>
        </h2>
        <p className="caption-two-word text-lg mt-4">INSTALLATION METHOD</p>
      </div>

      <div className="mb-20">
        <div className="grid grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {[...mountingTypes]
            .sort((a, b) => {
              if (a.slug === 'accessory') return 1;
              if (b.slug === 'accessory') return -1;
              const orderA = a.display_order || 999;
              const orderB = b.display_order || 999;
              if (orderA !== orderB) return orderA - orderB;
              return a.name.localeCompare(b.name);
            })
            .map(mounting => {
              const mountingImage = `/images/mounting-types/mounting-${mounting.slug}.png`;
              return (
                <Link key={mounting.slug} to={`/products/catalog?mounting_type=${mounting.slug}`} className="group" data-testid={`mounting-card-${mounting.slug}`}>
                  <Card className="overflow-hidden hover:shadow-2xl transition-all duration-500 border-2 hover:border-[hsl(var(--accent))] group-hover:-translate-y-1" style={{ minHeight: '360px', padding: '0' }}>
                    <div className="relative overflow-hidden flex items-center justify-center p-8" style={{ height: '280px', background: 'linear-gradient(to bottom, hsl(var(--muted)/0.3), hsl(var(--muted)/0.5))' }}>
                      <img src={mountingImage} alt={`${mounting.name} mounting installation`} className="max-w-full max-h-full transition-all duration-700" style={{ filter: 'grayscale(100%) brightness(0.85) contrast(1.15)', objectFit: 'contain' }} loading="lazy" onError={(e) => { e.target.style.display = 'none'; e.target.nextElementSibling.style.display = 'flex'; }} />
                      <div className="w-full h-full hidden items-center justify-center bg-gradient-to-b from-gray-50 to-gray-100">
                        <MapPin className="w-16 h-16 text-muted-foreground" />
                      </div>
                      <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none" style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255, 235, 180, 0.9) 0%, rgba(255, 220, 120, 0.5) 25%, transparent 60%)', mixBlendMode: 'screen', filter: 'blur(35px)' }} />
                      <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none" style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255, 255, 255, 0.7) 0%, transparent 35%)', mixBlendMode: 'overlay', filter: 'blur(18px)' }} />
                    </div>
                    <div className="p-6 space-y-3" style={{ background: 'white' }}>
                      <h4 className="text-lg heading-mixed group-hover:text-[hsl(var(--accent))] transition-colors leading-tight">
                        {mounting.name.split(' ').map((word, i) => (
                          <React.Fragment key={i}>{i > 0 && ' '}<span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span></React.Fragment>
                        ))}
                      </h4>
                      <div className="flex items-baseline gap-2 text-sm">
                        <span className="text-2xl font-bold text-[hsl(var(--accent))]">{mounting.product_count}</span>
                        <span className="text-muted-foreground">Products</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-[hsl(var(--accent))] font-medium group-hover:gap-3 transition-all">
                        <span>BROWSE</span><ArrowRight className="w-4 h-4" />
                      </div>
                    </div>
                  </Card>
                </Link>
              );
            })}
        </div>
      </div>
    </div>
  );
}
