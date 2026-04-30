import React from 'react';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../ui/tooltip';

/**
 * Industry certification and credibility badges for B2B trust
 * Per design guidelines: Text-only badges with tooltips
 */
export const CredibilityBadges = ({ badges = [] }) => {
  const defaultBadges = [
    {
      label: 'WELL-aligned',
      tooltip: 'Supports circadian lighting strategies and visual comfort targets per WELL Building Standard'
    },
    {
      label: 'LEED-friendly',
      tooltip: 'Energy-conscious controls, daylight harvesting strategies for LEED certification'
    },
    {
      label: 'IES RP-1-21',
      tooltip: 'Design references based on IES Recommended Practice for Office Lighting'
    },
    {
      label: 'LM-79 tested',
      tooltip: 'Photometric and electrical data per IES LM-79 testing standards'
    }
  ];

  const displayBadges = badges.length > 0 ? badges : defaultBadges;

  return (
    <div 
      className="flex flex-wrap gap-3 items-center"
      data-testid="credibility-badges"
    >
      <span 
        className="text-[10px] uppercase tracking-widest text-gray-500 font-medium"
        style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}
      >
        Industry Standards
      </span>
      <TooltipProvider>
        {displayBadges.map((badge, idx) => (
          <Tooltip key={idx}>
            <TooltipTrigger asChild>
              <span
                className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-gray-100/80 border border-gray-300/60 text-[11px] font-mono text-gray-700 cursor-help hover:bg-gray-200/80 hover:border-gray-400/80 transition-colors duration-200"
                data-testid={`badge-${badge.label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`}
              >
                <svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z"/>
                </svg>
                {badge.label}
              </span>
            </TooltipTrigger>
            <TooltipContent side="bottom" className="max-w-xs">
              <p className="text-xs leading-relaxed">{badge.tooltip}</p>
            </TooltipContent>
          </Tooltip>
        ))}
      </TooltipProvider>
    </div>
  );
};
