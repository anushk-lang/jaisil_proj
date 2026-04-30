import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FileText, ArrowRight, Eye } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

const CataloguesWidget = () => {
  const navigate = useNavigate();

  const featuredCatalogues = [
    {
      id: 1,
      title: "Indoor Catalogue 2025",
      subtitle: "4,000+ Smart LED Solutions",
      thumbnail: "/catalogues/thumbnails/lbp.jpg",
      type: "catalogues",
      featured: true
    },
    {
      id: 2,
      title: "Acoustic Lighting",
      subtitle: "Sound & Light Integration",
      thumbnail: "/catalogues/thumbnails/acoustic-p.jpg",
      type: "catalogues"
    },
    {
      id: 3,
      title: "Modular Systems",
      subtitle: "Flexible Design Solutions",
      thumbnail: "/catalogues/thumbnails/modular-web.jpg",
      type: "catalogues"
    },
    {
      id: 4,
      title: "LumiArc Concept",
      subtitle: "Lighting Design Trends",
      thumbnail: "/catalogues/thumbnails/lumiarc-catelog.jpg",
      type: "catalogues"
    }
  ];

  const handleView = (catalogue) => {
    window.open(`/catalogues/${catalogue.type}/${catalogue.id}`, '_blank');
  };

  return (
    <section className="py-16 sm:py-20 bg-background">
      <div className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-[hsl(var(--accent)/0.1)] mb-4">
            <FileText className="w-6 h-6 text-[hsl(var(--accent))]" />
          </div>
          
          <h2 
            className="heading-mixed text-3xl sm:text-4xl lg:text-5xl mb-3"
            style={{ letterSpacing: '0.02em' }}
          >
            <span className="thin">PRODUCT</span>{' '}
            <span className="bold">BROCHURES</span>
          </h2>
          
          <p className="text-muted-foreground text-sm sm:text-base max-w-2xl mx-auto mb-6">
            Browse our comprehensive lighting brochures and quickbooks
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {featuredCatalogues.map((catalogue) => (
            <Card 
              key={catalogue.id}
              className="group overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer"
              data-testid={`homepage-catalogue-card-${catalogue.id}`}
              onClick={() => handleView(catalogue)}
            >
              <div className="relative aspect-[3/4] overflow-hidden bg-slate-50">
                <img
                  src={catalogue.thumbnail}
                  alt={catalogue.title}
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                  data-testid={`homepage-catalogue-thumbnail-${catalogue.id}`}
                  onError={(e) => {
                    e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="300" height="400"%3E%3Crect fill="%23f1f5f9" width="300" height="400"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" dy=".3em" fill="%2394a3b8" font-size="14"%3ECatalogue%3C/text%3E%3C/svg%3E';
                  }}
                />
                
                <div className="absolute inset-0 bg-black/60 opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex items-center justify-center">
                  <div className="text-center text-white">
                    <Eye className="w-8 h-8 mx-auto mb-2" />
                    <p className="text-sm font-medium">View Catalogue</p>
                  </div>
                </div>
              </div>

              <div className="p-4">
                <h3 className="font-semibold mb-1 group-hover:text-[hsl(var(--accent))] transition-colors">
                  {catalogue.title}
                </h3>
                <p className="text-xs text-muted-foreground">
                  {catalogue.subtitle}
                </p>
              </div>
            </Card>
          ))}
        </div>

        <div className="text-center">
          <Button
            size="lg"
            className="gap-2"
            onClick={() => window.open('/catalogues', '_blank')}
          >
            View All Brochures
            <ArrowRight className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </section>
  );
};

export default CataloguesWidget;
