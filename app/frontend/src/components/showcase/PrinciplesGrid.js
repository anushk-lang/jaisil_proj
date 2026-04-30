import React from 'react';
import { Card, CardContent } from '../ui/card';
import { Separator } from '../ui/separator';
import { Sun, Layers, Eye, Target, Monitor, Grid } from 'lucide-react';

const iconMap = {
  Sun,
  Layers,
  Eye,
  Target,
  Monitor,
  Grid
};

export const PrinciplesGrid = ({ principles }) => {
  return (
    <section 
      className="py-16 md:py-24 bg-gray-50 border-y border-gray-200"
      data-testid="application-principles-section"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Section Header */}
        <div className="mb-12 text-center">
          <h2 
            className="text-3xl sm:text-4xl font-semibold uppercase mb-3"
            style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
          >
            <span className="font-light">Our Lighting </span>
            <span className="font-bold">Approach</span>
          </h2>
          <p 
            className="text-sm text-gray-600 uppercase tracking-wider"
            style={{ fontFamily: 'Inter, system-ui', letterSpacing: '0.15em' }}
          >
            Three Core Principles
          </p>
        </div>

        {/* Principles Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {principles.map((principle, idx) => {
            const IconComponent = iconMap[principle.icon] || Sun;
            return (
              <Card 
                key={principle.id}
                className="border-0 shadow-sm hover:shadow-md transition-shadow duration-300 bg-white"
                data-testid={`principle-card-${principle.id}`}
              >
                <CardContent className="p-8">
                  <div className="flex items-start gap-4 mb-4">
                    <div className="flex-shrink-0 w-12 h-12 bg-black rounded-lg flex items-center justify-center">
                      <IconComponent className="w-6 h-6 text-white" />
                    </div>
                    <div className="flex-1">
                      <h3 
                        className="text-lg font-semibold uppercase mb-2"
                        style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                      >
                        {principle.title}
                      </h3>
                    </div>
                  </div>
                  
                  <p 
                    className="text-sm text-gray-700 leading-relaxed mb-4"
                    style={{ fontFamily: 'Inter, system-ui', lineHeight: '1.7' }}
                  >
                    {principle.description}
                  </p>

                  <Separator className="my-4" />

                  {/* Standards */}
                  <div className="flex flex-wrap gap-2">
                    {principle.standards.map((standard, sIdx) => (
                      <span 
                        key={sIdx}
                        className="text-xs font-mono text-gray-600 bg-gray-100 px-2 py-1 rounded"
                        style={{ fontFamily: 'IBM Plex Mono, monospace' }}
                      >
                        {standard}
                      </span>
                    ))}
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>
    </section>
  );
};
