import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, MapPin } from 'lucide-react';
import { applicationImages } from '../../data/productsLandingData';

export function ApplicationTab({ applications }) {
  return (
    <>
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl heading-mixed mb-4 leading-tight">
          <span className="thin">BROWSE</span> <span className="bold">BY</span>
          <br/>
          <span className="thin">APPLI</span><span className="bold">CATION</span>
        </h2>
        <p className="caption-two-word text-lg mt-4">SPACE TYPE</p>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
        {applications.map(app => {
          const imagePath = applicationImages[app.slug];
          return (
            <Link key={app.slug} to={`/products/catalog?application=${app.slug}`} className="icon-card" data-testid={`application-card-${app.slug}`}>
              <div className="icon-container" style={{ height: '140px' }}>
                {imagePath ? (
                  <img src={imagePath} alt={app.name} className="w-full h-full object-cover" style={{ filter: 'none' }} />
                ) : (
                  <MapPin className="w-12 h-12 text-muted-foreground" />
                )}
              </div>
              <div className="icon-card-content">
                <h4 className="icon-card-title">{app.name}</h4>
                <div className="icon-card-count">
                  <span>{app.product_count} products</span>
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
