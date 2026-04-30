import React from 'react';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../ui/tooltip';

/**
 * Engineering-style specification chip with mono font and optional tooltip
 * Per design guidelines: Professional badge for technical specs
 */
export const SpecChip = ({ label, tooltip, variant = 'default' }) => {
  const variantStyles = {
    warm: 'bg-[hsl(32,90%,95%)] text-[hsl(20,35%,25%)] border-[hsl(28,70%,85%)]',
    neutral: 'bg-[hsl(45,25%,96%)] text-[hsl(0,0%,20%)] border-[hsl(45,18%,86%)]',
    cool: 'bg-[hsl(196,70%,95%)] text-[hsl(205,40%,22%)] border-[hsl(196,55%,86%)]',
    control: 'bg-[hsl(160,40%,95%)] text-[hsl(160,35%,22%)] border-[hsl(160,30%,86%)]',
    default: 'bg-white/70 backdrop-blur-sm text-gray-900 border-gray-300/60'
  };

  const chip = (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 font-mono text-[11px] tracking-[-0.01em] shadow-sm transition-all duration-200 hover:shadow-md hover:border-gray-400/80 ${variantStyles[variant]}`}
      data-testid={`spec-chip-${label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`}
    >
      {label}
    </span>
  );

  if (tooltip) {
    return (
      <TooltipProvider>
        <Tooltip>
          <TooltipTrigger asChild>{chip}</TooltipTrigger>
          <TooltipContent>
            <p className="text-xs">{tooltip}</p>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    );
  }

  return chip;
};
