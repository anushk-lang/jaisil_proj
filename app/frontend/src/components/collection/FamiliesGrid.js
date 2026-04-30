import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../ui/card';
import { Columns3, ArrowRight } from 'lucide-react';
import { getFamilyUrl } from '../../utils/productUrl';

export function FamiliesGrid({ families, slug }) {
  return (
    <div>
      <div className="text-center mb-12">
        <h2 className="text-3xl md:text-4xl lg:text-5xl heading-mixed mb-4 leading-tight">
          <span className="thin">BROWSE BY</span><br />
          <span className="bold">PRODUCT FAMILY</span>
        </h2>
        <p className="caption-two-word text-base mt-4">SERIES & COLLECTIONS</p>
        {families.length > 0 && (
          <p className="text-sm text-muted-foreground mt-2">{families.length} product families available</p>
        )}
      </div>

      {families.length === 0 ? (
        <div className="text-center py-20">
          <Columns3 className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
          <p className="text-muted-foreground">Loading families...</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {families.map(family => {
            const rawImageUrl = family.image_url || '';
            let imageUrl;
            if (!rawImageUrl) {
              imageUrl = null;
            } else if (rawImageUrl.startsWith('/product-images/')) {
              imageUrl = `${rawImageUrl}?v2`;
            } else if (rawImageUrl.startsWith('http')) {
              const backendUrl = process.env.REACT_APP_BACKEND_URL;
              imageUrl = `${backendUrl}/api/proxy-image?url=${encodeURIComponent(rawImageUrl)}`;
            } else if (rawImageUrl.startsWith('/files/')) {
              const fullUrl = `https://erp.ihgind.com${rawImageUrl}`;
              const backendUrl = process.env.REACT_APP_BACKEND_URL;
              imageUrl = `${backendUrl}/api/proxy-image?url=${encodeURIComponent(fullUrl)}`;
            } else {
              imageUrl = null;
            }

            return (
              <Link
                key={family.slug || family.family_id}
                to={getFamilyUrl(family.collection_slug || slug, family.family || family.name)}
                className="group"
                data-testid={`family-card-${family.slug}`}
              >
                <Card className="overflow-hidden hover:shadow-2xl transition-all duration-500 border-2 hover:border-[hsl(var(--accent))] group-hover:-translate-y-1" style={{ padding: '0' }}>
                  <div className="relative overflow-hidden flex items-center justify-center p-4" style={{ height: '200px', background: 'linear-gradient(to bottom, hsl(var(--muted)/0.3), hsl(var(--muted)/0.5))' }}>
                    <img
                      src={imageUrl}
                      alt={`${family.family || family.name} product family`}
                      className="max-w-full max-h-full transition-all duration-700 object-contain"
                      style={{ filter: 'grayscale(100%) brightness(0.9) contrast(1.1)', maxHeight: '170px' }}
                      loading="lazy"
                      onError={(e) => { e.target.style.display = 'none'; e.target.nextElementSibling.style.display = 'flex'; }}
                    />
                    <div className="w-full h-full hidden items-center justify-center bg-gradient-to-b from-gray-50 to-gray-100">
                      <Columns3 className="w-16 h-16 text-muted-foreground" />
                    </div>
                    <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                      style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255,235,180,0.85) 0%, rgba(255,220,120,0.45) 25%, transparent 60%)', mixBlendMode: 'screen', filter: 'blur(35px)' }} />
                    <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                      style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255,255,255,0.6) 0%, transparent 35%)', mixBlendMode: 'overlay', filter: 'blur(18px)' }} />
                  </div>
                  <div className="p-6 space-y-3" style={{ background: 'white' }}>
                    <h4 className="text-lg heading-mixed group-hover:text-[hsl(var(--accent))] transition-colors leading-tight">
                      {(family.family || family.name || '').split(' ').map((word, i) => (
                        <React.Fragment key={i}>
                          {i > 0 && ' '}
                          <span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span>
                        </React.Fragment>
                      ))}
                    </h4>
                    <div className="flex items-baseline gap-2 text-sm">
                      <span className="text-2xl font-bold text-[hsl(var(--accent))]">{family.product_count}</span>
                      <span className="text-muted-foreground">Products</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-[hsl(var(--accent))] font-medium group-hover:gap-3 transition-all">
                      <span>BROWSE</span>
                      <ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </Card>
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
}
