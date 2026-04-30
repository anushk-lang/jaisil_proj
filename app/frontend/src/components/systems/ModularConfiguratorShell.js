/**
 * Modular System Configurator Shell
 * Different logic from magnetic configurator:
 * - No track system (uses cables, canopies, direct mount)
 * - Canopy/Driver as first selection (not mounting type)
 * - Family-specific flows for BRAID, BISTRO, ELEMENT, MODULAR-EVO
 */
import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Input } from '@/components/ui/input';
import {
  ArrowLeft, ArrowRight, Check, Download, FileText,
  Copy, Share2, Link2, Loader2, Zap, Package,
  ChevronUp, ChevronDown, Sparkles, X, Search,
  Plus, Minus, Cable, Lightbulb, Settings2, Eye
} from 'lucide-react';
import { downloadCSV, generateSpecSheet, copyToClipboard } from '@/utils/bomExport';
import { recommendDriver } from '@/utils/configuratorLogic';
import { toast } from 'sonner';

const API = process.env.REACT_APP_BACKEND_URL;

const STEPS = [
  { id: 'start', title: 'Start', num: '01' },
  { id: 'luminaires', title: 'Luminaires', num: '02' },
  { id: 'infrastructure', title: 'Cables & Mounting', num: '03' },
  { id: 'finish', title: 'Finish & CCT', num: '04' },
  { id: 'power', title: 'Power Supply', num: '05' },
  { id: 'summary', title: 'Bill of Materials', num: '06' },
  { id: 'export', title: 'Export', num: '07' },
];

const FAMILY_CONTEXT = {
  BRAID: {
    accent: '#C4A265',
    tagline: 'Braided cable pendant system — modular luminaire heads on decorative cables.',
    mountLabel: 'Canopy Type',
    mountOptions: [
      { id: 'recessed-canopy', label: 'Recessed Canopy', desc: 'Canopy concealed within ceiling cavity. Minimal visual footprint.' },
      { id: 'surface-canopy', label: 'Surface Canopy', desc: 'Canopy mounted on ceiling surface. Quick retrofit installation.' },
      { id: 'fastener-canopy', label: 'Fastener Mount', desc: 'Direct fastener attachment. Maximum flexibility for irregular ceilings.' },
    ],
    heroImage: '/product-images/BRAID_p10.jpeg',
    fixtureLabel: 'Pendant Heads',
    infraLabel: 'Cables, Wires & Fasteners',
  },
  BISTRO: {
    accent: '#B87333',
    tagline: 'Copper & aluminum modular lighting — decorative modules for hospitality interiors.',
    mountLabel: 'Mounting Method',
    mountOptions: [
      { id: 'ceiling-direct', label: 'Ceiling Direct', desc: 'Modules mounted directly to ceiling with MEAN WELL driver.' },
      { id: 'cable-suspend', label: 'Cable Suspended', desc: 'Suspended via cables for adjustable drop height.' },
      { id: 'floor-standing', label: 'Floor Standing', desc: 'Floor-standing pole with luminaire modules.' },
    ],
    heroImage: '/product-images/BISTRO_p4.jpeg',
    fixtureLabel: 'Light Modules',
    infraLabel: 'Mounting & Accessories',
  },
  ELEMENT: {
    accent: '#4A90D9',
    tagline: 'Modular spotlight system — compact high-performance spotlights.',
    mountLabel: 'Installation Type',
    mountOptions: [
      { id: 'track-mounted', label: 'Track Mounted', desc: 'Spotlights mounted on modular track system.' },
      { id: 'ceiling-recessed', label: 'Ceiling Recessed', desc: 'Spotlights recessed into ceiling for clean lines.' },
      { id: 'surface-mounted', label: 'Surface Mounted', desc: 'Surface-mounted for exposed ceiling applications.' },
    ],
    heroImage: null,
    fixtureLabel: 'Spotlight Modules',
    infraLabel: 'Mounting Hardware',
  },
  'MODULAR-EVO': {
    accent: '#6B7280',
    tagline: 'Modular grid system — interchangeable panels for flexible architectural lighting.',
    mountLabel: 'Grid Type',
    mountOptions: [
      { id: 'ceiling-grid', label: 'Ceiling Grid', desc: 'Standard ceiling grid installation.' },
      { id: 'custom-frame', label: 'Custom Frame', desc: 'Custom frame for non-standard installations.' },
    ],
    heroImage: null,
    fixtureLabel: 'Grid Panels',
    infraLabel: 'Frames & Accessories',
  },
};

function Overline({ children, color }) {
  return <p className="text-xs font-bold tracking-[0.2em] uppercase mb-1" style={{ fontFamily: "'Satoshi', sans-serif", color: color || '#C4A265' }}>{children}</p>;
}
function StepTitle({ children }) {
  const text = typeof children === 'string' ? children : '';
  const words = text.split(' ');
  if (words.length > 1) {
    const thin = words.slice(0, -1).join(' ');
    const thick = words[words.length - 1];
    return (
      <h2 className="text-2xl md:text-3xl tracking-tight text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>
        <span style={{ fontWeight: 300 }}>{thin} </span><span style={{ fontWeight: 700 }}>{thick}</span>
      </h2>
    );
  }
  return <h2 className="text-2xl md:text-3xl font-bold tracking-tight text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>{children}</h2>;
}
function StepSub({ children }) {
  return <p className="text-sm text-[#737373] mb-10" style={{ fontFamily: "'Inter', sans-serif" }}>{children}</p>;
}

export default function ModularConfiguratorShell({ familyData, onBack }) {
  const familyKey = (familyData.family_name || '').toUpperCase();
  const ctx = FAMILY_CONTEXT[familyKey] || FAMILY_CONTEXT.BRAID;
  const accent = ctx.accent;

  const [step, setStep] = useState(0);
  const [bomOpen, setBomOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [shareCode, setShareCode] = useState(null);
  const [stepKey, setStepKey] = useState(0);

  const [config, setConfig] = useState({
    family: familyData.family_name,
    systemType: 'modular',
    mountingType: null,
    bodyFinish: 'black',
    cct: '3000K',
    fixtures: [],
    drivers: [],
    accessories: [],
    connectors: [],
    metadata: { created_at: new Date().toISOString(), total_wattage: 0, total_items: 0 }
  });

  // Extract component groups from API data
  const allFixtures = (familyData.components || [])
    .filter(c => c.component_type === 'fixtures')
    .flatMap(c => c.options || []);
  const allDrivers = (familyData.components || [])
    .filter(c => c.component_type === 'drivers')
    .flatMap(c => c.options || []);
  const allConnectors = (familyData.components || [])
    .filter(c => ['connectors', 'connector', 'end_cap'].includes(c.component_type))
    .flatMap(c => c.options || []);
  const allAccessories = (familyData.components || [])
    .filter(c => ['accessories', 'accessory'].includes(c.component_type))
    .flatMap(c => c.options || []);

  // Calculate metadata
  useEffect(() => {
    let tw = 0;
    config.fixtures.forEach(f => { tw += (f._watts || 0) * (f.quantity || 1); });
    config.drivers.forEach(d => {
      const m = (d.specs?.power || d.name || '').match(/(\d+)\s*W/i);
      if (!m) tw += 0; // driver wattage is capacity, not consumption
    });
    const totalItems = config.fixtures.reduce((s, f) => s + (f.quantity || 1), 0) +
      config.drivers.reduce((s, d) => s + (d.quantity || 1), 0) +
      config.accessories.reduce((s, a) => s + (a.quantity || 1), 0) +
      config.connectors.reduce((s, c) => s + (c.quantity || 1), 0);
    setConfig(p => ({ ...p, metadata: { ...p.metadata, total_wattage: tw, total_items: totalItems } }));
  }, [config.fixtures, config.drivers, config.accessories, config.connectors]);

  // Auto-recommend driver when reaching power step
  useEffect(() => {
    const sid = STEPS[step]?.id;
    if ((sid === 'power' || sid === 'summary') && config.metadata.total_wattage > 0 && config.drivers.length === 0) {
      const tw = config.metadata.total_wattage;
      // Find the smallest driver that can handle the load with 30% headroom
      const sorted = [...allDrivers].sort((a, b) => {
        const capA = parseInt((a.specs?.power || '0').match(/(\d+)/)?.[1] || '0');
        const capB = parseInt((b.specs?.power || '0').match(/(\d+)/)?.[1] || '0');
        return capA - capB;
      });
      const rec = sorted.find(d => {
        const cap = parseInt((d.specs?.power || '0').match(/(\d+)/)?.[1] || '0');
        return cap >= tw * 1.2;
      }) || sorted[sorted.length - 1];
      if (rec) {
        setConfig(p => ({
          ...p, drivers: [{ ...rec, quantity: 1, config_id: `auto-drv-${Date.now()}` }]
        }));
      }
    }
  }, [step, config.metadata.total_wattage, allDrivers]);

  const addItem = (key, item) => {
    const watts = parseFloat((item.specs?.power || '0').replace(/[^0-9.]/g, '')) || 0;
    setConfig(p => ({
      ...p,
      [key]: [...p[key], { ...item, _watts: watts, quantity: 1, config_id: `${key}-${Date.now()}-${Math.random()}` }]
    }));
  };
  const removeItem = (key, cid) => setConfig(p => ({ ...p, [key]: p[key].filter(i => i.config_id !== cid) }));
  const updateQty = (key, cid, qty) => setConfig(p => ({
    ...p, [key]: p[key].map(i => i.config_id === cid ? { ...i, quantity: Math.max(1, qty) } : i)
  }));

  const applyPreset = useCallback((preset) => {
    const pc = preset.config;
    const presetFixtures = [];
    (pc.fixtures || []).forEach(pf => {
      const match = allFixtures.find(f => f.base_code === pf.sku);
      if (match) {
        const watts = parseFloat((match.specs?.power || '0').replace(/[^0-9.]/g, '')) || 0;
        presetFixtures.push({
          ...match, _watts: watts, quantity: pf.quantity || 1,
          config_id: `preset-${pf.sku}-${Date.now()}-${Math.random()}`
        });
      }
    });
    setConfig(p => ({
      ...p,
      mountingType: pc.mountingType || p.mountingType,
      bodyFinish: pc.bodyFinish || 'black',
      fixtures: presetFixtures,
    }));
    setTimeout(() => goStep(1), 100);
    toast.success(`Template "${preset.name}" applied!`);
  }, [allFixtures]);

  const totalBom = config.fixtures.length + config.drivers.length + config.accessories.length + config.connectors.length;
  const goStep = (i) => { setStep(i); setStepKey(k => k + 1); };
  const canNext = () => {
    if (STEPS[step].id === 'start' && !config.mountingType) return false;
    return true;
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

  const sid = STEPS[step].id;

  return (
    <div className="h-screen flex flex-col bg-white overflow-hidden" data-testid="modular-configurator-shell">
      {/* Header */}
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
              <Button size="sm" variant="outline" className="h-8 text-xs gap-1.5 border-[#E6E6E6]" data-testid="share-whatsapp-btn"
                onClick={() => window.open(`https://wa.me/?text=${encodeURIComponent(`${config.family}: ${window.location.origin}/shared-config/${shareCode}`)}`, '_blank')}>
                <Share2 className="w-3.5 h-3.5" /> WhatsApp
              </Button>
            )}
            <Button size="sm" onClick={handleSave} disabled={saving || totalBom === 0}
              className="h-8 px-5 text-[10px] font-bold uppercase tracking-[0.15em] bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 rounded-md"
              data-testid="save-share-btn">
              {saving ? <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin" /> : <Share2 className="w-3.5 h-3.5 mr-1.5" />}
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
                  done ? 'text-[#737373] font-medium border-transparent hover:text-[#1A1A1A]' :
                  'text-[#D4D4D4] border-transparent cursor-not-allowed'
                }`} data-testid={`step-${s.id}-btn`}>
                <span className={`w-5 h-5 flex items-center justify-center text-[9px] font-bold rounded-sm ${
                  act ? 'bg-[#1A1A1A] text-white' : done ? 'text-white' : 'bg-[#F0F0F0] text-[#CCC]'
                }`} style={done ? { backgroundColor: accent } : {}}>{done ? <Check className="w-3 h-3" /> : s.num}</span>
                <span className="hidden lg:inline">{s.title}</span>
              </button>
            );
          })}
        </div>
      </header>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        <div key={stepKey} className="cfg-step-enter px-6 lg:px-10 xl:px-16 py-10 max-w-7xl mx-auto">
          {sid === 'start' && <StartStep config={config} setConfig={setConfig} ctx={ctx} accent={accent} presets={familyData.presets || []} applyPreset={applyPreset} />}
          {sid === 'luminaires' && <LuminaireStep config={config} allFixtures={allFixtures} addItem={addItem} removeItem={removeItem} updateQty={updateQty} ctx={ctx} accent={accent} />}
          {sid === 'infrastructure' && <InfrastructureStep config={config} allAccessories={allAccessories} allConnectors={allConnectors} addItem={addItem} removeItem={removeItem} updateQty={updateQty} ctx={ctx} accent={accent} />}
          {sid === 'finish' && <FinishCCTStep config={config} setConfig={setConfig} familyData={familyData} accent={accent} />}
          {sid === 'power' && <PowerStep config={config} setConfig={setConfig} allDrivers={allDrivers} removeItem={removeItem} accent={accent} />}
          {sid === 'summary' && <SummaryStep config={config} updateQty={updateQty} removeItem={removeItem} accent={accent} />}
          {sid === 'export' && <ExportStep config={config} familyData={familyData} accent={accent} />}
        </div>
      </main>

      {/* Bottom bar */}
      <footer className="flex-shrink-0 border-t border-[#E6E6E6] px-6 lg:px-10 py-3 bg-white/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <Button variant="outline" onClick={() => goStep(Math.max(0, step - 1))} disabled={step === 0}
            className="h-10 px-6 text-[10px] uppercase tracking-[0.14em] font-semibold border-[#E6E6E6] rounded-md" data-testid="step-prev-btn">
            <ArrowLeft className="w-3.5 h-3.5 mr-1.5" /> Previous
          </Button>
          <button onClick={() => setBomOpen(!bomOpen)} className="flex items-center gap-5 px-5 py-2 hover:bg-[#F5F5F5]/60 rounded-lg transition-colors" data-testid="bom-toggle">
            <span className="flex items-center gap-1.5 text-xs"><Package className="w-3.5 h-3.5 text-[#737373]" /><span className="font-mono font-bold text-[#1A1A1A]">{totalBom}</span><span className="text-[#737373]">items</span></span>
            <Separator orientation="vertical" className="h-4" />
            <span className="flex items-center gap-1.5 text-xs"><Zap className="w-3.5 h-3.5" style={{ color: accent }} /><span className="font-mono font-bold text-[#1A1A1A]">{config.metadata.total_wattage.toFixed(0)}W</span></span>
            {bomOpen ? <ChevronDown className="w-4 h-4 text-[#737373]" /> : <ChevronUp className="w-4 h-4 text-[#737373]" />}
          </button>
          <Button onClick={() => goStep(Math.min(STEPS.length - 1, step + 1))} disabled={!canNext() || step === STEPS.length - 1}
            className="h-10 px-6 text-[10px] uppercase tracking-[0.14em] font-bold bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 rounded-md" data-testid="step-next-btn">
            {step === STEPS.length - 2 ? 'Export' : 'Continue'} <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </Button>
        </div>
        {bomOpen && totalBom > 0 && (
          <div className="max-w-7xl mx-auto mt-3 pt-3 border-t border-[#E6E6E6]" data-testid="bom-panel">
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
              {[...config.fixtures, ...config.drivers, ...config.connectors, ...config.accessories].map(it => (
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

/* ═══ STEP 1: START — Mounting + Presets ═══ */
function StartStep({ config, setConfig, ctx, accent, presets, applyPreset }) {
  return (
    <div data-testid="modular-start-step">
      {/* Hero banner */}
      {ctx.heroImage && (
        <div className="relative overflow-hidden rounded-xl mb-10 h-40">
          <img src={ctx.heroImage} alt="" className="w-full h-full object-cover" />
          <div className="absolute inset-0 bg-gradient-to-r from-black/60 via-black/20 to-transparent" />
          <div className="absolute bottom-5 left-6">
            <p className="text-white text-lg font-bold" style={{ fontFamily: "'Satoshi', sans-serif" }}>{config.family} System Builder</p>
            <p className="text-white/60 text-xs mt-0.5">{ctx.tagline}</p>
          </div>
        </div>
      )}

      {/* Presets */}
      {presets.length > 0 && (
        <div className="mb-12">
          <div className="flex items-center gap-2 mb-1">
            <Sparkles className="w-4 h-4" style={{ color: accent }} />
            <p className="text-xs font-bold tracking-[0.2em] uppercase" style={{ color: accent }}>Quick Start</p>
          </div>
          <p className="text-sm text-[#737373] mb-5">Pick a pre-configured template and customise from there.</p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {presets.map(p => (
              <button key={p.id} onClick={() => applyPreset(p)}
                className="text-left rounded-xl border border-[#E6E6E6] hover:shadow-lg p-5 transition-all duration-300 group"
                style={{ '--hover-border': accent }}
                data-testid={`preset-${p.id}`}>
                <h4 className="text-sm font-bold text-[#1A1A1A] group-hover:text-[#C4A265] transition-colors mb-2">{p.name}</h4>
                <p className="text-[11px] text-[#737373] leading-relaxed mb-3">{p.description}</p>
                <div className="flex flex-wrap gap-1.5">
                  {(p.tags || []).map(t => (
                    <Badge key={t} variant="outline" className="text-[9px] border-[#E6E6E6] text-[#999] capitalize rounded-full">{t}</Badge>
                  ))}
                </div>
                <div className="mt-3 flex items-center gap-1 text-[10px] font-semibold opacity-0 group-hover:opacity-100 transition-opacity" style={{ color: accent }}>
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

      <Overline color={accent}>Step 01</Overline>
      <StepTitle>{ctx.mountLabel}</StepTitle>
      <StepSub>Select how the system will be installed.</StepSub>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {ctx.mountOptions.map(o => {
          const sel = config.mountingType === o.id;
          return (
            <button key={o.id} onClick={() => setConfig(p => ({ ...p, mountingType: o.id }))}
              className={`text-left rounded-xl overflow-hidden transition-all duration-200 ${sel ? 'border-2 border-[#1A1A1A] shadow-lg' : 'border border-[#E6E6E6] hover:border-[#1A1A1A]/20'}`}
              data-testid={`mount-${o.id}`}>
              <div className={`h-24 flex items-center justify-center ${sel ? 'bg-[#1A1A1A]' : 'bg-gradient-to-br from-[#F8F8F8] to-[#F0F0F0]'}`}>
                <Settings2 className={`w-8 h-8 ${sel ? 'text-white' : 'text-[#CCC]'}`} />
              </div>
              <div className="p-5">
                <div className="flex items-center gap-2 mb-2">
                  <h3 className="text-sm font-bold text-[#1A1A1A]">{o.label}</h3>
                  {sel && <div className="w-5 h-5 bg-[#1A1A1A] text-white rounded-sm flex items-center justify-center"><Check className="w-3 h-3" /></div>}
                </div>
                <p className="text-xs text-[#737373] leading-relaxed">{o.desc}</p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

/* ═══ STEP 2: LUMINAIRE SELECTION ═══ */
function LuminaireStep({ config, allFixtures, addItem, removeItem, updateQty, ctx, accent }) {
  const [search, setSearch] = useState('');
  const [catFilter, setCatFilter] = useState('all');

  // Group fixtures by sub_category
  const catCounts = {};
  allFixtures.forEach(f => {
    const cat = f.specs?.sub_category || 'Other';
    catCounts[cat] = (catCounts[cat] || 0) + 1;
  });

  const filtered = allFixtures.filter(f => {
    const ms = !search || (f.name || '').toLowerCase().includes(search.toLowerCase()) || (f.base_code || '').toLowerCase().includes(search.toLowerCase());
    const mc = catFilter === 'all' || (f.specs?.sub_category || 'Other') === catFilter;
    return ms && mc;
  });

  const inConfigCount = (sku) => config.fixtures.filter(f => f.base_code === sku).reduce((s, f) => s + (f.quantity || 1), 0);

  return (
    <div data-testid="modular-luminaire-step">
      <Overline color={accent}>Step 02</Overline>
      <StepTitle>Select {ctx.fixtureLabel}</StepTitle>
      <StepSub>Choose luminaire modules for your configuration. Add multiple of each type as needed.</StepSub>

      <div className="flex flex-wrap items-center gap-3 mb-6">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#BBB]" />
          <input type="text" placeholder="Search by name or SKU..." value={search} onChange={e => setSearch(e.target.value)}
            className="w-full h-10 pl-10 pr-4 border border-[#E6E6E6] rounded-lg text-sm focus:outline-none focus:border-[#1A1A1A]"
            data-testid="luminaire-search" />
        </div>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant={catFilter === 'all' ? 'default' : 'outline'} className={`cursor-pointer text-[10px] rounded-full ${catFilter === 'all' ? 'bg-[#1A1A1A]' : 'border-[#E6E6E6]'}`} onClick={() => setCatFilter('all')}>All ({allFixtures.length})</Badge>
          {Object.entries(catCounts).map(([cat, count]) => (
            <Badge key={cat} variant={catFilter === cat ? 'default' : 'outline'}
              className={`cursor-pointer text-[10px] rounded-full ${catFilter === cat ? '' : 'border-[#E6E6E6]'}`}
              style={catFilter === cat ? { backgroundColor: accent } : {}}
              onClick={() => setCatFilter(cat)}>{cat} ({count})</Badge>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {filtered.map(f => {
          const count = inConfigCount(f.base_code);
          return (
            <div key={f.product_id} className={`border rounded-xl overflow-hidden hover:shadow-md transition-all relative ${count > 0 ? 'ring-1' : 'border-[#E6E6E6]'}`}
              style={count > 0 ? { borderColor: accent, ringColor: `${accent}33` } : {}}
              data-testid={`luminaire-card-${f.base_code}`}>
              {count > 0 && (
                <div className="absolute top-2 right-2 z-10 text-white text-[9px] font-bold rounded-full w-5 h-5 flex items-center justify-center shadow" style={{ backgroundColor: accent }}>{count}</div>
              )}
              <div className="h-32 bg-gradient-to-br from-white to-[#F5F5F5] flex items-center justify-center p-4">
                {f.image ? <img src={f.image} alt="" className="max-w-full max-h-full object-contain" /> : <Lightbulb className="w-8 h-8 text-[#E6E6E6]" />}
              </div>
              <div className="p-4">
                <p className="text-xs font-semibold text-[#1A1A1A] truncate mb-0.5">{f.name}</p>
                <p className="text-[10px] text-[#737373] font-mono mb-1">{f.base_code}</p>
                <div className="flex items-center gap-1.5 mb-3">
                  {f.specs?.power && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[10px] font-mono">{f.specs.power}</Badge>}
                  {f.specs?.sub_category && <Badge variant="outline" className="text-[10px] border-[#E6E6E6]">{f.specs.sub_category}</Badge>}
                </div>
                <Button size="sm" className="w-full h-7 text-[10px] rounded-md bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90"
                  onClick={() => addItem('fixtures', f)} data-testid={`add-luminaire-${f.base_code}`}>
                  {count > 0 ? 'Add Another' : 'Add to Config'}
                </Button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Selected fixtures summary */}
      {config.fixtures.length > 0 && (
        <div className="mt-8 pt-6 border-t border-[#E6E6E6]" data-testid="selected-luminaires">
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-3">
            Selected ({config.fixtures.length}) &middot; {config.metadata.total_wattage.toFixed(0)}W total
          </p>
          <div className="space-y-2">
            {config.fixtures.map(f => (
              <div key={f.config_id} className="flex items-center justify-between gap-3 border border-[#E6E6E6] bg-white rounded-lg px-4 py-2.5">
                <div className="flex items-center gap-3 min-w-0">
                  {f.image && <img src={f.image} alt="" className="w-10 h-10 object-contain rounded" />}
                  <div className="min-w-0">
                    <p className="text-xs font-bold text-[#1A1A1A] truncate">{f.base_code}</p>
                    <p className="text-[10px] text-[#737373] truncate">{f.name?.substring(0, 40)}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <button onClick={() => updateQty('fixtures', f.config_id, (f.quantity || 1) - 1)} className="w-6 h-6 rounded border border-[#E6E6E6] flex items-center justify-center hover:bg-[#F5F5F5]">
                    <Minus className="w-3 h-3" />
                  </button>
                  <span className="font-mono text-sm w-6 text-center">{f.quantity || 1}</span>
                  <button onClick={() => updateQty('fixtures', f.config_id, (f.quantity || 1) + 1)} className="w-6 h-6 rounded border border-[#E6E6E6] flex items-center justify-center hover:bg-[#F5F5F5]">
                    <Plus className="w-3 h-3" />
                  </button>
                  <button onClick={() => removeItem('fixtures', f.config_id)} className="ml-2 text-[#CCC] hover:text-red-500">
                    <X className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

/* ═══ STEP 3: INFRASTRUCTURE — Cables, Wires, Mounting ═══ */
function InfrastructureStep({ config, allAccessories, allConnectors, addItem, removeItem, updateQty, ctx, accent }) {
  const [search, setSearch] = useState('');

  // Group by sub_category
  const groupAccessories = (items) => {
    const groups = {};
    items.forEach(item => {
      const cat = item.specs?.sub_category || 'Other';
      if (!groups[cat]) groups[cat] = [];
      groups[cat].push(item);
    });
    return groups;
  };

  const accessoryGroups = groupAccessories(allAccessories);
  const connectorItems = allConnectors;
  const inConfigCount = (key, sku) => config[key].filter(i => i.base_code === sku).reduce((s, i) => s + (i.quantity || 1), 0);

  return (
    <div data-testid="modular-infra-step">
      <Overline color={accent}>Step 03</Overline>
      <StepTitle>{ctx.infraLabel}</StepTitle>
      <StepSub>Add cables, wires, fasteners, and mounting hardware to complete your system.</StepSub>

      {/* Connectors */}
      {connectorItems.length > 0 && (
        <div className="mb-10">
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4">Connectors & End Caps</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {connectorItems.map(item => {
              const count = inConfigCount('connectors', item.base_code);
              return (
                <div key={item.product_id} className={`border rounded-lg p-4 transition-all ${count > 0 ? 'border-[#1A1A1A] bg-[#F9F9F9]' : 'border-[#E6E6E6] hover:border-[#1A1A1A]/30'}`}>
                  <div className="flex items-center gap-3 mb-3">
                    {item.image && <img src={item.image} alt="" className="w-12 h-12 object-contain rounded" />}
                    <div className="min-w-0">
                      <p className="text-xs font-bold text-[#1A1A1A] truncate">{item.base_code}</p>
                      <p className="text-[10px] text-[#737373] truncate">{item.specs?.sub_category}</p>
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <Button size="sm" variant={count > 0 ? "outline" : "default"} className="h-7 text-[10px] rounded-md"
                      onClick={() => addItem('connectors', item)} data-testid={`add-connector-${item.base_code}`}>
                      {count > 0 ? `Add +1 (${count})` : 'Add'}
                    </Button>
                    {count > 0 && (
                      <button onClick={() => { const c = config.connectors.find(i => i.base_code === item.base_code); if (c) removeItem('connectors', c.config_id); }}
                        className="text-xs text-red-500 hover:underline">Remove</button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Accessories by category */}
      {Object.entries(accessoryGroups).map(([category, items]) => (
        <div key={category} className="mb-10">
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4">{category} ({items.length})</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {items.map(item => {
              const count = inConfigCount('accessories', item.base_code);
              return (
                <div key={item.product_id} className={`border rounded-lg p-4 transition-all ${count > 0 ? 'border-[#1A1A1A] bg-[#F9F9F9]' : 'border-[#E6E6E6] hover:border-[#1A1A1A]/30'}`}>
                  <div className="flex items-center gap-3 mb-2">
                    {item.image && <img src={item.image} alt="" className="w-10 h-10 object-contain rounded" />}
                    <div className="min-w-0">
                      <p className="text-xs font-bold text-[#1A1A1A] truncate">{item.base_code}</p>
                      <p className="text-[10px] text-[#737373] truncate">{item.name?.substring(0, 35)}</p>
                    </div>
                  </div>
                  <Button size="sm" variant={count > 0 ? "outline" : "default"} className="w-full h-7 text-[10px] rounded-md"
                    onClick={() => addItem('accessories', item)} data-testid={`add-acc-${item.base_code}`}>
                    {count > 0 ? `Add +1 (${count})` : 'Add'}
                  </Button>
                </div>
              );
            })}
          </div>
        </div>
      ))}

      {/* Selected items summary */}
      {(config.accessories.length > 0 || config.connectors.length > 0) && (
        <div className="mt-6 pt-6 border-t border-[#E6E6E6]" data-testid="selected-infra">
          <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-3">
            Selected Infrastructure ({config.accessories.length + config.connectors.length} items)
          </p>
          <div className="flex flex-wrap gap-2">
            {[...config.connectors, ...config.accessories].map(item => (
              <div key={item.config_id} className="flex items-center gap-2 border border-[#E6E6E6] bg-white rounded-lg px-3 py-2 text-xs">
                <span className="font-bold text-[#1A1A1A]">{item.base_code}</span>
                <span className="text-[#737373]">x{item.quantity || 1}</span>
                <button onClick={() => removeItem(config.connectors.includes(item) ? 'connectors' : 'accessories', item.config_id)} className="text-[#CCC] hover:text-red-500">&times;</button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

/* ═══ STEP 4: FINISH & CCT ═══ */
function FinishCCTStep({ config, setConfig, familyData, accent }) {
  const finishOptions = familyData.finish_options?.length > 0
    ? familyData.finish_options.map(f => ({ id: f.toLowerCase().replace(/\s+/g, '-'), label: f, color: f.toLowerCase().includes('black') ? '#1A1A1A' : f.toLowerCase().includes('white') ? '#F5F5F0' : f.toLowerCase().includes('copper') ? '#B87333' : f.toLowerCase().includes('gold') ? '#C4A265' : f.toLowerCase().includes('red') ? '#8B2500' : '#888' }))
    : [
        { id: 'black', label: 'Black', color: '#1A1A1A' },
        { id: 'white', label: 'White', color: '#F5F5F0' },
        { id: 'copper', label: 'Copper', color: '#B87333' },
      ];

  const cctOptions = ['2700K', '3000K', '3500K', '4000K', '5000K'];

  return (
    <div data-testid="modular-finish-step">
      <Overline color={accent}>Step 04</Overline>
      <StepTitle>Body Finish</StepTitle>
      <StepSub>Select finish for your luminaire bodies and system components.</StepSub>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-5 mb-12 max-w-3xl">
        {finishOptions.map(f => {
          const sel = config.bodyFinish === f.id;
          return (
            <button key={f.id} onClick={() => setConfig(p => ({ ...p, bodyFinish: f.id }))}
              className={`text-left rounded-xl overflow-hidden transition-all ${sel ? 'border-2 border-[#1A1A1A] shadow-lg' : 'border border-[#E6E6E6]'}`}
              data-testid={`finish-${f.id}`}>
              <div className="h-24 flex items-center justify-center" style={{ backgroundColor: f.color }}>
                {sel && <div className={`w-8 h-8 rounded-full flex items-center justify-center ${f.color === '#1A1A1A' ? 'bg-white/15' : 'bg-black/10'}`}>
                  <Check className={`w-4 h-4 ${f.color === '#1A1A1A' ? 'text-white' : 'text-[#1A1A1A]'}`} />
                </div>}
              </div>
              <div className="p-4">
                <h3 className="text-sm font-bold text-[#1A1A1A]">{f.label}</h3>
              </div>
            </button>
          );
        })}
      </div>

      <Overline color={accent}>Color Temperature</Overline>
      <StepTitle>Select CCT</StepTitle>
      <StepSub>Choose the color temperature for your luminaires.</StepSub>
      <div className="flex flex-wrap gap-3 max-w-xl">
        {cctOptions.map(cct => {
          const sel = config.cct === cct;
          const warmth = parseInt(cct) <= 3000 ? '#FF9500' : parseInt(cct) <= 4000 ? '#FFD700' : '#E0E8F0';
          return (
            <button key={cct} onClick={() => setConfig(p => ({ ...p, cct }))}
              className={`flex items-center gap-3 px-5 py-3 rounded-lg border transition-all ${sel ? 'border-[#1A1A1A] bg-[#F5F5F5] shadow-sm' : 'border-[#E6E6E6] hover:border-[#1A1A1A]/30'}`}
              data-testid={`cct-${cct}`}>
              <div className="w-4 h-4 rounded-full" style={{ backgroundColor: warmth }} />
              <span className="text-sm font-bold font-mono">{cct}</span>
              <span className="text-[10px] text-[#737373]">{parseInt(cct) <= 2700 ? 'Extra Warm' : parseInt(cct) <= 3000 ? 'Warm' : parseInt(cct) <= 4000 ? 'Neutral' : 'Cool'}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

/* ═══ STEP 5: POWER SUPPLY ═══ */
function PowerStep({ config, setConfig, allDrivers, removeItem, accent }) {
  const tw = config.metadata.total_wattage;
  const getCap = (d) => parseInt((d.specs?.power || d.name || '0').match(/(\d+)/)?.[1] || '0');

  const sorted = [...allDrivers].sort((a, b) => getCap(a) - getCap(b));
  const recommended = sorted.find(d => getCap(d) >= tw * 1.2) || sorted[sorted.length - 1];

  return (
    <div data-testid="modular-power-step">
      <Overline color={accent}>Step 05</Overline>
      <StepTitle>Power Supply</StepTitle>
      <StepSub>System auto-recommends the right driver based on your fixture load.</StepSub>

      {/* Wattage summary */}
      <div className="border border-[#E6E6E6] rounded-xl p-6 mb-8 max-w-xl shadow-sm">
        <div className="grid grid-cols-3 gap-6 mb-4">
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Fixture Load</p><p className="text-2xl font-bold font-mono text-[#1A1A1A]">{tw.toFixed(0)}W</p></div>
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Safe Capacity</p><p className="text-2xl font-bold font-mono" style={{ color: accent }}>{(tw * 1.3).toFixed(0)}W</p></div>
          <div><p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">Recommended</p><p className="text-lg font-bold text-[#1A1A1A]">{recommended ? `${getCap(recommended)}W` : '—'}</p></div>
        </div>
        {recommended && tw > 0 && (
          <div className="h-2 bg-[#F0F0F0] rounded-full overflow-hidden">
            <div className="h-full rounded-full transition-all" style={{ width: `${Math.min(100, (tw / getCap(recommended)) * 100)}%`, backgroundColor: accent }} />
          </div>
        )}
      </div>

      {/* Driver options */}
      <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A] mb-4">Available Drivers</p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {sorted.map(d => {
          const cap = getCap(d);
          const isRec = recommended && d.base_code === recommended.base_code;
          const isActive = config.drivers.some(x => x.base_code === d.base_code);
          const under = tw > 0 && cap > 0 && cap < tw;

          return (
            <div key={d.product_id}
              className={`border rounded-xl p-5 transition-all ${isRec ? 'border-2 border-[#1A1A1A] shadow-lg' : isActive ? 'border-[#1A1A1A]/40 bg-[#F5F5F5]/30' : under ? 'border-red-200 bg-red-50/20' : 'border-[#E6E6E6]'}`}
              data-testid={`driver-${d.base_code}`}>
              {isRec && <Badge className="mb-3 text-white border-0 text-[10px] font-bold" style={{ backgroundColor: accent }}>Recommended</Badge>}
              <p className="text-sm font-semibold text-[#1A1A1A] mb-0.5">{d.name?.substring(0, 50)}</p>
              <p className="text-xs text-[#737373] font-mono mb-3">{d.base_code}</p>
              <div className="flex gap-1.5 mb-3">
                {d.specs?.power && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[10px] font-mono">{d.specs.power}</Badge>}
                {d.specs?.sub_category && <Badge variant="outline" className="text-[10px]">{d.specs.sub_category}</Badge>}
                {under && <Badge variant="outline" className="text-[10px] text-red-500 border-red-200">Underpowered</Badge>}
              </div>
              {isActive ? (
                <Button size="sm" variant="outline" className="w-full h-8 text-xs text-red-500 border-red-200 rounded-md"
                  onClick={() => { const it = config.drivers.find(x => x.base_code === d.base_code); if (it) removeItem('drivers', it.config_id); }}>Remove</Button>
              ) : (
                <Button size="sm" className="w-full h-8 text-xs rounded-md bg-[#1A1A1A] text-white" disabled={under}
                  onClick={() => setConfig(p => ({ ...p, drivers: [{ ...d, quantity: 1, config_id: `drv-${Date.now()}` }] }))}
                  data-testid={`select-driver-${d.base_code}`}>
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

/* ═══ STEP 6: SUMMARY / BOM ═══ */
function SummaryStep({ config, updateQty, removeItem, accent }) {
  function buildBOM(key) {
    const raw = config[key] || [];
    const grouped = {};
    raw.forEach(it => {
      const sku = it.base_code;
      if (!grouped[sku]) grouped[sku] = { base_code: sku, name: it.name, quantity: 0, specs: it.specs, config_id: it.config_id };
      grouped[sku].quantity += (it.quantity || 1);
    });
    return Object.values(grouped);
  }

  const sections = [
    { key: 'fixtures', label: 'Luminaires', items: buildBOM('fixtures') },
    { key: 'drivers', label: 'Power Supplies', items: buildBOM('drivers') },
    { key: 'connectors', label: 'Connectors', items: buildBOM('connectors') },
    { key: 'accessories', label: 'Cables & Accessories', items: buildBOM('accessories') },
  ].filter(s => s.items.length > 0);

  const totalItems = sections.reduce((s, sec) => s + sec.items.reduce((a, i) => a + i.quantity, 0), 0);

  return (
    <div data-testid="modular-summary-step">
      <Overline color={accent}>Step 06</Overline>
      <StepTitle>Bill of Materials</StepTitle>
      <StepSub>Review your complete system configuration.</StepSub>

      {/* Config summary */}
      <div className="border border-[#E6E6E6] rounded-xl p-6 mb-8 shadow-sm">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-6">
          {[
            ['System', config.family],
            ['Mounting', config.mountingType?.replace(/-/g, ' ')],
            ['Finish', config.bodyFinish],
            ['CCT', config.cct],
          ].map(([label, value]) => (
            <div key={label}>
              <p className="text-[10px] uppercase tracking-wider text-[#737373] mb-0.5">{label}</p>
              <p className="text-sm font-bold text-[#1A1A1A] capitalize">{value || '—'}</p>
            </div>
          ))}
        </div>
      </div>

      {/* BOM sections */}
      {sections.map(sec => (
        <div key={sec.key} className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <p className="text-xs font-bold tracking-[0.14em] uppercase text-[#1A1A1A]">{sec.label}</p>
            <Badge variant="outline" className="text-[10px] border-[#E6E6E6]">{sec.items.reduce((s, i) => s + i.quantity, 0)} items</Badge>
          </div>
          <div className="border border-[#E6E6E6] rounded-xl overflow-hidden">
            {sec.items.map((item, i) => (
              <div key={item.base_code} className={`flex items-center justify-between px-5 py-3 ${i > 0 ? 'border-t border-[#F0F0F0]' : ''}`}>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-bold text-[#1A1A1A]">{item.base_code}</p>
                  <p className="text-[10px] text-[#737373] truncate">{item.name?.substring(0, 50)}</p>
                </div>
                <div className="flex items-center gap-3 flex-shrink-0">
                  {item.specs?.power && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[10px] font-mono">{item.specs.power}</Badge>}
                  <span className="font-mono text-sm font-bold w-8 text-right">x{item.quantity}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}

      {/* Total */}
      <div className="border-t-2 border-[#1A1A1A] pt-4 flex items-center justify-between">
        <p className="text-sm font-bold text-[#1A1A1A]">Total</p>
        <div className="flex items-center gap-4">
          <span className="text-sm text-[#737373]">{sections.reduce((s, sec) => s + sec.items.length, 0)} SKUs</span>
          <span className="text-lg font-bold font-mono text-[#1A1A1A]">{totalItems} items</span>
          <span className="text-sm font-bold font-mono" style={{ color: accent }}>{config.metadata.total_wattage.toFixed(0)}W</span>
        </div>
      </div>
    </div>
  );
}

/* ═══ STEP 7: EXPORT ═══ */
function ExportStep({ config, familyData, accent }) {
  const handleDownloadCSV = () => {
    try {
      const rows = [['SKU', 'Name', 'Category', 'Quantity', 'Power']];
      ['fixtures', 'drivers', 'connectors', 'accessories'].forEach(key => {
        (config[key] || []).forEach(item => {
          rows.push([item.base_code, item.name || '', key, item.quantity || 1, item.specs?.power || '']);
        });
      });
      const csv = rows.map(r => r.map(c => `"${c}"`).join(',')).join('\n');
      const blob = new Blob([csv], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = `${config.family}_config_${Date.now()}.csv`; a.click();
      URL.revokeObjectURL(url);
      toast.success('CSV downloaded!');
    } catch { toast.error('Failed to generate CSV'); }
  };

  const handleCopyBOM = () => {
    const lines = [`${config.family} System Configuration`, `Mounting: ${config.mountingType}`, `Finish: ${config.bodyFinish}`, `CCT: ${config.cct}`, '', 'Bill of Materials:', ''];
    ['fixtures', 'drivers', 'connectors', 'accessories'].forEach(key => {
      const items = config[key] || [];
      if (items.length > 0) {
        lines.push(`${key.charAt(0).toUpperCase() + key.slice(1)}:`);
        items.forEach(item => lines.push(`  ${item.base_code} x${item.quantity || 1} — ${item.name?.substring(0, 50) || ''}`));
        lines.push('');
      }
    });
    lines.push(`Total Wattage: ${config.metadata.total_wattage.toFixed(0)}W`);
    navigator.clipboard.writeText(lines.join('\n')).then(() => toast.success('BOM copied to clipboard!')).catch(() => toast.error('Failed to copy'));
  };

  const handleWhatsApp = () => {
    const lines = [`*${config.family} System Config*`, `Mounting: ${config.mountingType}`, `Finish: ${config.bodyFinish} | CCT: ${config.cct}`, ''];
    ['fixtures', 'drivers', 'connectors', 'accessories'].forEach(key => {
      (config[key] || []).forEach(item => lines.push(`${item.base_code} x${item.quantity || 1}`));
    });
    lines.push(`\nTotal: ${config.metadata.total_wattage.toFixed(0)}W`);
    window.open(`https://wa.me/?text=${encodeURIComponent(lines.join('\n'))}`, '_blank');
  };

  return (
    <div data-testid="modular-export-step">
      <Overline color={accent}>Step 07</Overline>
      <StepTitle>Export Configuration</StepTitle>
      <StepSub>Download, share, or submit your configuration for quotation.</StepSub>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-3xl">
        <button onClick={handleDownloadCSV}
          className="border border-[#E6E6E6] rounded-xl p-6 hover:shadow-lg hover:border-[#1A1A1A]/20 transition-all text-left group" data-testid="export-csv-btn">
          <Download className="w-8 h-8 text-[#BBB] group-hover:text-[#1A1A1A] transition-colors mb-4" />
          <h3 className="text-sm font-bold text-[#1A1A1A] mb-1">Download CSV</h3>
          <p className="text-xs text-[#737373]">Spreadsheet with all SKUs, quantities, and specifications.</p>
        </button>

        <button onClick={handleCopyBOM}
          className="border border-[#E6E6E6] rounded-xl p-6 hover:shadow-lg hover:border-[#1A1A1A]/20 transition-all text-left group" data-testid="export-copy-btn">
          <Copy className="w-8 h-8 text-[#BBB] group-hover:text-[#1A1A1A] transition-colors mb-4" />
          <h3 className="text-sm font-bold text-[#1A1A1A] mb-1">Copy BOM</h3>
          <p className="text-xs text-[#737373]">Copy formatted bill of materials to clipboard for emails.</p>
        </button>

        <button onClick={handleWhatsApp}
          className="border border-[#E6E6E6] rounded-xl p-6 hover:shadow-lg hover:border-[#1A1A1A]/20 transition-all text-left group" data-testid="export-whatsapp-btn">
          <Share2 className="w-8 h-8 text-[#BBB] group-hover:text-[#25D366] transition-colors mb-4" />
          <h3 className="text-sm font-bold text-[#1A1A1A] mb-1">Share via WhatsApp</h3>
          <p className="text-xs text-[#737373]">Send configuration details directly to a contact.</p>
        </button>
      </div>

      {/* Request Quote */}
      <div className="mt-10 border-2 rounded-xl p-8 max-w-xl" style={{ borderColor: accent }}>
        <div className="flex items-center gap-3 mb-3">
          <FileText className="w-6 h-6" style={{ color: accent }} />
          <h3 className="text-lg font-bold text-[#1A1A1A]">Request Quotation</h3>
        </div>
        <p className="text-sm text-[#737373] mb-5">Submit your configuration to our team for a detailed quotation and lead time estimate.</p>
        <Button className="h-10 px-8 text-xs font-bold uppercase tracking-wider rounded-md text-white" style={{ backgroundColor: accent }}
          onClick={() => {
            handleCopyBOM();
            window.open(`mailto:sales@lumibright.co.uk?subject=${encodeURIComponent(`${config.family} System Quote Request`)}&body=${encodeURIComponent(`Please quote the following ${config.family} configuration (BOM copied to clipboard).`)}`, '_blank');
          }}
          data-testid="request-quote-btn">
          Request Quote
        </Button>
      </div>
    </div>
  );
}
