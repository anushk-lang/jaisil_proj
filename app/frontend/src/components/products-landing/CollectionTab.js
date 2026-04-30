import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Layers } from 'lucide-react';
import BrandName from '../BrandName';
import { collectionImages } from '../../data/productsLandingData';

export function CollectionTab({ collections }) {
  return (
    <>
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl heading-mixed mb-4 leading-tight">
          <span className="thin">BROWSE</span> <span className="bold">BY</span>
          <br/>
          <span className="thin">COLLEC</span><span className="bold">TION</span>
        </h2>
        <p className="caption-two-word text-lg mt-4">PRODUCT LINE</p>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
        {collections.map(col => {
          const imagePath = collectionImages[col.slug];
          return (
            <Link key={col.slug} to={`/collections/${col.slug}`} className="icon-card" data-testid={`collection-card-${col.slug}`} style={{ height: '220px' }}>
              <div className="icon-container" style={{ height: '150px', position: 'relative', overflow: 'hidden' }}>
                {imagePath ? (
                  <>
                    <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(135deg, rgba(0,0,0,0.05) 0%, rgba(0,0,0,0.02) 100%)', zIndex: 1, pointerEvents: 'none' }} />
                    <img src={imagePath} alt={col.name} className="w-full h-full object-cover" style={{ filter: 'brightness(1.05) contrast(0.95) saturate(0.9)', transform: 'scale(1.05)' }} />
                  </>
                ) : (
                  <Layers className="w-16 h-16 text-muted-foreground" />
                )}
              </div>
              <div className="icon-card-content">
                <h4 className="icon-card-title"><BrandName name={col.name} /></h4>
                <div className="icon-card-count">
                  <span>{col.product_count} products</span>
                  <ArrowRight className="w-3.5 h-3.5 icon-card-arrow" />
                </div>
              </div>
            </Link>
          );
        })}
      </div>
    </>
  );
}
