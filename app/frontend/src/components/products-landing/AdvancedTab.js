import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Card } from '../ui/card';
import { Button } from '../ui/button';
import { ArrowRight, Lightbulb, MapPin, Grid3x3 } from 'lucide-react';

export function AdvancedTab() {
  const navigate = useNavigate();
  return (
    <>
      <div className="text-center mb-16">
        <h2 className="text-4xl md:text-5xl heading-mixed mb-4 leading-tight">
          <span className="thin">ADVANCED</span> <span className="bold">FILTERS</span>
        </h2>
        <p className="caption-two-word text-lg mt-4">ALL OPTIONS</p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
        <Card className="p-6 border-[hsl(var(--accent))]">
          <div className="flex items-center gap-3 mb-4">
            <Lightbulb className="w-5 h-5 text-[hsl(var(--accent))]" />
            <h3 className="heading-mixed text-sm"><span className="thin">DOWN</span><span className="bold">LIGHTS</span></h3>
          </div>
          <ul className="space-y-2">
            <li><Link to="/products/catalog?category=down-light&mounting_type=ceiling-recessed" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Ceiling Recessed Downlights</span></Link></li>
            <li><Link to="/products/catalog?category=down-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>All Downlights</span></Link></li>
          </ul>
        </Card>

        <Card className="p-6 border-[hsl(var(--accent))]">
          <div className="flex items-center gap-3 mb-4">
            <Lightbulb className="w-5 h-5 text-[hsl(var(--accent))]" />
            <h3 className="heading-mixed text-sm"><span className="thin">SPOT</span><span className="bold">LIGHTS</span></h3>
          </div>
          <ul className="space-y-2">
            <li><Link to="/products/catalog?category=spot-light&mounting_type=ceiling-recessed" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Ceiling Spotlights</span></Link></li>
            <li><Link to="/products/catalog?category=spot-light&mounting_type=recessed" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Adjustable Spotlights</span></Link></li>
            <li><Link to="/products/catalog?category=spot-light&mounting_type=surface-mounted" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Surface Spotlights</span></Link></li>
            <li><Link to="/products/catalog?category=spot-light&mounting_type=track-mounted" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Track Spotlights</span></Link></li>
            <li><Link to="/products/catalog?category=spot-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>All Spotlights</span></Link></li>
          </ul>
        </Card>

        <Card className="p-6 border-[hsl(var(--accent))]">
          <div className="flex items-center gap-3 mb-4">
            <Grid3x3 className="w-5 h-5 text-[hsl(var(--accent))]" />
            <h3 className="heading-mixed text-sm"><span className="thin">LINEAR</span> <span className="bold">SYSTEMS</span></h3>
          </div>
          <ul className="space-y-2">
            <li><Link to="/products/catalog?category=linear-system&mounting_type=track-mounted" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Track Linear Systems</span></Link></li>
            <li><Link to="/products/catalog?category=linear-system" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>All Linear Systems</span></Link></li>
          </ul>
        </Card>

        <Card className="p-6 border-[hsl(var(--accent))]">
          <div className="flex items-center gap-3 mb-4">
            <Grid3x3 className="w-5 h-5 text-[hsl(var(--accent))]" />
            <h3 className="heading-mixed text-sm"><span className="thin">PANEL</span> <span className="bold">LIGHTS</span></h3>
          </div>
          <ul className="space-y-2">
            <li><Link to="/products/catalog?category=panel-light&mounting_type=ceiling-recessed" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Ceiling Recessed Panels</span></Link></li>
            <li><Link to="/products/catalog?category=panel-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>All Panel Lights</span></Link></li>
          </ul>
        </Card>

        <Card className="p-6 border-[hsl(var(--accent))]">
          <div className="flex items-center gap-3 mb-4">
            <MapPin className="w-5 h-5 text-[hsl(var(--accent))]" />
            <h3 className="heading-mixed text-sm"><span className="thin">OUTDOOR</span> <span className="bold">LIGHTING</span></h3>
          </div>
          <ul className="space-y-2">
            <li><Link to="/products/catalog?application=facade" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Facade Lighting</span></Link></li>
            <li><Link to="/products/catalog?application=landscape" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Landscape Lighting</span></Link></li>
            <li><Link to="/products/catalog?category=garden-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Pathway Lighting</span></Link></li>
            <li><Link to="/products/catalog?category=flood-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Flood Lighting</span></Link></li>
            <li><Link to="/products/catalog?category=bollard-light" className="text-sm text-muted-foreground hover:text-[hsl(var(--accent))] transition-colors flex items-center gap-2"><ArrowRight className="w-3 h-3" /><span>Bollard Lighting</span></Link></li>
          </ul>
        </Card>

        <Card className="p-6 border-2 border-[hsl(var(--accent))] bg-[hsl(var(--accent))]/5">
          <div className="text-center">
            <Grid3x3 className="w-12 h-12 mx-auto mb-4 text-[hsl(var(--accent))]" />
            <h3 className="text-lg heading-mixed mb-3"><span className="thin">FULL</span> <span className="bold">CATALOG</span></h3>
            <p className="text-xs text-muted-foreground mb-4">Browse all products with advanced search</p>
            <Button className="bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90 text-foreground font-medium w-full" onClick={() => navigate('/products/catalog')}>
              OPEN CATALOG<ArrowRight className="w-4 h-4 ml-2" />
            </Button>
          </div>
        </Card>
      </div>
    </>
  );
}
