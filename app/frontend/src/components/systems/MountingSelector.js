/**
 * Mounting Type Selector — Step 1
 * Clean architectural SVG diagrams for Recessed / Surface / Suspended
 */
import React from 'react';
import { Check } from 'lucide-react';

const MOUNTING_OPTIONS = [
  {
    id: 'recessed',
    title: 'Recessed',
    description: 'Flush-mounted into the ceiling for a clean, minimal look',
    filterKey: 'magnetic-recessed',
    icon: (active) => (
      <svg viewBox="0 0 160 100" className="w-full h-full">
        {/* Ceiling slab */}
        <rect x="0" y="0" width="160" height="32" fill={active ? '#F0F0F0' : '#F5F5F5'} stroke="#E0E0E0" strokeWidth="0.5"/>
        <line x1="0" y1="32" x2="160" y2="32" stroke="#CCCCCC" strokeWidth="1"/>
        {/* Track recessed into ceiling */}
        <rect x="40" y="22" width="80" height="12" fill={active ? '#1A1A1A' : '#999'} rx="1"/>
        {/* Channel groove */}
        <rect x="50" y="26" width="60" height="4" fill={active ? '#333' : '#BBB'} rx="0.5"/>
        {/* Light beams */}
        <line x1="60" y1="34" x2="52" y2="70" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        <line x1="80" y1="34" x2="80" y2="74" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.8"/>
        <line x1="100" y1="34" x2="108" y2="70" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        {/* Light pools */}
        <ellipse cx="80" cy="82" rx="36" ry="5" fill={active ? '#C4A265' : '#E5E5E5'} opacity="0.15"/>
      </svg>
    ),
  },
  {
    id: 'surface',
    title: 'Surface',
    description: 'Mounted directly onto the ceiling surface',
    filterKey: 'magnetic-surface',
    icon: (active) => (
      <svg viewBox="0 0 160 100" className="w-full h-full">
        {/* Ceiling line */}
        <line x1="0" y1="12" x2="160" y2="12" stroke="#CCCCCC" strokeWidth="1" strokeDasharray="4 3"/>
        {/* Track on surface */}
        <rect x="40" y="12" width="80" height="14" fill={active ? '#1A1A1A' : '#999'} rx="1"/>
        {/* Channel */}
        <rect x="50" y="17" width="60" height="4" fill={active ? '#333' : '#BBB'} rx="0.5"/>
        {/* Light beams */}
        <line x1="60" y1="26" x2="52" y2="62" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        <line x1="80" y1="26" x2="80" y2="66" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.8"/>
        <line x1="100" y1="26" x2="108" y2="62" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        {/* Light pools */}
        <ellipse cx="80" cy="78" rx="36" ry="5" fill={active ? '#C4A265' : '#E5E5E5'} opacity="0.15"/>
      </svg>
    ),
  },
  {
    id: 'suspended',
    title: 'Suspended',
    description: 'Hung from the ceiling with suspension cables for an airy feel',
    filterKey: 'magnetic-suspended',
    icon: (active) => (
      <svg viewBox="0 0 160 100" className="w-full h-full">
        {/* Ceiling line */}
        <line x1="0" y1="6" x2="160" y2="6" stroke="#CCCCCC" strokeWidth="1" strokeDasharray="4 3"/>
        {/* Suspension wires */}
        <line x1="52" y1="6" x2="52" y2="38" stroke={active ? '#666' : '#BBB'} strokeWidth="0.8"/>
        <line x1="108" y1="6" x2="108" y2="38" stroke={active ? '#666' : '#BBB'} strokeWidth="0.8"/>
        {/* Wire mounting points */}
        <circle cx="52" cy="6" r="2" fill={active ? '#666' : '#CCC'}/>
        <circle cx="108" cy="6" r="2" fill={active ? '#666' : '#CCC'}/>
        {/* Track body */}
        <rect x="40" y="38" width="80" height="12" fill={active ? '#1A1A1A' : '#999'} rx="1"/>
        {/* Channel */}
        <rect x="50" y="42" width="60" height="4" fill={active ? '#333' : '#BBB'} rx="0.5"/>
        {/* Light beams */}
        <line x1="60" y1="50" x2="52" y2="78" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        <line x1="80" y1="50" x2="80" y2="82" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.8"/>
        <line x1="100" y1="50" x2="108" y2="78" stroke={active ? '#C4A265' : '#DDD'} strokeWidth="1" opacity="0.6"/>
        {/* Light pools */}
        <ellipse cx="80" cy="92" rx="36" ry="4" fill={active ? '#C4A265' : '#E5E5E5'} opacity="0.12"/>
      </svg>
    ),
  }
];

export default function MountingSelector({ configuration, onSelect }) {
  const selected = configuration.mountingType;

  return (
    <div className="space-y-5" data-testid="mounting-selector">
      <div>
        <p className="text-[11px] font-medium uppercase tracking-[0.12em] text-muted-foreground mb-1"
          style={{ fontFamily: 'var(--font-display)' }}>Step 1</p>
        <h3 className="text-lg font-bold tracking-tight" style={{ fontFamily: 'var(--font-display)' }}>
          Choose Mounting Type
        </h3>
        <p className="text-sm text-muted-foreground mt-0.5" style={{ fontFamily: 'var(--font-body)' }}>
          How will the track system be installed?
        </p>
      </div>

      <div className="space-y-3">
        {MOUNTING_OPTIONS.map((option) => {
          const isSelected = selected === option.id;
          return (
            <button
              key={option.id}
              onClick={() => onSelect(option.id, option.filterKey)}
              className={`w-full text-left border transition-colors duration-200 overflow-hidden group ${
                isSelected
                  ? 'border-foreground bg-muted/30'
                  : 'border-border hover:border-foreground/30'
              }`}
              data-testid={`mounting-${option.id}`}
            >
              <div className="flex items-center gap-4 p-4">
                <div className="w-32 h-20 flex-shrink-0">
                  {option.icon(isSelected)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <h4 className="font-semibold text-sm tracking-tight" style={{ fontFamily: 'var(--font-display)' }}>
                      {option.title}
                    </h4>
                    {isSelected && (
                      <div className="w-5 h-5 bg-foreground text-white flex items-center justify-center">
                        <Check className="w-3 h-3" />
                      </div>
                    )}
                  </div>
                  <p className="text-xs text-muted-foreground mt-0.5" style={{ fontFamily: 'var(--font-body)' }}>
                    {option.description}
                  </p>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
