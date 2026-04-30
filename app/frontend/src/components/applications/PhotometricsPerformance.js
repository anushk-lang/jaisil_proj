import React from 'react';
import { Card } from '../ui/card';
import { Separator } from '../ui/separator';

export const PhotometricsPerformance = ({ specs }) => {
  const defaultSpecs = [
    { label: 'CCT Range', value: '2700K - 5000K Tunable', unit: 'Kelvin' },
    { label: 'Color Rendering', value: 'CRI 90+, TM-30 Rf ≥85', unit: 'Index' },
    { label: 'Glare Control', value: 'UGR <19', unit: 'Unified Glare Rating' },
    { label: 'Flicker Performance', value: 'PstLM <1%, SVM <0.4', unit: 'IEEE 1789' },
    { label: 'Lifetime Rating', value: 'L90 > 50,000 hrs', unit: 'Hours' }
  ];

  const displaySpecs = specs || defaultSpecs;

  return (
    <Card className="p-6" data-testid="photometrics-performance">
      <div className="mb-6">
        <h3 
          className="text-lg font-semibold mb-2"
          style={{ fontFamily: 'Satoshi, system-ui' }}
        >
          Photometrics & Performance
        </h3>
        <p 
          className="text-sm text-[hsl(var(--muted-foreground))]"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Technical lighting performance specifications for specification professionals
        </p>
      </div>
      
      <div className="space-y-4">
        {displaySpecs.map((spec, idx) => (
          <div key={idx}>
            <div className="flex justify-between items-baseline mb-1">
              <span 
                className="text-sm font-medium text-[hsl(var(--foreground))]"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                {spec.label}
              </span>
              <span 
                className="text-sm font-semibold text-[hsl(var(--foreground))]"
                style={{ fontFamily: 'IBM Plex Mono, monospace' }}
              >
                {spec.value}
              </span>
            </div>
            {spec.unit && (
              <p className="text-xs text-[hsl(var(--muted-foreground))]">
                {spec.unit}
              </p>
            )}
            {idx < displaySpecs.length - 1 && <Separator className="mt-4" />}
          </div>
        ))}
      </div>
    </Card>
  );
};