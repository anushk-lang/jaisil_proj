/**
 * Step 03 — Lighting Requirements
 * Lets the user pick luminaire types (spots, linear, wall washers, etc.)
 * and describe project needs. AI suggests the right mix.
 */
import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Sparkles, Check, Lightbulb, Target, Maximize2, Layers, Circle, Square } from 'lucide-react';

const LUMINAIRE_TYPES = [
  {
    id: 'spotlight',
    label: 'Spotlights',
    desc: 'Focused directional beam. Ideal for accent lighting, artwork, retail displays.',
    icon: Target,
    traits: ['Adjustable beam', 'Accent & task', '7W–18W range'],
  },
  {
    id: 'linear',
    label: 'Linear Modules',
    desc: 'Continuous uniform illumination. Perfect for corridors, offices, general ambient light.',
    icon: Maximize2,
    traits: ['Even wash', 'Ambient light', '12W–28W range'],
  },
  {
    id: 'wall-washer',
    label: 'Wall Washers',
    desc: 'Wide asymmetric beam washes walls evenly. Gallery, hospitality, feature walls.',
    icon: Layers,
    traits: ['Wide beam', 'Vertical surfaces', 'Drama & depth'],
  },
  {
    id: 'pendant',
    label: 'Magnetic Pendants',
    desc: 'Decorative hanging elements that magnetically snap to track. Dining, lounges.',
    icon: Circle,
    traits: ['Decorative', 'Snap-on', 'Ambient glow'],
  },
  {
    id: 'floodlight',
    label: 'Flood / Area',
    desc: 'High-output wide-angle modules for large open areas and high ceilings.',
    icon: Square,
    traits: ['High lumen', 'Wide angle', 'Large spaces'],
  },
];

export default function LightingRequirementsStep({
  config, setConfig, askAI, aiLoading
}) {
  const [requirements, setRequirements] = useState(config._customerRequirements || '');
  const selected = config._luminaireTypes || [];

  const toggle = (id) => {
    setConfig(p => {
      const cur = p._luminaireTypes || [];
      const next = cur.includes(id) ? cur.filter(x => x !== id) : [...cur, id];
      return { ...p, _luminaireTypes: next };
    });
  };

  const handleAISuggest = () => {
    const tl = config.metadata?.total_length || 0;
    const q = `Project: ${config.mountingType} mounted ${config.layout} track system, ${tl.toFixed(1)}m total.
Selected luminaire types: ${selected.length > 0 ? selected.join(', ') : 'none yet'}.
Customer requirements: "${requirements || 'not specified'}".
Suggest the ideal mix of luminaire types and specific products with quantities for this system. Include placement strategy.`;
    askAI(q, `${config.bodyFinish || 'black'} finish, ${config.dimmingProtocol || 'dali'} control`, true);
  };

  return (
    <div data-testid="lighting-requirements-step">
      <p className="text-xs font-bold tracking-[0.2em] uppercase text-[#C4A265] mb-1"
        style={{ fontFamily: "'Satoshi', sans-serif" }}>Step 03</p>
      <h2 className="text-2xl md:text-3xl font-medium tracking-tight text-[#1A1A1A] mb-1"
        style={{ fontFamily: "'Satoshi', sans-serif" }}>What lighting do you need?</h2>
      <p className="text-sm text-[#737373] mb-10" style={{ fontFamily: "'Inter', sans-serif" }}>
        Select the types of luminaires for your project. This filters the catalogue in the next step.
      </p>

      {/* Luminaire Type Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-10">
        {LUMINAIRE_TYPES.map(lt => {
          const sel = selected.includes(lt.id);
          const Icon = lt.icon;
          return (
            <button key={lt.id} onClick={() => toggle(lt.id)}
              className={`cfg-card-hover text-left rounded-xl overflow-hidden transition-all duration-300 ${
                sel
                  ? 'border-2 border-[#1A1A1A] shadow-[0_12px_40px_rgba(0,0,0,0.08)]'
                  : 'border border-[#E6E6E6] hover:border-[#1A1A1A]/20'
              }`}
              data-testid={`luminaire-type-${lt.id}`}>
              <div className={`p-6 transition-colors duration-300 ${sel ? 'bg-[#1A1A1A]' : 'bg-gradient-to-br from-white to-[#F5F5F5]'}`}>
                <div className="flex items-center justify-between mb-3">
                  <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                    sel ? 'bg-white/10' : 'bg-[#F0F0F0]'
                  }`}>
                    <Icon className={`w-5 h-5 ${sel ? 'text-[#C4A265]' : 'text-[#737373]'}`} />
                  </div>
                  {sel && (
                    <div className="w-6 h-6 bg-[#C4A265] text-white rounded-full flex items-center justify-center cfg-magnetic-snap">
                      <Check className="w-3.5 h-3.5" />
                    </div>
                  )}
                </div>
                <h3 className={`text-base font-bold tracking-tight mb-1 ${sel ? 'text-white' : 'text-[#1A1A1A]'}`}
                  style={{ fontFamily: "'Satoshi', sans-serif" }}>{lt.label}</h3>
                <p className={`text-xs leading-relaxed mb-3 ${sel ? 'text-white/60' : 'text-[#737373]'}`}
                  style={{ fontFamily: "'Inter', sans-serif" }}>{lt.desc}</p>
                <div className="flex flex-wrap gap-1.5">
                  {lt.traits.map(t => (
                    <span key={t} className={`text-[9px] px-2 py-0.5 rounded-full ${
                      sel ? 'bg-white/10 text-white/70' : 'bg-[#F0F0F0] text-[#737373]'
                    }`}>{t}</span>
                  ))}
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {/* Customer Requirements */}
      <div className="max-w-2xl">
        <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-3"
          style={{ fontFamily: "'Satoshi', sans-serif" }}>
          Project Requirements
          <span className="text-[#737373] font-normal normal-case tracking-normal ml-2">Optional</span>
        </p>
        <textarea
          value={requirements}
          onChange={e => {
            setRequirements(e.target.value);
            setConfig(p => ({ ...p, _customerRequirements: e.target.value }));
          }}
          placeholder="e.g. Modern office reception, 4m ceiling height, need accent lighting on brand wall and general illumination in the open plan area..."
          rows={3}
          className="w-full border border-[#E6E6E6] rounded-xl px-5 py-4 text-sm text-[#1A1A1A] placeholder:text-[#CCC] focus:outline-none focus:border-[#1A1A1A] transition-colors duration-200 resize-none"
          style={{ fontFamily: "'Inter', sans-serif" }}
          data-testid="customer-requirements-input"
        />

        <Button
          variant="outline"
          size="sm"
          className="mt-3 text-xs gap-1.5 border-[#C4A265]/30 text-[#C4A265] hover:bg-[#C4A265]/5 hover:border-[#C4A265]"
          disabled={aiLoading}
          onClick={handleAISuggest}
          data-testid="ai-suggest-lighting-btn"
        >
          <Sparkles className="w-3.5 h-3.5" />
          {aiLoading ? 'Thinking...' : 'Get AI Recommendation'}
        </Button>
      </div>

      {selected.length > 0 && (
        <div className="mt-8 flex items-center gap-2 text-xs text-[#737373]">
          <Lightbulb className="w-3.5 h-3.5 text-[#C4A265]" />
          <span>Selected: <strong className="text-[#1A1A1A]">{selected.map(s => LUMINAIRE_TYPES.find(l => l.id === s)?.label).join(', ')}</strong></span>
        </div>
      )}
    </div>
  );
}

export { LUMINAIRE_TYPES };
