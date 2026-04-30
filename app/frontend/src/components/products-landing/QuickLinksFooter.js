import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';

export function QuickLinksFooter({ applications, collections }) {
  return (
    <div className="bg-gradient-to-b from-muted/30 to-muted/50 py-16 border-t border-border">
      <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12">
        <div className="grid md:grid-cols-3 gap-12">
          <div>
            <div className="flex items-center gap-3 mb-6">
              <div className="h-[2px] w-8 bg-[hsl(var(--accent))]"></div>
              <h3 className="heading-mixed text-sm"><span className="thin">BY</span> <span className="bold">APPLICATION</span></h3>
            </div>
            <ul className="space-y-3">
              {applications.slice(0, 6).map(app => (
                <li key={app.slug}>
                  <Link to={`/products/catalog?application=${app.slug}`} className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2 group">
                    <ArrowRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    <span>{app.name}</span>
                    <span className="text-xs">({app.product_count})</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <div className="flex items-center gap-3 mb-6">
              <div className="h-[2px] w-8 bg-[hsl(var(--accent))]"></div>
              <h3 className="heading-mixed text-sm"><span className="thin">POPULAR</span> <span className="bold">COLLECTIONS</span></h3>
            </div>
            <ul className="space-y-3">
              {collections.slice(0, 6).map(col => (
                <li key={col.slug}>
                  <Link to={`/collections/${col.slug}`} className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2 group">
                    <ArrowRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    <span>{col.name}</span>
                    <span className="text-xs">({col.product_count})</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <div className="flex items-center gap-3 mb-6">
              <div className="h-[2px] w-8 bg-[hsl(var(--accent))]"></div>
              <h3 className="heading-mixed text-sm"><span className="thin">TECHNICAL</span> <span className="bold">RESOURCES</span></h3>
            </div>
            <ul className="space-y-3">
              <li>
                <Link to="/downloads" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2 group">
                  <ArrowRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                  <span>Download Catalogue</span>
                </Link>
              </li>
              <li>
                <Link to="/configurator" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2 group">
                  <ArrowRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                  <span>Product Configurator</span>
                </Link>
              </li>
              <li>
                <Link to="/projects" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2 group">
                  <ArrowRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                  <span>Inspiration Gallery</span>
                </Link>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
