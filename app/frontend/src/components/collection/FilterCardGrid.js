import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { Button } from '../ui/button';

/**
 * Reusable card grid for all filter tabs (Mounting, Category, Application, Tronix, Flex).
 * All share the same card pattern: image + glow + fallback icon + text.
 *
 * Props:
 *  - items: array of { slug, name, product_count }
 *  - title: e.g. "MOUNTING TYPE"
 *  - subtitle: e.g. "HOW TO INSTALL"
 *  - emptyIcon: Lucide icon component for empty state
 *  - emptyText: empty state message
 *  - getLink: (item) => URL string
 *  - getImage: (item) => image src string
 *  - getIcon: (item) => Lucide icon component (fallback)
 *  - testIdPrefix: e.g. "collection-mounting"
 *  - gridCols: tailwind grid classes (default 5-col)
 *  - cardHeight: image area height (default 280px)
 *  - cardMinHeight: min card height (default 360px)
 *  - slug: collection slug (for View All button)
 *  - totalProducts: total for View All button
 */
export function FilterCardGrid({
  items,
  title,
  subtitle,
  emptyIcon: EmptyIcon,
  emptyText,
  getLink,
  getImage,
  getIcon,
  testIdPrefix,
  gridCols = 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-4 xl:grid-cols-5',
  cardHeight = '280px',
  cardMinHeight = '360px',
  slug,
  totalProducts,
}) {
  const navigate = useNavigate();

  return (
    <div>
      <div className="text-center mb-12">
        <h2 className="text-3xl md:text-4xl heading-mixed mb-4 leading-tight">
          <span className="thin">FILTER BY</span><br />
          <span className="bold">{title}</span>
        </h2>
        <p className="caption-two-word text-base mt-4">{subtitle}</p>
      </div>

      {items.length === 0 ? (
        <div className="text-center py-20">
          <EmptyIcon className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
          <p className="text-muted-foreground">{emptyText}</p>
        </div>
      ) : (
        <div className={`grid ${gridCols} gap-6`}>
          {items.map(item => {
            const FallbackIcon = getIcon(item);
            return (
              <Link
                key={item.slug}
                to={getLink(item)}
                className="group icon-card relative overflow-hidden"
                data-testid={`${testIdPrefix}-${item.slug}`}
                style={{ minHeight: cardMinHeight, padding: '0' }}
              >
                <div
                  className="relative overflow-hidden flex items-center justify-center p-8"
                  style={{ height: cardHeight, background: 'linear-gradient(to bottom, hsl(var(--muted)/0.3), hsl(var(--muted)/0.5))' }}
                >
                  <img
                    src={getImage(item)}
                    alt={`${item.name}`}
                    className="max-w-full max-h-full transition-all duration-700"
                    style={{ filter: 'grayscale(100%) brightness(0.85) contrast(1.15)', objectFit: 'contain' }}
                    loading="lazy"
                    onError={(e) => { e.target.style.display = 'none'; e.target.nextElementSibling.style.display = 'flex'; }}
                  />
                  <div className="w-full h-full hidden items-center justify-center bg-gradient-to-b from-gray-50 to-gray-100">
                    <FallbackIcon className="w-16 h-16 text-muted-foreground" />
                  </div>
                  {/* Hover glow */}
                  <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                    style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255,235,180,0.9) 0%, rgba(255,220,120,0.5) 25%, transparent 60%)', mixBlendMode: 'screen', filter: 'blur(35px)' }} />
                  <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"
                    style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255,255,255,0.7) 0%, transparent 35%)', mixBlendMode: 'overlay', filter: 'blur(18px)' }} />
                </div>
                <div className="icon-card-content" style={{ padding: '16px 20px', background: 'white' }}>
                  <h4 className="heading-mixed text-sm mb-2">
                    <span className="thin">{(item.name || '').split(' ')[0]}</span>{' '}
                    <span className="bold">{(item.name || '').split(' ').slice(1).join(' ')}</span>
                  </h4>
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-[hsl(var(--accent))]">{item.product_count} products</span>
                    <ArrowRight className="w-3.5 h-3.5 text-[hsl(var(--accent))] transition-transform group-hover:translate-x-1" />
                  </div>
                </div>
              </Link>
            );
          })}
        </div>
      )}

      <div className="mt-12 text-center">
        <Button
          size="lg"
          variant="outline"
          onClick={() => navigate(`/products/catalog?collection=${slug}`)}
          className="border-[hsl(var(--accent))] text-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/10"
          data-testid="view-all-collection-btn"
        >
          VIEW ALL {totalProducts} PRODUCTS
          <ArrowRight className="w-4 h-4 ml-2" />
        </Button>
      </div>
    </div>
  );
}
