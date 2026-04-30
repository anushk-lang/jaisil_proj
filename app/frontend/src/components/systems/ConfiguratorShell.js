/**
 * Intelligent System Configurator — Premium Edition
 * Full-width step wizard with AI vision ceiling plan analysis,
 * auto-calculation, glass-morphism, and micro-interactions.
 */

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Input } from '@/components/ui/input';
import {
  ArrowLeft, ArrowRight, Check, Download, FileText,
  Copy, Share2, Link2, Loader2, Zap, Ruler, Package,
  ChevronUp, ChevronDown, Lightbulb, Sparkles, X,
  Upload, Image as ImageIcon, Eye
} from 'lucide-react';
import { downloadCSV, generateSpecSheet, copyToClipboard } from '@/utils/bomExport';
import html2canvas from 'html2canvas';
import {
  calculateTrackBOM, suggestAccessories, recommendDriver, suggestFixtureCount
} from '@/utils/configuratorLogic';
import { toast } from 'sonner';
import LightingRequirementsStep, { LUMINAIRE_TYPES } from './LightingRequirementsStep';
import SystemVisualizer from './SystemVisualizer';

const API = process.env.REACT_APP_BACKEND_URL;

const STEPS = [
  { id: 'mounting', title: 'Mounting', num: '01' },
  { id: 'dimensions', title: 'Layout & Dimensions', num: '02' },
  { id: 'lighting-req', title: 'Lighting Type', num: '03' },
  { id: 'fixtures', title: 'Light Modules', num: '04' },
  { id: 'finish', title: 'Body Finish', num: '05' },
  { id: 'power', title: 'Power & Control', num: '06' },
  { id: 'visualizer', title: 'System Preview', num: '07' },
  { id: 'summary', title: 'Bill of Materials', num: '08' },
  { id: 'export', title: 'Export', num: '09' },
];

/* ═══ SVGs ═══ */
function MountingSVG({ id, active }) {
  const t = active ? '#1A1A1A' : '#B0B0B0';
  const b = active ? '#C4A265' : '#DDD';
  const c = active ? '#F0F0F0' : '#F7F7F7';
  if (id === 'recessed') return (
    <svg viewBox="0 0 200 120" className="w-full h-full">
      <rect x="0" y="0" width="200" height="38" fill={c} stroke="#E0E0E0" strokeWidth="0.5"/>
      <line x1="0" y1="38" x2="200" y2="38" stroke="#CCC" strokeWidth="1"/>
      <rect x="50" y="26" width="100" height="14" fill={t} rx="2"/>
      <rect x="62" y="31" width="76" height="5" fill={active?'#444':'#CCC'} rx="1"/>
      <line x1="74" y1="40" x2="62" y2="88" stroke={b} strokeWidth="1.5" opacity="0.4"/>
      <line x1="100" y1="40" x2="100" y2="92" stroke={b} strokeWidth="1.5" opacity="0.6"/>
      <line x1="126" y1="40" x2="138" y2="88" stroke={b} strokeWidth="1.5" opacity="0.4"/>
      <ellipse cx="100" cy="104" rx="50" ry="6" fill={b} opacity="0.08"/>
    </svg>
  );
  if (id === 'surface') return (
    <svg viewBox="0 0 200 120" className="w-full h-full">
      <line x1="0" y1="16" x2="200" y2="16" stroke="#CCC" strokeWidth="1" strokeDasharray="5 4"/>
      <rect x="50" y="16" width="100" height="16" fill={t} rx="2"/>
      <rect x="62" y="22" width="76" height="5" fill={active?'#444':'#CCC'} rx="1"/>
      <line x1="74" y1="32" x2="62" y2="82" stroke={b} strokeWidth="1.5" opacity="0.4"/>
      <line x1="100" y1="32" x2="100" y2="86" stroke={b} strokeWidth="1.5" opacity="0.6"/>
      <line x1="126" y1="32" x2="138" y2="82" stroke={b} strokeWidth="1.5" opacity="0.4"/>
      <ellipse cx="100" cy="100" rx="50" ry="6" fill={b} opacity="0.08"/>
    </svg>
  );
  if (id === 'suspended') return (
    <svg viewBox="0 0 200 120" className="w-full h-full">
      <line x1="0" y1="8" x2="200" y2="8" stroke="#CCC" strokeWidth="1" strokeDasharray="5 4"/>
      <line x1="66" y1="8" x2="66" y2="44" stroke={active?'#777':'#CCC'} strokeWidth="0.8"/>
      <line x1="134" y1="8" x2="134" y2="44" stroke={active?'#777':'#CCC'} strokeWidth="0.8"/>
      <circle cx="66" cy="8" r="2.5" fill={active?'#777':'#CCC'}/>
      <circle cx="134" cy="8" r="2.5" fill={active?'#777':'#CCC'}/>
      <rect x="50" y="44" width="100" height="14" fill={t} rx="2"/>
      <rect x="62" y="49" width="76" height="5" fill={active?'#444':'#CCC'} rx="1"/>
      <line x1="74" y1="58" x2="62" y2="92" stroke={b} strokeWidth="1.5" opacity="0.4"/>
      <line x1="100" y1="58" x2="100" y2="96" stroke={b} strokeWidth="1.5" opacity="0.6"/>
      <line x1="126" y1="58" x2="138" y2="92" stroke={b} strokeWidth="1.5" opacity="0.4"/>
    </svg>
  );
  return null;
}

function LayoutIcon({ id, active }) {
  const s = active ? '#1A1A1A' : '#BBB'; const w = 2.5;
  if (id === 'linear') return <svg viewBox="0 0 80 40" className="w-full h-full"><line x1="8" y1="20" x2="72" y2="20" stroke={s} strokeWidth={w} strokeLinecap="round"/></svg>;
  if (id === 'l-shape') return <svg viewBox="0 0 80 40" className="w-full h-full"><polyline points="8,8 8,32 72,32" fill="none" stroke={s} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round"/></svg>;
  if (id === 'u-shape') return <svg viewBox="0 0 80 40" className="w-full h-full"><polyline points="8,8 8,32 72,32 72,8" fill="none" stroke={s} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round"/></svg>;
  if (id === 'rectangle') return <svg viewBox="0 0 80 40" className="w-full h-full"><rect x="8" y="6" width="64" height="28" fill="none" stroke={s} strokeWidth={w} rx="1"/></svg>;
  if (id === 'full-circle') return <svg viewBox="0 0 80 40" className="w-full h-full"><circle cx="40" cy="20" r="16" fill="none" stroke={s} strokeWidth={w}/></svg>;
  if (id === 'half-circle') return <svg viewBox="0 0 80 40" className="w-full h-full"><path d="M 20 32 A 20 20 0 0 1 60 32" fill="none" stroke={s} strokeWidth={w} strokeLinecap="round"/></svg>;
  if (id === 'quarter-circle') return <svg viewBox="0 0 80 40" className="w-full h-full"><path d="M 20 32 A 24 24 0 0 1 56 8" fill="none" stroke={s} strokeWidth={w} strokeLinecap="round"/></svg>;
  if (id === 'custom-arc') return <svg viewBox="0 0 80 40" className="w-full h-full"><path d="M 12 28 Q 40 -4 68 28" fill="none" stroke={s} strokeWidth={w} strokeLinecap="round"/><circle cx="40" cy="10" r="2" fill={s}/></svg>;
  return null;
}

/* ═══ MAIN SHELL ═══ */
export default function ConfiguratorShell({ familyData, onBack }) {
  const [step, setStep] = useState(0);
  const [bomOpen, setBomOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [shareCode, setShareCode] = useState(null);
  const [aiTip, setAiTip] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [stepKey, setStepKey] = useState(0); // triggers animation
  const canvasSnapshotRef = useRef(null);

  const [config, setConfig] = useState({
    family: familyData.family_name,
    mountingType: null, mountingFilter: null,
    layout: (familyData.family_name || '').toUpperCase() === 'CURVED MAGNETO' ? 'full-circle' : 'linear',
    dimensions: { length: 3, width: 2, arm1: 3, arm2: 2, arm3: 3, diameter: 800, arc_angle: 180 },
    bodyFinish: 'black', dimmingProtocol: 'dali',
    fixtures: [], tracks: [], drivers: [], connectors: [], accessories: [],
    _autoJoiners: 0, _autoAccessories: [],
    _luminaireTypes: [], _customerRequirements: '',
    metadata: { created_at: new Date().toISOString(), total_wattage: 0, total_length: 0 }
  });

  const allFixtures = [
    ...(familyData.components.find(c => c.component_type === 'fixtures')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'spot_light')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'linear_light')?.options || []),
  ];
  const allTracks = [
    ...(familyData.components.find(c => c.component_type === 'tracks')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'track')?.options || []),
  ];
  const allDrivers = [
    ...(familyData.components.find(c => c.component_type === 'drivers')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'driver')?.options || []),
  ];
  // Connectors include: connector, end_cap (DB uses singular types)
  const allConnectors = [
    ...(familyData.components.find(c => c.component_type === 'connector')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'connectors')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'end_cap')?.options || []),
  ];
  // Accessories include: accessory, feeder, suspension_kit
  const allAccessoriesRaw = [
    ...(familyData.components.find(c => c.component_type === 'accessory')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'accessories')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'feeder')?.options || []),
    ...(familyData.components.find(c => c.component_type === 'suspension_kit')?.options || []),
  ];

  // Auto tracks from dimensions
  useEffect(() => {
    if (!config.mountingType) return;
    const { trackItems, totalJoiners } = calculateTrackBOM(config.layout, config.dimensions, config.mountingType, config.family);
    const auto = trackItems.map(ti => allTracks.find(t => t.base_code === ti.sku)).filter(Boolean);
    setConfig(p => {
      const prevTrackKeys = (p.tracks || []).map(t => t.base_code).sort().join(',');
      const newTrackKeys = auto.map(t => t.base_code).sort().join(',');
      if (prevTrackKeys === newTrackKeys && p._autoJoiners === totalJoiners) return p;
      return { ...p, _autoJoiners: totalJoiners, tracks: auto.map((t, i) => ({ ...t, quantity: 1, config_id: `at-${t.base_code}-${i}` })) };
    });
  }, [config.layout, config.dimensions, config.mountingType, allTracks]);

  // Metadata
  useEffect(() => {
    let tw = 0, tl = 0;
    const isCurved = ['full-circle', 'half-circle', 'quarter-circle', 'custom-arc'].includes(config.layout);
    config.fixtures.forEach(f => { tw += (f.calculated_watts || 0) * (f.quantity || 1); });
    if (isCurved) {
      // For curved: calculate circumference from diameter
      const d = config.dimensions.diameter || 800;
      const circumMM = Math.PI * d;
      const fractions = { 'full-circle': 1, 'half-circle': 0.5, 'quarter-circle': 0.25, 'custom-arc': (config.dimensions.arc_angle || 180) / 360 };
      tl = (circumMM * (fractions[config.layout] || 1)) / 1000; // convert mm to m
    } else {
      config.tracks.forEach(t => { const m = (t.name || '').match(/(\d+(?:\.\d+)?)\s*M/i); if (m) tl += parseFloat(m[1]) * (t.quantity || 1); });
    }
    setConfig(p => ({ ...p, metadata: { ...p.metadata, total_wattage: tw, total_length: tl } }));
  }, [config.fixtures, config.tracks, config.layout, config.dimensions.diameter, config.dimensions.arc_angle]);

  // Auto accessories on summary AND visualizer steps (so they show in BOM preview)
  useEffect(() => {
    if (STEPS[step]?.id === 'summary' || STEPS[step]?.id === 'visualizer') {
      const sug = suggestAccessories(config, allConnectors, allAccessoriesRaw);
      const newConn = sug.filter(s => allConnectors.some(c => c.base_code === s.base_code));
      const newAcc = sug.filter(s => !allConnectors.some(c => c.base_code === s.base_code));
      // Only update if different (prevents infinite re-render)
      setConfig(p => {
        const prevConnKeys = (p.connectors || []).map(c => `${c.base_code}:${c.quantity}`).sort().join(',');
        const prevAccKeys = (p.accessories || []).map(a => `${a.base_code}:${a.quantity}`).sort().join(',');
        const newConnKeys = newConn.map(c => `${c.base_code}:${c.quantity}`).sort().join(',');
        const newAccKeys = newAcc.map(a => `${a.base_code}:${a.quantity}`).sort().join(',');
        if (prevConnKeys === newConnKeys && prevAccKeys === newAccKeys) return p;
        return {
          ...p,
          connectors: newConn.map((s, i) => ({ ...s, config_id: `ac-${s.base_code}-${i}` })),
          accessories: newAcc.map((s, i) => ({ ...s, config_id: `aa-${s.base_code}-${i}` })),
        };
      });
    }
  }, [step, config.mountingType, config.layout, config._autoJoiners, config.fixtures.length, allConnectors, allAccessoriesRaw]);

  // Auto driver on power/visualizer/summary steps — recalculates when wattage changes
  useEffect(() => {
    const sid = STEPS[step]?.id;
    if ((sid === 'power' || sid === 'visualizer' || sid === 'summary') && config.metadata.total_wattage > 0) {
      const { recommended } = recommendDriver(config.metadata.total_wattage, allDrivers, config.family);
      if (recommended) {
        const dp = allDrivers.find(d => d.base_code === recommended.sku);
        if (dp) {
          setConfig(p => {
            // Only update if driver changed or not set
            const current = p.drivers[0];
            if (current && current.base_code === dp.base_code) return p;
            return { ...p, drivers: [{ ...dp, quantity: 1, config_id: `ad-${dp.base_code}` }] };
          });
        }
      }
    }
  }, [step, config.metadata.total_wattage, allDrivers]);

  const addFixture = (f) => setConfig(p => ({
    ...p, fixtures: [...p.fixtures, { ...f, calculated_watts: parseFloat((f.specs?.power || '0').replace(/[^0-9.]/g, '')) || 0, quantity: 1, config_id: Date.now() + Math.random() }]
  }));
  const removeItem = (k, cid) => setConfig(p => ({ ...p, [k]: p[k].filter(i => i.config_id !== cid) }));
  const updateQty = (k, cid, q) => setConfig(p => ({ ...p, [k]: p[k].map(i => i.config_id === cid ? { ...i, quantity: Math.max(0, q) } : i) }));

  const applyPreset = useCallback((preset) => {
    const pc = preset.config;
    const mountingMap = { recessed: 'magnetic-recessed', surface: 'magnetic-surface', suspended: 'magnetic-suspended' };
    // Resolve fixture SKUs to actual fixture objects
    const presetFixtures = [];
    (pc.fixtures || []).forEach(pf => {
      const match = allFixtures.find(f => f.base_code === pf.sku);
      if (match) {
        for (let i = 0; i < (pf.quantity || 1); i++) {
          presetFixtures.push({
            ...match,
            calculated_watts: parseFloat((match.specs?.power || '0').replace(/[^0-9.]/g, '')) || 0,
            quantity: 1,
            config_id: `preset-${pf.sku}-${i}-${Date.now()}`
          });
        }
      }
    });
    setConfig(p => ({
      ...p,
      mountingType: pc.mountingType,
      mountingFilter: mountingMap[pc.mountingType] || pc.mountingType,
      layout: pc.layout || 'linear',
      dimensions: { ...p.dimensions, ...(pc.dimensions || {}) },
      bodyFinish: pc.bodyFinish || 'black',
      dimmingProtocol: pc.dimmingProtocol || 'dali',
      fixtures: presetFixtures,
    }));
    // Jump to Step 4 (Light Modules) so user can review/customize
    setTimeout(() => goStep(3), 100);
    toast.success(`Template "${preset.name}" applied! Review your fixtures.`);
  }, [allFixtures]);

  const totalBom = config.fixtures.length + config.tracks.length + config.drivers.length + config.connectors.length + config.accessories.length;
  const canNext = () => {
    if (STEPS[step].id === 'mounting' && !config.mountingType) return false;
    return true;
  };

  const goStep = (i) => {
    // Capture 2D canvas snapshot when leaving the visualizer step
    if (STEPS[step]?.id === 'visualizer' && i !== step) {
      const el = document.querySelector('[data-testid="visualizer-canvas"]');
      if (el) {
        html2canvas(el, { backgroundColor: '#141416', scale: 1.5, useCORS: true, logging: false })
          .then(c => { canvasSnapshotRef.current = c.toDataURL('image/png'); })
          .catch(() => {});
      }
    }
    setStep(i); setStepKey(k => k + 1);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const res = await fetch(`${API}/api/systems/configurations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(config) });
      const data = await res.json();
      setShareCode(data.share_code);
      try { await navigator.clipboard.writeText(`${window.location.origin}/shared-config/${data.share_code}`); toast.success('Saved! Link copied.'); }
      catch { toast.success(`Saved! Code: ${data.share_code}`); }
    } catch { toast.error('Failed to save'); }
    finally { setSaving(false); }
  };

  const askAI = useCallback(async (question, context, structured = false) => {
    setAiLoading(true);
    try {
      // Build rich context from current configuration
      const richContext = [
        context,
        `Layout: ${config.layout}, Mounting: ${config.mountingType}`,
        `Dimensions: ${JSON.stringify(config.dimensions)}`,
        `Total track length: ${config.metadata?.total_length?.toFixed(1) || 0}m`,
        `Total wattage: ${config.metadata?.total_wattage?.toFixed(0) || 0}W`,
        `Current fixtures (${config.fixtures.length}): ${config.fixtures.map(f => f.base_code).join(', ') || 'None'}`,
        config.customerRequirements ? `Customer requirements: ${config.customerRequirements}` : '',
        config.luminaireTypes?.length ? `Requested luminaire types: ${config.luminaireTypes.join(', ')}` : '',
      ].filter(Boolean).join('\n');

      const r = await fetch(`${API}/api/systems/ai-suggest`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question, context: richContext, structured, family: config.family }) });
      const d = await r.json();
      setAiTip(d.suggestion);
      // If structured mode returns product recommendations, auto-add them
      if (structured && d.products && d.products.length > 0) {
        d.products.forEach(rec => {
          const match = allFixtures.find(f => f.base_code === rec.sku);
          if (match) {
            for (let i = 0; i < (rec.quantity || 1); i++) addFixture(match);
          }
        });
        toast.success(`AI added ${d.products.length} recommended products`);
      }
      return d;
    } catch { setAiTip('Configure based on your project needs.'); return null; }
    finally { setAiLoading(false); }
  }, [allFixtures, addFixture, config]);

  const sid = STEPS[step].id;

  return (
    <div className="h-screen flex flex-col bg-white overflow-hidden" data-testid="configurator-shell">
      {/* ═══ HEADER ═══ */}
      <header className="flex-shrink-0 border-b border-[#E6E6E6] px-6 lg:px-10 py-2.5 bg-white">
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm" onClick={onBack} className="text-[#737373] hover:text-[#1A1A1A] -ml-2" data-testid="configurator-back-btn">
              <ArrowLeft className="w-4 h-4 mr-1" /> Back
            </Button>
            <Separator orientation="vertical" className="h-5" />
            <h1 className="text-sm tracking-tight" style={{ fontFamily: "'Satoshi', sans-serif" }}>
              <span className="font-light text-[#737373]">{familyData.family_name}</span>
              <span className="font-bold text-[#1A1A1A] ml-1.5">System Builder</span>
            </h1>
          </div>
          <div className="flex items-center gap-2">
            {shareCode && (
              <Button size="sm" variant="outline" data-testid="share-whatsapp-btn" className="h-8 text-xs gap-1.5 border-[#E6E6E6]"
                onClick={() => window.open(`https://wa.me/?text=${encodeURIComponent(`${config.family}: ${window.location.origin}/shared-config/${shareCode}`)}`, '_blank')}>
                <Share2 className="w-3.5 h-3.5" /> WhatsApp
              </Button>
            )}
            <Button size="sm" onClick={handleSave} disabled={saving || totalBom === 0}
              className="h-8 px-5 text-[10px] font-bold uppercase tracking-[0.15em] bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 rounded-md"
              style={{ fontFamily: "'Satoshi', sans-serif" }} data-testid="save-share-btn">
              {saving ? <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin" /> : shareCode ? <Link2 className="w-3.5 h-3.5 mr-1.5" /> : <Share2 className="w-3.5 h-3.5 mr-1.5" />}
              {shareCode ? 'Copy Link' : 'Save & Share'}
            </Button>
          </div>
        </div>
        {/* Step tabs */}
        <div className="flex items-center gap-0 mt-2.5 -mb-[1px] max-w-7xl mx-auto overflow-x-auto">
          {STEPS.map((s, i) => {
            const act = i === step, done = i < step, dis = i > step + 1;
            return (
              <button key={s.id} onClick={() => !dis && goStep(i)} disabled={dis}
                className={`flex items-center gap-1.5 px-3 py-2 text-[10px] uppercase tracking-[0.14em] whitespace-nowrap border-b-2 transition-colors duration-200 ${
                  act ? 'text-[#1A1A1A] font-bold border-[#1A1A1A]' :
                  done ? 'text-[#737373] font-medium border-transparent hover:text-[#1A1A1A] hover:border-[#E6E6E6]' :
                  'text-[#D4D4D4] border-transparent cursor-not-allowed'
                }`} style={{ fontFamily: "'Satoshi', sans-serif" }}
                data-testid={`step-${s.id}-btn`}>
                <span className={`w-5 h-5 flex items-center justify-center text-[9px] font-bold rounded-sm ${
                  act ? 'bg-[#1A1A1A] text-white' : done ? 'bg-[#C4A265] text-white' : 'bg-[#F0F0F0] text-[#CCC]'
                }`}>{done ? <Check className="w-3 h-3" /> : s.num}</span>
                <span className="hidden lg:inline">{s.title}</span>
              </button>
            );
          })}
        </div>
      </header>

      {/* ═══ MAIN ═══ */}
      <main className="flex-1 overflow-y-auto">
        <div key={stepKey} className="cfg-step-enter px-6 lg:px-10 xl:px-16 py-10 max-w-7xl mx-auto">
          {aiTip && (
            <div className="mb-8 border border-[#C4A265]/30 bg-[#C4A265]/5 p-4 rounded-lg flex gap-3 items-start" data-testid="ai-tip">
              <Sparkles className="w-4 h-4 mt-0.5 text-[#C4A265] flex-shrink-0" />
              <p className="flex-1 text-sm text-[#1A1A1A] leading-relaxed">{aiTip}</p>
              <button onClick={() => setAiTip(null)} className="text-[#C4A265]/50 hover:text-[#C4A265]"><X className="w-4 h-4" /></button>
            </div>
          )}
          {sid === 'mounting' && <MountingStep config={config} setConfig={setConfig} presets={familyData.presets || []} applyPreset={applyPreset} />}
          {sid === 'dimensions' && <DimensionsStep config={config} setConfig={setConfig} askAI={askAI} aiLoading={aiLoading} />}
          {sid === 'lighting-req' && <LightingRequirementsStep config={config} setConfig={setConfig} askAI={askAI} aiLoading={aiLoading} />}
          {sid === 'fixtures' && <FixturesStep config={config} allFixtures={allFixtures} addFixture={addFixture} removeItem={removeItem} askAI={askAI} aiLoading={aiLoading} />}
          {sid === 'finish' && <FinishStep config={config} setConfig={setConfig} />}
          {sid === 'power' && <PowerStep config={config} setConfig={setConfig} allDrivers={allDrivers} removeItem={removeItem} />}
          {sid === 'visualizer' && <SystemVisualizer config={config} setConfig={setConfig} updateQty={updateQty} removeItem={removeItem} allFixtures={allFixtures} addFixture={addFixture} askAI={askAI} aiLoading={aiLoading} aiTip={aiTip} />}
          {sid === 'summary' && <SummaryStep config={config} updateQty={updateQty} removeItem={removeItem} />}
          {sid === 'export' && <ExportStep config={config} familyData={familyData} canvasSnapshot={canvasSnapshotRef.current} />}
        </div>
      </main>

      {/* ═══ BOTTOM BAR (glass) ═══ */}
      <footer className="flex-shrink-0 cfg-glass-bar border-t border-[#E6E6E6] px-6 lg:px-10 py-3">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <Button variant="outline" onClick={() => goStep(Math.max(0, step - 1))} disabled={step === 0}
            className="h-10 px-6 text-[10px] uppercase tracking-[0.14em] font-semibold border-[#E6E6E6] hover:border-[#1A1A1A] rounded-md"
            style={{ fontFamily: "'Satoshi', sans-serif" }} data-testid="step-prev-btn">
            <ArrowLeft className="w-3.5 h-3.5 mr-1.5" /> Previous
          </Button>
          <button onClick={() => setBomOpen(!bomOpen)} className="flex items-center gap-5 px-5 py-2 hover:bg-[#F5F5F5]/60 rounded-lg transition-colors duration-200" data-testid="bom-toggle">
            <span className="flex items-center gap-1.5 text-xs"><Package className="w-3.5 h-3.5 text-[#737373]" /><span className="font-mono font-bold text-[#1A1A1A]">{totalBom}</span><span className="text-[#737373]">items</span></span>
            <Separator orientation="vertical" className="h-4" />
            <span className="flex items-center gap-1.5 text-xs"><Zap className="w-3.5 h-3.5 text-[#C4A265]" /><span className="font-mono font-bold text-[#1A1A1A]">{config.metadata.total_wattage.toFixed(0)}W</span></span>
            <span className="flex items-center gap-1.5 text-xs"><Ruler className="w-3.5 h-3.5 text-[#737373]" /><span className="font-mono font-bold text-[#1A1A1A]">{config.metadata.total_length.toFixed(1)}m</span></span>
            {bomOpen ? <ChevronDown className="w-4 h-4 text-[#737373]" /> : <ChevronUp className="w-4 h-4 text-[#737373]" />}
          </button>
          <Button onClick={() => goStep(Math.min(STEPS.length - 1, step + 1))} disabled={!canNext() || step === STEPS.length - 1}
            className="h-10 px-6 text-[10px] uppercase tracking-[0.14em] font-bold bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 rounded-md"
            style={{ fontFamily: "'Satoshi', sans-serif" }} data-testid="step-next-btn">
            {step === STEPS.length - 2 ? 'Export' : 'Continue'} <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </Button>
        </div>
        {bomOpen && totalBom > 0 && (
          <div className="max-w-7xl mx-auto mt-3 pt-3 border-t border-[#E6E6E6]" data-testid="bom-panel">
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
              {[...config.tracks, ...config.fixtures, ...config.drivers, ...config.connectors, ...config.accessories].map(it => (
                <div key={it.config_id} className="flex items-center justify-between gap-2 px-3 py-2 border border-[#E6E6E6] rounded text-xs bg-white">
                  <div className="min-w-0"><p className="truncate font-semibold text-[#1A1A1A]">{it.base_code}</p><p className="text-[10px] text-[#737373] truncate">{it.name?.substring(0, 22)}</p></div>
                  <span className="font-mono text-[10px] text-[#737373] flex-shrink-0">x{it.quantity || 1}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </footer>
    </div>
  );
}

/* ═══ Shared ═══ */
function Overline({ children }) {
  return <p className="text-xs font-bold tracking-[0.2em] uppercase text-[#C4A265] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>{children}</p>;
}
function StepTitle({ children }) {
  // Apply thin/thick pattern: first words thin (300), last word(s) thick (700)
  const text = typeof children === 'string' ? children : '';
  const words = text.split(' ');
  if (words.length > 1) {
    const thin = words.slice(0, -1).join(' ');
    const thick = words[words.length - 1];
    return (
      <h2 className="text-2xl md:text-3xl tracking-tight text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>
        <span style={{ fontWeight: 300 }}>{thin} </span>
        <span style={{ fontWeight: 700 }}>{thick}</span>
      </h2>
    );
  }
  return <h2 className="text-2xl md:text-3xl font-bold tracking-tight text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>{children}</h2>;
}
function StepSub({ children }) {
  return <p className="text-sm text-[#737373] mb-10" style={{ fontFamily: "'Inter', sans-serif" }}>{children}</p>;
}

/* ═══ STEP 1: MOUNTING ═══ */
const OMNIA_MOUNTING_IMAGES = {
  recessed: '/images/systems/omnia/application/omniaaa-01.jpg',
  surface: '/images/systems/omnia/application/omniaaa-24.jpg',
  suspended: '/images/systems/omnia/application/omniaaa-12.jpg',
};
const CURVED_MOUNTING_IMAGES = {
  recessed: '/images/systems/curved-magneto/application/page4_img4.jpg',
  surface: '/images/systems/curved-magneto/application/page4_img3.jpg',
  suspended: '/images/systems/curved-magneto/application/page3_img4.jpg',
};

function MountingStep({ config, setConfig, presets, applyPreset }) {
  const isOmnia = config.family?.toUpperCase() === 'OMNIA';
  const isCurved = config.family?.toUpperCase() === 'CURVED MAGNETO';
  const mountImages = isOmnia ? OMNIA_MOUNTING_IMAGES : isCurved ? CURVED_MOUNTING_IMAGES : null;
  const opts = [
    { id: 'recessed', f: 'magnetic-recessed', t: 'Recessed', d: 'Track flush-mounted into ceiling cavity. Seamless, minimal aesthetic for modern interiors.' },
    { id: 'surface', f: 'magnetic-surface', t: 'Surface Mounted', d: 'Track fixed directly onto ceiling surface. Ideal for retrofit projects and exposed ceilings.' },
    { id: 'suspended', f: 'magnetic-suspended', t: 'Suspended', d: 'Track hung via cables. Creates visual depth — perfect for high ceilings and feature areas.' },
  ];
  const tagIcons = { office: '🏢', retail: '🛍', gallery: '🖼', showroom: '✨', recessed: null, surface: null, suspended: null };
  return (
    <div data-testid="mounting-selector">
      {/* Presets Section */}
      {presets.length > 0 && (
        <div className="mb-12">
          <div className="flex items-center gap-2 mb-1">
            <Sparkles className="w-4 h-4 text-[#C4A265]" />
            <p className="text-xs font-bold tracking-[0.2em] uppercase text-[#C4A265]" style={{ fontFamily: "'Satoshi', sans-serif" }}>Quick Start</p>
          </div>
          <p className="text-sm text-[#737373] mb-5" style={{ fontFamily: "'Inter', sans-serif" }}>Pick a pre-configured template and customise from there.</p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {presets.map(p => (
              <button key={p.id} onClick={() => applyPreset(p)}
                className="cfg-card-hover text-left rounded-xl border border-[#E6E6E6] hover:border-[#C4A265]/50 hover:shadow-[0_8px_30px_rgba(196,162,101,0.08)] p-5 transition-all duration-300 group"
                data-testid={`preset-${p.id}`}>
                <div className="flex items-center gap-2 mb-2">
                  {(p.tags || []).filter(t => tagIcons[t] && tagIcons[t] !== null).slice(0, 1).map(t => (
                    <span key={t} className="text-sm">{tagIcons[t]}</span>
                  ))}
                  <h4 className="text-sm font-bold text-[#1A1A1A] group-hover:text-[#C4A265] transition-colors" style={{ fontFamily: "'Satoshi', sans-serif" }}>{p.name}</h4>
                </div>
                <p className="text-[11px] text-[#737373] leading-relaxed mb-3" style={{ fontFamily: "'Inter', sans-serif" }}>{p.description}</p>
                <div className="flex flex-wrap gap-1.5">
                  {(p.tags || []).map(t => (
                    <Badge key={t} variant="outline" className="text-[9px] border-[#E6E6E6] text-[#999] capitalize rounded-full">{t}</Badge>
                  ))}
                </div>
                <div className="mt-3 flex items-center gap-1 text-[10px] font-semibold text-[#C4A265] opacity-0 group-hover:opacity-100 transition-opacity">
                  <ArrowRight className="w-3 h-3" /> Apply & Customise
                </div>
              </button>
            ))}
          </div>
          <div className="my-8 flex items-center gap-4">
            <div className="flex-1 h-px bg-[#E6E6E6]" />
            <span className="text-[10px] font-bold uppercase tracking-[0.2em] text-[#CCC]">or build from scratch</span>
            <div className="flex-1 h-px bg-[#E6E6E6]" />
          </div>
        </div>
      )}

      <Overline>Step 01</Overline>
      <StepTitle>How will the system be installed?</StepTitle>
      <StepSub>Choose the mounting method that suits your ceiling type and design intent.</StepSub>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8">
        {opts.map(o => {
          const sel = config.mountingType === o.id;
          return (
            <button key={o.id} onClick={() => setConfig(p => ({ ...p, mountingType: o.id, mountingFilter: o.f }))}
              className={`cfg-card-hover text-left rounded-xl overflow-hidden transition-colors duration-200 ${sel ? 'border-2 border-[#1A1A1A] shadow-[0_12px_40px_rgba(0,0,0,0.08)]' : 'border border-[#E6E6E6] hover:border-[#1A1A1A]/20'}`}
              data-testid={`mounting-${o.id}`}>
              <div className={`h-40 ${mountImages ? '' : 'bg-gradient-to-br from-white to-[#F5F5F5]'} flex items-center justify-center ${mountImages ? 'p-0' : 'px-8'} overflow-hidden`}>
                {mountImages && mountImages[o.id] ? (
                  <img src={mountImages[o.id]} alt={o.t} className="w-full h-full object-cover" />
                ) : (
                  <MountingSVG id={o.id} active={sel} />
                )}
              </div>
              <div className="p-6">
                <div className="flex items-center gap-2 mb-2">
                  <h3 className="text-base font-bold tracking-tight text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>{o.t}</h3>
                  {sel && <div className="w-5 h-5 bg-[#1A1A1A] text-white rounded-sm flex items-center justify-center"><Check className="w-3 h-3" /></div>}
                </div>
                <p className="text-xs text-[#737373] leading-relaxed" style={{ fontFamily: "'Inter', sans-serif" }}>{o.d}</p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

/* ═══ STEP 2: DIMENSIONS + CEILING PLAN UPLOAD ═══ */
function DimensionsStep({ config, setConfig, askAI, aiLoading }) {
  const [scanning, setScanning] = useState(false);
  const [planPreview, setPlanPreview] = useState(null);
  const [aiResult, setAiResult] = useState(null);
  const fileRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const isCurved = config.family?.toUpperCase() === 'CURVED MAGNETO';

  const straightLayouts = [
    { id: 'linear', dims: ['length'] },
    { id: 'l-shape', dims: ['arm1', 'arm2'] },
    { id: 'u-shape', dims: ['arm1', 'arm2', 'arm3'] },
    { id: 'rectangle', dims: ['length', 'width'] },
  ];

  const curvedLayouts = [
    { id: 'full-circle', dims: ['diameter'] },
    { id: 'half-circle', dims: ['diameter'] },
    { id: 'quarter-circle', dims: ['diameter'] },
    { id: 'custom-arc', dims: ['diameter', 'arc_angle'] },
  ];

  const layouts = isCurved ? curvedLayouts : straightLayouts;
  const cur = layouts.find(l => l.id === config.layout) || layouts[0];
  const dimLabels = {
    length: 'Length (m)', width: 'Width (m)',
    arm1: 'Arm 1 (m)', arm2: 'Arm 2 (m)', arm3: 'Arm 3 (m)',
    diameter: 'Diameter (mm)', arc_angle: 'Arc Angle (°)',
  };

  const tl = config.tracks.reduce((s, t) => { const m = (t.name || '').match(/(\d+(?:\.\d+)?)\s*M/i); return s + (m ? parseFloat(m[1]) : 0); }, 0);

  const handleFile = async (file) => {
    if (!file || !file.type.startsWith('image/')) { toast.error('Please upload an image file'); return; }
    const reader = new FileReader();
    reader.onload = async (e) => {
      const dataUrl = e.target.result;
      setPlanPreview(dataUrl);
      setScanning(true);
      setAiResult(null);
      try {
        const base64 = dataUrl.split(',')[1];
        const res = await fetch(`${API}/api/systems/analyze-ceiling-plan`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ image_base64: base64 })
        });
        const data = await res.json();
        setAiResult(data);
        if (data.layout && data.dimensions) {
          setConfig(p => ({ ...p, layout: data.layout, dimensions: { ...p.dimensions, ...data.dimensions } }));
          toast.success(`Detected: ${data.layout} layout (${data.confidence}% confidence)`);
        }
      } catch { toast.error('Analysis failed. Enter dimensions manually.'); }
      finally { setScanning(false); }
    };
    reader.readAsDataURL(file);
  };

  const handleDrop = (e) => { e.preventDefault(); setDragging(false); const f = e.dataTransfer?.files?.[0]; if (f) handleFile(f); };

  return (
    <div>
      <Overline>Step 02</Overline>
      <StepTitle>Layout Shape & Dimensions</StepTitle>
      <StepSub>Define your track layout manually or upload a ceiling plan for AI analysis.</StepSub>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
        {/* LEFT: Manual input */}
        <div>
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>Shape</p>
          <div className="grid grid-cols-4 gap-3 mb-8">
            {layouts.map(l => (
              <button key={l.id} onClick={() => setConfig(p => ({ ...p, layout: l.id }))}
                className={`cfg-card-hover flex flex-col items-center gap-2 p-4 rounded-lg border transition-colors duration-200 ${config.layout === l.id ? 'border-[#1A1A1A] bg-[#F5F5F5]/50 shadow-sm' : 'border-[#E6E6E6] hover:border-[#1A1A1A]/30'}`}
                data-testid={`layout-${l.id}`}>
                <div className="w-14 h-7"><LayoutIcon id={l.id} active={config.layout === l.id} /></div>
                <span className="text-[11px] font-semibold capitalize" style={{ fontFamily: "'Satoshi', sans-serif" }}>{l.id.replace('-', ' ')}</span>
              </button>
            ))}
          </div>

          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>Measurements</p>
          <div className="grid grid-cols-2 gap-4 mb-8">
            {cur.dims.map(dim => (
              <div key={dim}>
                <label className="text-xs text-[#737373] mb-1.5 block" style={{ fontFamily: "'Inter', sans-serif" }}>{dimLabels[dim]}</label>
                <Input type="number" min="0.5" max="30" step="0.1"
                  value={config.dimensions[dim] || ''}
                  onChange={e => setConfig(p => ({ ...p, dimensions: { ...p.dimensions, [dim]: parseFloat(e.target.value) || 0 } }))}
                  className="h-11 font-mono text-base rounded-lg border-[#E6E6E6] focus:border-[#1A1A1A] focus:ring-0" data-testid={`dim-${dim}`} />
              </div>
            ))}
          </div>

          {/* Auto tracks */}
          <div className="border border-[#E6E6E6] rounded-xl p-5 bg-gradient-to-br from-white to-[#F5F5F5]/50">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>Auto-Calculated Tracks</p>
              <Badge className="bg-[#C4A265]/10 text-[#C4A265] border-0 font-mono text-xs">{tl.toFixed(1)}m</Badge>
            </div>
            <div className="flex flex-wrap gap-2">
              {config.tracks.map((t, i) => (
                <div key={t.config_id || i} className="border border-[#E6E6E6] bg-white rounded-lg px-3 py-2 text-xs">
                  <span className="font-bold text-[#1A1A1A]">{t.base_code}</span>
                  <span className="text-[#737373] ml-1">{config.mountingType}</span>
                </div>
              ))}
              {config._autoJoiners > 0 && (
                <div className="border border-dashed border-[#C4A265]/40 bg-[#C4A265]/5 rounded-lg px-3 py-2 text-xs text-[#C4A265]">
                  +{config._autoJoiners} joiner{config._autoJoiners > 1 ? 's' : ''}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* RIGHT: Ceiling plan upload */}
        <div>
          <div className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>
            Upload Ceiling Plan
            <Badge variant="outline" className="ml-2 text-[9px] font-normal border-[#C4A265] text-[#C4A265]">AI Powered</Badge>
          </div>

          <div
            className={`cfg-upload-zone rounded-xl aspect-[4/3] flex flex-col items-center justify-center relative overflow-hidden cursor-pointer ${dragging ? 'dragging' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileRef.current?.click()}
            data-testid="upload-plan-dropzone"
          >
            <input ref={fileRef} type="file" accept="image/*" className="hidden"
              onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); }} />

            {planPreview ? (
              <>
                <img src={planPreview} alt="Ceiling plan" className="absolute inset-0 w-full h-full object-contain p-4" />
                {scanning && (
                  <div className="cfg-scan-overlay rounded-xl flex flex-col items-center justify-center z-10">
                    <div className="cfg-scan-line z-20" />
                    <Sparkles className="w-6 h-6 text-[#C4A265] mb-3 animate-pulse" />
                    <p className="text-sm font-semibold text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>Analyzing layout...</p>
                    <p className="text-xs text-[#737373] mt-1">AI is scanning your ceiling plan</p>
                  </div>
                )}
                {aiResult && !scanning && (
                  <div className="absolute bottom-3 left-3 right-3 bg-white/95 backdrop-blur-sm border border-[#E6E6E6] rounded-lg p-3 z-10 shadow-lg">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs font-bold text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>
                          Detected: <span className="capitalize">{aiResult.layout}</span> layout
                        </p>
                        <p className="text-[10px] text-[#737373] mt-0.5">{aiResult.description?.substring(0, 80)}</p>
                      </div>
                      <Badge className="bg-[#C4A265]/10 text-[#C4A265] border-0 text-xs font-mono">{aiResult.confidence}%</Badge>
                    </div>
                    {aiResult.suggestion && <p className="text-[10px] text-[#C4A265] mt-1.5">{aiResult.suggestion?.substring(0, 100)}</p>}
                  </div>
                )}
              </>
            ) : (
              <>
                <div className="w-16 h-16 rounded-full bg-[#F5F5F5] flex items-center justify-center mb-4">
                  <Upload className="w-6 h-6 text-[#BBB]" />
                </div>
                <p className="text-sm font-semibold text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>Drop ceiling plan here</p>
                <p className="text-xs text-[#737373]">or click to browse — JPG, PNG, PDF</p>
                <p className="text-[10px] text-[#C4A265] mt-3 flex items-center gap-1"><Sparkles className="w-3 h-3" /> AI will detect layout shape & dimensions</p>
              </>
            )}
          </div>

          {planPreview && !scanning && (
            <Button variant="ghost" size="sm" className="mt-2 text-xs text-[#737373]" onClick={() => { setPlanPreview(null); setAiResult(null); }}>
              <X className="w-3.5 h-3.5 mr-1" /> Remove plan
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}

/* ═══ STEP 4: FIXTURES ═══ */
function FixturesStep({ config, allFixtures, addFixture, removeItem, askAI, aiLoading }) {
  const [search, setSearch] = useState('');
  const [pwFilter, setPwFilter] = useState('all');
  const [catFilter, setCatFilter] = useState('all');
  const powers = [...new Set(allFixtures.map(f => f.specs?.power).filter(Boolean))].sort();

  // Categorize fixtures by luminaire type
  const categorize = (f) => {
    // Use sub_category from specs if available
    const subCat = (f.specs?.sub_category || '').toLowerCase();
    if (subCat && subCat !== 'other') return subCat.replace(/\s+/g, '-');
    const n = (f.name || '').toUpperCase();
    const dim = (f.specs?.dimension || '').toUpperCase();
    if (/LINEAR|L\d+XW\d+/i.test(n)) return 'linear';
    if (/[ØO]\d+[Xx]\d+/i.test(n) || /Ø\d+/i.test(dim)) return 'spotlight';
    if (/WALL|WASHER/i.test(n)) return 'wall-washer';
    if (/PENDANT|HANG/i.test(n)) return 'pendant';
    if (/FLOOD/i.test(n)) return 'floodlight';
    return 'spotlight'; // default
  };

  const selectedTypes = config._luminaireTypes || [];
  const filtered = allFixtures.filter(f => {
    const ms = !search || (f.name || '').toLowerCase().includes(search.toLowerCase()) || (f.base_code || '').toLowerCase().includes(search.toLowerCase());
    const mp = pwFilter === 'all' || f.specs?.power === pwFilter;
    const mc = catFilter === 'all' || categorize(f) === catFilter;
    // If user selected luminaire types, also filter by those
    const mt = selectedTypes.length === 0 || selectedTypes.includes(categorize(f));
    return ms && mp && mc && mt;
  });
  const tl = config.metadata.total_length;
  const sug = suggestFixtureCount(tl);

  const catCounts = {};
  allFixtures.forEach(f => { const c = categorize(f); catCounts[c] = (catCounts[c] || 0) + 1; });
  const catLabels = { spotlight: 'Spots', linear: 'Linear', 'wall-washer': 'Wall Wash', pendant: 'Pendant', floodlight: 'Flood', 'magnetic-inset': 'Magnetic Inset', 'mounting-hardware': 'Mounting Hardware', 'magnetic-spot-light': 'Spot Lights', 'magnetic-liner-light': 'Linear Lights', 'magnetic-linear-light': 'Linear Lights', 'magnetic-pendant-light': 'Pendants', 'magnetic-linear-spot': 'Linear Spots', 'magnetic-wall-washer': 'Wall Washers' };

  const isOmnia = config.family?.toUpperCase() === 'OMNIA';
  const isCurved = config.family?.toUpperCase() === 'CURVED MAGNETO';
  const OMNIA_FIXTURE_CONTEXT = {
    'all': '/images/systems/omnia/application/omniaaa-19.jpg',
    'magnetic-spot-light': '/images/systems/omnia/application/omniaaa-03.jpg',
    'magnetic-pendant-light': '/images/systems/omnia/application/omniaaa-13.jpg',
    'magnetic-linear-light': '/images/systems/omnia/application/omniaaa-29.jpg',
  };
  const CURVED_FIXTURE_CONTEXT = {
    'all': '/images/systems/curved-magneto/application/page3_img2.jpg',
    'magnetic-spot-light': '/images/systems/curved-magneto/application/page4_img3.jpg',
    'magnetic-pendant-light': '/images/systems/curved-magneto/application/page3_img4.jpg',
    'magnetic-linear-light': '/images/systems/curved-magneto/application/page4_img4.jpg',
    'magnetic-wall-washer': '/images/systems/curved-magneto/application/page2_img2.jpg',
  };
  const fixtureContext = isOmnia ? OMNIA_FIXTURE_CONTEXT : isCurved ? CURVED_FIXTURE_CONTEXT : null;

  return (
    <div>
      {/* OMNIA context image banner */}
      {isOmnia && (
        <div className="relative overflow-hidden rounded-xl mb-8 h-36">
          <img
            src={OMNIA_FIXTURE_CONTEXT[catFilter] || OMNIA_FIXTURE_CONTEXT['all']}
            alt="Application reference"
            className="w-full h-full object-cover transition-all duration-500"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-black/60 via-black/20 to-transparent" />
          <div className="absolute bottom-4 left-6">
            <p className="text-white text-sm font-medium">
              {catFilter === 'all' ? 'OMNIA — Full System' : catLabels[catFilter] || catFilter}
            </p>
            <p className="text-white/60 text-xs mt-0.5">Select fixtures to add to your configuration</p>
          </div>
        </div>
      )}
      <Overline>Step 04</Overline>
      <StepTitle>Select Light Modules</StepTitle>
      <StepSub>Choose fixtures to place on your track system.{selectedTypes.length > 0 && ` Filtered by: ${selectedTypes.map(t => catLabels[t] || t).join(', ')}.`}</StepSub>

      {tl > 0 && (
        <div className="mb-8 border border-[#C4A265]/20 bg-[#C4A265]/5 p-5 rounded-xl flex items-start gap-4">
          <Lightbulb className="w-5 h-5 text-[#C4A265] flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="text-sm text-[#1A1A1A]" style={{ fontFamily: "'Inter', sans-serif" }}>
              For <strong>{tl.toFixed(1)}m</strong> of track, we recommend <strong>{sug.min}–{sug.max} {sug.label}</strong> for balanced illumination.
            </p>
            <Button variant="ghost" size="sm" className="text-[10px] text-[#C4A265] mt-1 -ml-2 h-6 px-2 gap-1 hover:bg-[#C4A265]/10" disabled={aiLoading}
              onClick={() => askAI(
                `I have ${tl.toFixed(1)}m ${config.layout} track (${config.mountingType} mount). Currently ${config.fixtures.length} fixtures totalling ${config.metadata.total_wattage.toFixed(0)}W. Recommend the best combination of luminaires from available products to achieve balanced, professional illumination. Return structured product recommendations with SKU codes.`,
                `Family: ${config.family}, Available: ${allFixtures.slice(0, 10).map(f => `${f.base_code} (${f.specs?.power || ''} ${f.specs?.lumen_output || ''})`).join(', ')}`,
                true
              )}>
              <Sparkles className="w-3 h-3" /> {aiLoading ? 'Recommending...' : 'AI Recommend & Auto-Add'}
            </Button>
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-3 mb-6">
        <div className="relative flex-1 max-w-sm">
          <input type="text" placeholder="Search by name or SKU..." value={search} onChange={e => setSearch(e.target.value)}
            className="w-full h-10 pl-4 pr-4 border border-[#E6E6E6] rounded-lg text-sm focus:outline-none focus:border-[#1A1A1A] transition-colors duration-200"
            style={{ fontFamily: "'Inter', sans-serif" }} data-testid="fixture-search-input" />
        </div>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant={catFilter === 'all' ? 'default' : 'outline'} className={`cursor-pointer text-[10px] rounded-full ${catFilter === 'all' ? 'bg-[#1A1A1A]' : 'border-[#E6E6E6] hover:border-[#1A1A1A]'}`} onClick={() => setCatFilter('all')} data-testid="cat-filter-all">All Types</Badge>
          {Object.entries(catCounts).map(([cat, count]) => (
            <Badge key={cat} variant={catFilter === cat ? 'default' : 'outline'} className={`cursor-pointer text-[10px] rounded-full ${catFilter === cat ? 'bg-[#C4A265]' : 'border-[#E6E6E6] hover:border-[#C4A265]'}`} onClick={() => setCatFilter(cat)} data-testid={`cat-filter-${cat}`}>{catLabels[cat] || cat} ({count})</Badge>
          ))}
        </div>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant={pwFilter === 'all' ? 'default' : 'outline'} className={`cursor-pointer text-[10px] rounded-full ${pwFilter === 'all' ? 'bg-[#1A1A1A]' : 'border-[#E6E6E6] hover:border-[#1A1A1A]'}`} onClick={() => setPwFilter('all')}>All Power</Badge>
          {powers.map(pw => (
            <Badge key={pw} variant={pwFilter === pw ? 'default' : 'outline'} className={`cursor-pointer text-[10px] rounded-full ${pwFilter === pw ? 'bg-[#1A1A1A]' : 'border-[#E6E6E6] hover:border-[#1A1A1A]'}`} onClick={() => setPwFilter(pw)}>{pw}</Badge>
          ))}
        </div>
        <span className="text-xs text-[#737373] ml-auto">{filtered.length} of {allFixtures.length}</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {filtered.slice(0, 48).map(f => {
          const inConfig = config.fixtures.filter(cf => cf.base_code === f.base_code).length;
          return (
          <div key={f.product_id} className={`cfg-card-hover border rounded-xl overflow-hidden hover:border-[#1A1A1A]/20 relative ${inConfig > 0 ? 'border-[#C4A265] ring-1 ring-[#C4A265]/20' : 'border-[#E6E6E6]'}`} data-testid={`fixture-card-${f.base_code}`}>
            {inConfig > 0 && (
              <div className="absolute top-2 right-2 z-10 bg-[#C4A265] text-white text-[9px] font-bold rounded-full w-5 h-5 flex items-center justify-center shadow" data-testid={`fixture-count-${f.base_code}`}>{inConfig}</div>
            )}
            <div className="h-32 bg-gradient-to-br from-white to-[#F5F5F5] flex items-center justify-center p-4 overflow-hidden">
              {f.image ? <img src={f.image} alt="" className="cfg-img-zoom max-w-full max-h-full object-contain" /> : <Zap className="w-8 h-8 text-[#E6E6E6]" />}
            </div>
            <div className="p-4">
              <p className="text-xs font-semibold text-[#1A1A1A] truncate mb-0.5" style={{ fontFamily: "'Satoshi', sans-serif" }}>{f.name}</p>
              <p className="text-[10px] text-[#737373] font-mono mb-1">{f.base_code}</p>
              <div className="flex items-center gap-1.5 mb-3">
                {f.specs?.power && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[10px] font-mono">{f.specs.power}</Badge>}
                {f.specs?.lumen_output && <Badge className="bg-[#FFC940]/10 text-[#C4A265] border-0 text-[10px] font-mono">{f.specs.lumen_output}</Badge>}
              </div>
              <div className="flex items-center justify-between">
                <Button size="sm" className="h-7 text-[10px] px-3 rounded-md bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90" onClick={() => addFixture(f)} data-testid="add-fixture-btn">
                  {inConfig > 0 ? `Add +1` : 'Add'}
                </Button>
              </div>
            </div>
          </div>
          );
        })}
      </div>
      {filtered.length > 48 && <p className="text-center text-xs text-[#737373] mt-5">Showing 48 of {filtered.length}. Refine with search.</p>}

      {config.fixtures.length > 0 && (
        <div className="mt-8 pt-6 border-t border-[#E6E6E6]">
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-3" style={{ fontFamily: "'Satoshi', sans-serif" }}>
            Added ({config.fixtures.length}) &middot; {config.metadata.total_wattage.toFixed(0)}W
          </p>
          <div className="flex flex-wrap gap-2">
            {config.fixtures.map(f => (
              <div key={f.config_id} className="flex items-center gap-2 border border-[#E6E6E6] bg-white rounded-lg px-3 py-2 text-xs">
                <span className="font-bold text-[#1A1A1A]">{f.base_code}</span>
                <span className="text-[#737373]">{f.specs?.power}</span>
                <button onClick={() => removeItem('fixtures', f.config_id)} className="text-[#CCC] hover:text-red-500 transition-colors">&times;</button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

/* ═══ STEP 5: FINISH ═══ */
function FinishStep({ config, setConfig }) {
  const fins = [
    { id: 'black', label: 'Black With Sand', color: '#1A1A1A', desc: 'Matte black with sand texture. Blends into dark ceilings for a stealth look.' },
    { id: 'white', label: 'White With Sand', color: '#F5F5F0', desc: 'Warm white with sand texture. Clean, airy aesthetic for light interiors.' },
  ];
  return (
    <div>
      <Overline>Step 05</Overline>
      <StepTitle>Body Finish</StepTitle>
      <StepSub>Select the finish for your track and fixture bodies.</StepSub>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-2xl">
        {fins.map(f => {
          const sel = config.bodyFinish === f.id;
          return (
            <button key={f.id} onClick={() => setConfig(p => ({ ...p, bodyFinish: f.id }))}
              className={`cfg-card-hover text-left rounded-xl overflow-hidden transition-colors duration-200 ${sel ? 'border-2 border-[#1A1A1A] shadow-[0_12px_40px_rgba(0,0,0,0.08)]' : 'border border-[#E6E6E6]'}`}
              data-testid={`finish-${f.id}`}>
              <div className="h-36 flex items-center justify-center" style={{ backgroundColor: f.color }}>
                {sel && <div className={`w-10 h-10 rounded-full flex items-center justify-center ${f.id === 'black' ? 'bg-white/15' : 'bg-black/8'}`}><Check className={`w-5 h-5 ${f.id === 'black' ? 'text-white' : 'text-[#1A1A1A]'}`} /></div>}
              </div>
              <div className="p-6">
                <h3 className="text-base font-bold text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>{f.label}</h3>
                <p className="text-xs text-[#737373] leading-relaxed">{f.desc}</p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

/* ═══ STEP 6: POWER ═══ */
function PowerStep({ config, setConfig, allDrivers, removeItem }) {
  const tw = config.metadata.total_wattage;
  const { recommended, warning } = recommendDriver(tw, allDrivers);
  const protocols = [
    { id: 'dali', label: 'DALI', desc: 'Digital addressable, individually controllable. Industry standard.' },
    { id: 'on-off', label: 'On/Off', desc: 'Simple switching. No dimming, budget-friendly.' },
  ];
  const getCap = d => { const m = (d.specs?.power || d.name || '').match(/(\d+)\s*W/i); return m ? parseInt(m[1]) : 0; };

  return (
    <div>
      <Overline>Step 06</Overline>
      <StepTitle>Power Supply & Control</StepTitle>
      <StepSub>System auto-recommends the right driver. Select your dimming protocol.</StepSub>

      {/* Wattage gauge */}
      <div className="border border-[#E6E6E6] rounded-xl p-6 mb-8 max-w-xl shadow-[0_4px_24px_rgba(0,0,0,0.04)]">
        <div className="grid grid-cols-3 gap-6 mb-4">
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Fixture Load</p><p className="text-2xl font-bold font-mono text-[#1A1A1A]">{tw.toFixed(0)}W</p></div>
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Safe Capacity</p><p className="text-2xl font-bold font-mono text-[#C4A265]">{(tw * 1.3).toFixed(0)}W</p></div>
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Recommended</p><p className="text-lg font-bold text-[#1A1A1A]">{recommended?.label || '—'}</p></div>
        </div>
        <div className="cfg-gauge-track"><div className="cfg-gauge-fill" style={{ width: `${Math.min(100, recommended ? (tw / recommended.capacity) * 100 : 0)}%` }} /></div>
        <p className="text-[10px] text-[#737373] mt-2">Load vs. recommended driver capacity</p>
        {warning && <p className="text-xs text-red-500 mt-2">{warning}</p>}
      </div>

      {/* Protocol */}
      <div className="mb-8">
        <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>Control Protocol</p>
        <div className="grid grid-cols-2 gap-4 max-w-md">
          {protocols.map(p => (
            <button key={p.id} onClick={() => setConfig(pr => ({ ...pr, dimmingProtocol: p.id }))}
              className={`text-left border rounded-xl p-5 transition-colors duration-200 cfg-card-hover ${config.dimmingProtocol === p.id ? 'border-[#1A1A1A] bg-[#F5F5F5]/50' : 'border-[#E6E6E6] hover:border-[#1A1A1A]/30'}`}
              data-testid={`protocol-${p.id}`}>
              <h4 className="text-sm font-bold mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>{p.label}</h4>
              <p className="text-xs text-[#737373]">{p.desc}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Drivers */}
      <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>Available Drivers</p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {allDrivers.map(d => {
          const cap = getCap(d);
          const isRec = d.base_code === recommended?.sku;
          const isAct = config.drivers.some(x => x.base_code === d.base_code);
          const under = tw > 0 && cap > 0 && cap < tw;
          const headroom = tw > 0 && cap > 0 ? ((cap - tw) / tw * 100).toFixed(0) : null;
          return (
            <div key={d.product_id}
              className={`cfg-card-hover border rounded-xl p-5 transition-colors duration-200 ${isRec ? 'border-2 border-[#1A1A1A] shadow-[0_12px_40px_rgba(0,0,0,0.06)]' : isAct ? 'border-[#1A1A1A]/40 bg-[#F5F5F5]/30' : under ? 'border-red-200 bg-red-50/20' : 'border-[#E6E6E6]'}`}
              data-testid={`driver-option-${d.base_code}`}>
              {isRec && <Badge className="mb-3 bg-[#C4A265] text-white border-0 text-[10px] font-bold">Recommended</Badge>}
              <p className="text-sm font-semibold text-[#1A1A1A] mb-0.5" style={{ fontFamily: "'Satoshi', sans-serif" }}>{d.name}</p>
              <p className="text-xs text-[#737373] font-mono mb-3">{d.base_code}</p>
              {/* Mini gauge */}
              <div className="cfg-gauge-track mb-2"><div className="cfg-gauge-fill" style={{ width: `${Math.min(100, cap > 0 ? (tw / cap) * 100 : 0)}%` }} /></div>
              <div className="flex flex-wrap gap-1.5 mb-3">
                {d.specs?.power && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[10px] font-mono">{d.specs.power}</Badge>}
                {headroom && !under && <Badge variant="outline" className="text-[10px] text-green-700 border-green-200">{headroom}%</Badge>}
                {under && <Badge variant="outline" className="text-[10px] text-red-500 border-red-200">Underpowered</Badge>}
              </div>
              {isAct ? (
                <Button size="sm" variant="outline" className="w-full h-8 text-xs text-red-500 border-red-200 rounded-md" onClick={() => { const it = config.drivers.find(x => x.base_code === d.base_code); if (it) removeItem('drivers', it.config_id); }}>Remove</Button>
              ) : (
                <Button size="sm" className="w-full h-8 text-xs rounded-md bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90" onClick={() => setConfig(p => ({ ...p, drivers: [{ ...d, quantity: 1, config_id: `dr-${Date.now()}` }] }))} disabled={under} data-testid="add-driver-btn">
                  {isRec ? 'Use Recommended' : 'Select'}
                </Button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

/* ═══ STEP 8: SUMMARY (Fixed BOM) ═══ */
function SummaryStep({ config, updateQty, removeItem }) {
  const allSug = [...config.connectors, ...config.accessories];

  // Group & aggregate BOM items by base_code
  function buildBOM(key) {
    const raw = config[key] || [];
    const grouped = {};
    raw.forEach(it => {
      const sku = it.base_code;
      if (!grouped[sku]) {
        // Pick the cleanest name (not .PAB/.PAW)
        const cleanName = (it.name && !it.name.endsWith('.PAB') && !it.name.endsWith('.PAW'))
          ? it.name : it.reason ? `${sku} — ${it.reason}` : sku;
        grouped[sku] = { base_code: sku, name: cleanName, quantity: 0, specs: it.specs, reason: it.reason };
      } else {
        // Update name if current entry has a better one
        if (it.name && !it.name.endsWith('.PAB') && !it.name.endsWith('.PAW') && grouped[sku].name === sku) {
          grouped[sku].name = it.name;
        }
      }
      grouped[sku].quantity += (it.quantity || 1);
    });
    return Object.values(grouped);
  }

  const sections = [
    { key: 'tracks', label: 'Track System', items: buildBOM('tracks') },
    { key: 'fixtures', label: 'Light Modules', items: buildBOM('fixtures') },
    { key: 'drivers', label: 'Power Supplies', items: buildBOM('drivers') },
    { key: 'connectors', label: 'Connectors', items: buildBOM('connectors') },
    { key: 'accessories', label: 'Accessories', items: buildBOM('accessories') },
  ].filter(s => s.items.length > 0);

  const totalItems = sections.reduce((s, sec) => s + sec.items.reduce((a, i) => a + i.quantity, 0), 0);
  const totalSKUs = sections.reduce((s, sec) => s + sec.items.length, 0);

  return (
    <div>
      <Overline>Step 08</Overline>
      <StepTitle>Bill of Materials</StepTitle>
      <StepSub>Review auto-generated accessories and the complete specification.</StepSub>

      {/* Config summary cards */}
      <div className="border border-[#E6E6E6] rounded-xl p-6 mb-8 shadow-[0_4px_24px_rgba(0,0,0,0.04)]">
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-6">
          {[
            ['Mounting', config.mountingType],
            ['Layout', config.layout],
            ['Finish', config.bodyFinish],
            ['Total Power', `${config.metadata.total_wattage.toFixed(0)}W`],
            ['Total Track', `${config.metadata.total_length.toFixed(1)}m`],
          ].map(([l, v]) => (
            <div key={l}><p className="text-[10px] uppercase tracking-wider text-[#737373]">{l}</p><p className="text-sm font-bold capitalize text-[#1A1A1A] font-mono">{v || '—'}</p></div>
          ))}
        </div>
      </div>

      {/* Auto-suggested accessories */}
      <div className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4" style={{ fontFamily: "'Satoshi', sans-serif" }}>
        Auto-Suggested Accessories
        <Badge className="ml-2 bg-[#C4A265]/10 text-[#C4A265] border-0 text-[9px]">Smart Logic</Badge>
      </div>
      {allSug.length > 0 ? (
        <div className="space-y-2 mb-10">
          {allSug.map(it => {
            const cleanN = (it.name && !it.name.endsWith('.PAB') && !it.name.endsWith('.PAW')) ? it.name : it.base_code;
            return (
              <div key={it.config_id} className="flex items-center gap-4 border border-[#E6E6E6] rounded-xl p-4 bg-gradient-to-r from-white to-[#F5F5F5]/30 cfg-card-hover">
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>{cleanN}</p>
                  <p className="text-[10px] text-[#737373] font-mono">{it.base_code}</p>
                  {it.reason && <p className="text-[11px] text-[#C4A265] mt-1 flex items-center gap-1"><Lightbulb className="w-3 h-3" />{it.reason}</p>}
                </div>
                <Input type="number" min="0" value={it.quantity || 1}
                  onChange={e => { const k = config.connectors.find(c => c.config_id === it.config_id) ? 'connectors' : 'accessories'; updateQty(k, it.config_id, parseInt(e.target.value) || 0); }}
                  className="w-16 h-9 text-xs text-center font-mono rounded-lg border-[#E6E6E6]" />
                <button onClick={() => { const k = config.connectors.find(c => c.config_id === it.config_id) ? 'connectors' : 'accessories'; removeItem(k, it.config_id); }}
                  className="text-[#CCC] hover:text-red-500 transition-colors"><X className="w-4 h-4" /></button>
              </div>
            );
          })}
        </div>
      ) : <p className="text-sm text-[#737373] mb-10">No accessories needed for this configuration.</p>}

      {/* Complete BOM Table */}
      <div className="flex items-center justify-between mb-4">
        <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A]" style={{ fontFamily: "'Satoshi', sans-serif" }}>Complete Bill of Materials</p>
        <div className="flex items-center gap-3 text-[10px] text-[#737373]">
          <span><strong className="text-[#1A1A1A] font-mono">{totalSKUs}</strong> unique SKUs</span>
          <span><strong className="text-[#1A1A1A] font-mono">{totalItems}</strong> total items</span>
        </div>
      </div>

      <div className="border border-[#E6E6E6] rounded-xl overflow-hidden" data-testid="bom-table">
        <div className="grid grid-cols-[90px_1fr_80px_60px] bg-[#F5F5F5] px-5 py-2.5 border-b border-[#E6E6E6]">
          <span className="text-[10px] uppercase tracking-wider text-[#737373] font-bold">SKU</span>
          <span className="text-[10px] uppercase tracking-wider text-[#737373] font-bold">Description</span>
          <span className="text-[10px] uppercase tracking-wider text-[#737373] font-bold">Specs</span>
          <span className="text-[10px] uppercase tracking-wider text-[#737373] font-bold text-right">Qty</span>
        </div>
        {sections.map(sec => (
          <div key={sec.key}>
            <div className="px-5 py-2 bg-[#FAFAFA] border-b border-[#E6E6E6] flex items-center justify-between">
              <span className="text-[10px] uppercase tracking-wider text-[#C4A265] font-bold">{sec.label}</span>
              <span className="text-[9px] text-[#737373]">{sec.items.length} items</span>
            </div>
            {sec.items.map((it, idx) => (
              <div key={`${it.base_code}-${idx}`} className="grid grid-cols-[90px_1fr_80px_60px] px-5 py-3 border-b border-[#F0F0F0] text-sm cfg-bom-row items-center">
                <span className="font-mono text-xs text-[#737373] font-bold">{it.base_code}</span>
                <span className="text-[#1A1A1A] truncate pr-4 text-xs">{it.name?.substring(0, 55)}</span>
                <span className="text-[10px] text-[#737373] font-mono">{it.specs?.power || ''}</span>
                <span className="font-mono text-xs text-[#1A1A1A] font-bold text-right">x{it.quantity}</span>
              </div>
            ))}
          </div>
        ))}
        {/* Totals row */}
        <div className="grid grid-cols-[90px_1fr_80px_60px] px-5 py-3 bg-[#1A1A1A] text-white items-center">
          <span className="text-[10px] uppercase tracking-wider font-bold">Total</span>
          <span className="text-xs">{config.metadata.total_length.toFixed(1)}m track, {config.fixtures.length} fixtures, {config.dimmingProtocol?.toUpperCase() || 'DALI'} control</span>
          <span className="text-[10px] font-mono font-bold text-[#C4A265]">{config.metadata.total_wattage.toFixed(0)}W</span>
          <span className="font-mono text-xs font-bold text-right">{totalItems} pcs</span>
        </div>
      </div>
    </div>
  );
}

/* ═══ STEP 9: EXPORT ═══ */
function ExportStep({ config, familyData, canvasSnapshot }) {
  const [pdfLoading, setPdfLoading] = React.useState(false);

  const handleExportPDF = async () => {
    setPdfLoading(true);
    try {
      const payload = { ...config };
      if (canvasSnapshot) {
        payload.canvas_image = canvasSnapshot;
      }
      const res = await fetch(`${API}/api/systems/export-pdf`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error('PDF generation failed');
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `LUMIBRIGHT_${config.family || 'System'}_Spec.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success('PDF downloaded');
    } catch (err) {
      console.error('PDF export error:', err);
      toast.error('Failed to generate PDF. Please try again.');
    } finally {
      setPdfLoading(false);
    }
  };

  return (
    <div data-testid="review-step">
      <Overline>Step 09</Overline>
      <StepTitle>Export & Share</StepTitle>
      <StepSub>Download your specification or share it with your team.</StepSub>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-5 max-w-3xl">
        <Button onClick={handleExportPDF} disabled={pdfLoading}
          data-testid="export-pdf-button"
          className="h-16 flex-col gap-1.5 text-[10px] uppercase tracking-[0.14em] font-bold rounded-xl bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 shadow-[0_4px_24px_rgba(0,0,0,0.12)]"
          style={{ fontFamily: "'Satoshi', sans-serif" }}>
          {pdfLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <FileText className="w-5 h-5" />}
          {pdfLoading ? 'Generating...' : 'Export PDF'}
        </Button>
        {[
          { icon: Download, label: 'Export CSV', action: () => { downloadCSV(config, familyData); toast.success('CSV downloaded'); } },
          { icon: FileText, label: 'Spec Sheet', action: () => { generateSpecSheet(config, familyData); toast.success('Downloaded'); } },
          { icon: Copy, label: 'Copy BOM', action: () => { copyToClipboard(config, familyData); toast.success('Copied!'); } },
        ].map(b => (
          <Button key={b.label} onClick={b.action}
            className="h-16 flex-col gap-1.5 text-[10px] uppercase tracking-[0.14em] font-bold rounded-xl border border-[#E6E6E6] bg-white text-[#1A1A1A] hover:border-[#1A1A1A] hover:shadow-sm"
            variant="outline"
            style={{ fontFamily: "'Satoshi', sans-serif" }}>
            <b.icon className="w-5 h-5" /> {b.label}
          </Button>
        ))}
      </div>
    </div>
  );
}
