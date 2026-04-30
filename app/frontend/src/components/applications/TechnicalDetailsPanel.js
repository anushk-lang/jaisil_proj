import React from 'react';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '../ui/accordion';

/**
 * Expandable technical specifications panel for B2B professionals
 * Per design guidelines: Provides detailed specs without breaking visual flow
 */
export const TechnicalDetailsPanel = ({ specs }) => {
  if (!specs || specs.length === 0) return null;

  return (
    <div 
      className="mt-8 max-w-2xl"
      data-testid="technical-details-panel"
    >
      <Accordion type="single" collapsible className="bg-white/60 backdrop-blur-sm rounded-lg border border-gray-200/60">
        <AccordionItem value="specs" className="border-none">
          <AccordionTrigger 
            className="px-6 py-4 hover:no-underline hover:bg-gray-50/50"
            data-testid="technical-details-trigger"
          >
            <span className="flex items-center gap-2 text-sm font-medium" style={{fontFamily: 'Inter, system-ui'}}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
                <line x1="9" y1="9" x2="15" y2="9"/>
                <line x1="9" y1="15" x2="15" y2="15"/>
              </svg>
              Technical Specifications
            </span>
          </AccordionTrigger>
          <AccordionContent className="px-6 pb-6 pt-2">
            <dl className="space-y-4">
              {specs.map((spec, idx) => (
                <div key={idx} className="flex flex-col sm:flex-row sm:gap-8">
                  <dt 
                    className="text-xs uppercase tracking-wider text-gray-600 font-medium sm:w-48 mb-1 sm:mb-0"
                    style={{fontFamily: 'Inter, system-ui'}}
                  >
                    {spec.label}
                  </dt>
                  <dd 
                    className="font-mono text-sm text-gray-900"
                    data-testid={`spec-value-${spec.label.toLowerCase().replace(/\s/g, '-')}`}
                  >
                    {spec.value}
                  </dd>
                </div>
              ))}
            </dl>
          </AccordionContent>
        </AccordionItem>
      </Accordion>
    </div>
  );
};
