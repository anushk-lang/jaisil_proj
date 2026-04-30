/**
 * System Visualizer — Realistic 2D/Isometric interactive view.
 * Renders detailed fixture SVGs, magnetic snap, drag-and-drop,
 * product placement panel, ON/OFF/Dim, LUX calculations, and Compare Scenes.
 */
import React, { useState, useRef, useEffect, useCallback, useMemo, Suspense, lazy } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Sun, SunDim, Power, ZoomIn, ZoomOut,
  Eye, EyeOff, Sparkles, Save, Layers, Trash2,
  Plus, X, RotateCcw, Search, Loader2,
  ChevronLeft, ChevronRight, Lightbulb
} from 'lucide-react';
import {
  parseLumens, parseWattage, calcFixtureLux, calcTotalIllumination,
  fixtureType, ROOM_LUX_TARGETS, PRESET_SCENES
} from './luxCalculations';
import {
  getTrackPath, segTotalLen, posAtDist, distributeFixtures, snapToTrack
} from './trackGeometry';
import {
  SpotlightSVG, LinearSVG, WallWasherSVG, FixtureSVG, CornerJoint, EndCap
} from './FixtureSVGs';

const SystemVisualizer3D = lazy(() => import('./SystemVisualizer3D'));

/* ══════════════════════════════════════════════════
   MAIN VISUALIZER COMPONENT
   ══════════════════════════════════════════════════ */
export default function SystemVisualizer({ config, setConfig, updateQty, removeItem, allFixtures, addFixture, askAI, aiLoading, aiTip }) {
  const svgRef = useRef(null);
  const [zoom, setZoom] = useState(1);
  const [viewMode, setViewMode] = useState('2d'); // '2d' | 'perspective' | '3d'
  const [selectedFixture, setSelectedFixture] = useState(null);
  const [fixtureStates, setFixtureStates] = useState({});
  const [globalDim, setGlobalDim] = useState(80);
  const [allOn, setAllOn] = useState(true);
  const [showLabels, setShowLabels] = useState(true);
  const [draggingId, setDraggingId] = useState(null);
  const [fixturePositions, setFixturePositions] = useState({});
  const [scenes, setScenes] = useState([]);
  const [activeScene, setActiveScene] = useState(null);
  const [showScenes, setShowScenes] = useState(false);
  const [newSceneName, setNewSceneName] = useState('');
  const [showCatalog, setShowCatalog] = useState(false);
  const [catalogSearch, setCatalogSearch] = useState('');
  const [roomType, setRoomType] = useState('office');
  const [placingFixture, setPlacingFixture] = useState(null); // fixture being click-to-placed
  const [hoverPos, setHoverPos] = useState(null); // ghost preview position

  const canvasW = 960, canvasH = 520;
  const trackSegs = getTrackPath(config.layout, config.dimensions, canvasW, canvasH);
  const placed = distributeFixtures(config.fixtures, trackSegs, fixturePositions);

  useEffect(() => {
    const s = {};
    config.fixtures.forEach(f => {
      if (!fixtureStates[f.config_id]) s[f.config_id] = { on: true, dim: globalDim };
    });
    if (Object.keys(s).length) setFixtureStates(p => ({ ...p, ...s }));
  }, [config.fixtures]);

  const toggleFixture = cid => { setFixtureStates(p => ({ ...p, [cid]: { ...p[cid], on: !(p[cid]?.on ?? true) } })); setActiveScene(null); };
  const setFixtureDim = (cid, v) => { setFixtureStates(p => ({ ...p, [cid]: { ...p[cid], dim: v } })); setActiveScene(null); };
  const toggleAll = () => {
    const n = !allOn; setAllOn(n);
    const ns = {}; config.fixtures.forEach(f => { ns[f.config_id] = { ...(fixtureStates[f.config_id] || { dim: globalDim }), on: n }; });
    setFixtureStates(ns); setActiveScene(null);
  };
  const applyGlobalDim = v => {
    setGlobalDim(v);
    const ns = {}; config.fixtures.forEach(f => { ns[f.config_id] = { ...(fixtureStates[f.config_id] || { on: true }), dim: v }; });
    setFixtureStates(ns); setActiveScene(null);
  };

  /* ── DRAG & DROP (direct on fixture) ── */
  const startDrag = useCallback((configId) => {
    setSelectedFixture(configId);
    setDraggingId(configId);
  }, []);
  const handleSvgMouseMove = useCallback(e => {
    if (!draggingId || !svgRef.current) return;
    const pt = svgRef.current.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
    const svgPt = pt.matrixTransform(svgRef.current.getScreenCTM().inverse());
    setFixturePositions(p => ({ ...p, [draggingId]: snapToTrack(trackSegs, svgPt.x, svgPt.y) }));
  }, [draggingId, trackSegs]);
  const handleSvgMouseUp = useCallback(() => setDraggingId(null), []);

  /** Nudge fixture position left/right along track (for panel controls + 3D) */
  const nudgeFixture = useCallback((configId, delta) => {
    const total = segTotalLen(trackSegs);
    setFixturePositions(p => {
      const cur = p[configId] ?? (total / (config.fixtures.length + 1) * (config.fixtures.findIndex(f => f.config_id === configId) + 1));
      return { ...p, [configId]: Math.max(5, Math.min(total - 5, cur + delta)) };
    });
  }, [trackSegs, config.fixtures]);

  useEffect(() => {
    if (!draggingId) return;
    window.addEventListener('mousemove', handleSvgMouseMove);
    window.addEventListener('mouseup', handleSvgMouseUp);
    return () => { window.removeEventListener('mousemove', handleSvgMouseMove); window.removeEventListener('mouseup', handleSvgMouseUp); };
  }, [draggingId, handleSvgMouseMove, handleSvgMouseUp]);

  /* ── CLICK-TO-PLACE MODE ── */
  const startPlacing = useCallback((fixture) => {
    setPlacingFixture(fixture);
    setShowCatalog(false);
  }, []);

  const handleSvgClick = useCallback((e) => {
    if (!placingFixture || !svgRef.current) return;
    const pt = svgRef.current.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
    const svgPt = pt.matrixTransform(svgRef.current.getScreenCTM().inverse());
    const snapResult = snapToTrack(trackSegs, svgPt.x, svgPt.y);
    if (snapResult !== undefined) {
      const newF = { ...placingFixture, calculated_watts: parseFloat((placingFixture.specs?.power || '0').replace(/[^0-9.]/g, '')) || 0, quantity: 1, config_id: Date.now() + Math.random() };
      setConfig(p => ({ ...p, fixtures: [...p.fixtures, newF] }));
      setFixturePositions(p => ({ ...p, [newF.config_id]: snapResult }));
    }
    setPlacingFixture(null);
    setHoverPos(null);
  }, [placingFixture, trackSegs, setConfig]);

  const handleSvgHover = useCallback((e) => {
    if (!placingFixture || !svgRef.current) return;
    const pt = svgRef.current.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
    const svgPt = pt.matrixTransform(svgRef.current.getScreenCTM().inverse());
    setHoverPos(snapToTrack(trackSegs, svgPt.x, svgPt.y));
  }, [placingFixture, trackSegs]);

  // Cancel placing mode on Escape
  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') { setPlacingFixture(null); setHoverPos(null); } };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  /* ── SCENES ── */
  const saveScene = () => { setScenes(p => [...p, { name: newSceneName.trim() || `Scene ${p.length + 1}`, states: { ...fixtureStates }, globalDim, allOn }]); setNewSceneName(''); setActiveScene(scenes.length); };
  const loadScene = i => { const s = scenes[i]; if (!s) return; setFixtureStates(s.states); setGlobalDim(s.globalDim); setAllOn(s.allOn); setActiveScene(i); };
  const loadPreset = p => { const ids = config.fixtures.map(f => f.config_id); const s = p.states(ids); setFixtureStates(s); const d = Object.values(s)[0]?.dim ?? 80; setGlobalDim(d); setAllOn(Object.values(s).some(x => x.on)); setActiveScene(null); };
  const deleteScene = i => { setScenes(p => p.filter((_, j) => j !== i)); if (activeScene === i) setActiveScene(null); };

  /* ── PRODUCT CATALOG (filtered) ── */
  const catalogItems = (allFixtures || []).filter(f => {
    if (catalogSearch) return (f.name || '').toLowerCase().includes(catalogSearch.toLowerCase()) || (f.base_code || '').toLowerCase().includes(catalogSearch.toLowerCase());
    return true;
  }).slice(0, 20);

  const selF = selectedFixture ? config.fixtures.find(f => f.config_id === selectedFixture) : null;
  const selState = selectedFixture ? (fixtureStates[selectedFixture] || { on: true, dim: globalDim }) : null;

  /* ── LUX CALCULATIONS ── */
  const illumination = useMemo(() => calcTotalIllumination(config.fixtures, fixtureStates, globalDim, config), [config, fixtureStates, globalDim]);

  return (
    <div data-testid="system-visualizer-step">
      <p className="text-xs font-bold tracking-[0.2em] uppercase text-[#C4A265] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>System Preview</p>
      <h2 className="text-2xl md:text-3xl font-medium tracking-tight text-[#1A1A1A] mb-1" style={{ fontFamily: "'Satoshi', sans-serif" }}>Your Lighting System</h2>
      <p className="text-sm text-[#737373] mb-6" style={{ fontFamily: "'Inter', sans-serif" }}>
        Click fixture to select, drag to reposition. Use the panel to add more products.
      </p>

      <div className="grid grid-cols-1 xl:grid-cols-[1fr_280px] gap-6">
        {/* ═══ MAIN CANVAS AREA ═══ */}
        <div className="relative">
          {/* Canvas */}
          <div className={`relative border border-[#2A2A2A]/20 rounded-2xl overflow-hidden shadow-[0_12px_48px_rgba(0,0,0,0.12)] transition-transform duration-500 ${viewMode === 'perspective' ? 'cfg-perspective-view' : ''}`}
            style={{ background: viewMode === '3d' ? '#0D0D0F' : 'linear-gradient(180deg, #1C1C1E 0%, #141416 100%)', minHeight: viewMode === '3d' ? 480 : 'auto' }}
            data-testid="visualizer-canvas">

            {/* Top toolbar */}
            <div className="absolute top-3 left-3 right-3 z-20 flex items-center justify-between">
              <div className="flex items-center gap-1.5">
                <Badge className="bg-black/50 backdrop-blur-sm text-[#999] border border-[#333] text-[9px] uppercase tracking-wider font-mono">
                  {config.mountingType || 'recessed'} mounted
                </Badge>
              <div className="flex items-center gap-1 bg-black/50 backdrop-blur-sm border border-[#333] rounded-lg p-0.5">
                {[
                  { mode: '2d', label: '2D' },
                  { mode: 'perspective', label: 'Tilt' },
                  { mode: '3d', label: '3D' },
                ].map(v => (
                  <button key={v.mode} onClick={() => setViewMode(v.mode)}
                    className={`px-2 py-1 text-[9px] rounded-md font-bold transition-colors ${viewMode === v.mode ? 'bg-[#C4A265] text-white' : 'text-[#888] hover:text-white'}`}
                    data-testid={`view-mode-${v.mode}`}>
                    {v.label}
                  </button>
                ))}
              </div>
              </div>
              <div className="flex items-center gap-1.5">
                {[
                  { act: () => setZoom(z => Math.min(2, z + 0.15)), icon: ZoomIn, tid: 'viz-zoom-in' },
                  { act: () => setZoom(z => Math.max(0.5, z - 0.15)), icon: ZoomOut, tid: 'viz-zoom-out' },
                  { act: () => { setZoom(1); setViewMode('2d'); }, icon: RotateCcw },
                  { act: () => setShowLabels(!showLabels), icon: showLabels ? Eye : EyeOff },
                ].map((b, i) => (
                  <button key={i} onClick={b.act} data-testid={b.tid}
                    className="w-7 h-7 bg-black/50 backdrop-blur-sm border border-[#333] rounded-md flex items-center justify-center hover:bg-[#333] transition-colors">
                    <b.icon className="w-3.5 h-3.5 text-[#999]" />
                  </button>
                ))}
              </div>
            </div>

            {viewMode === '3d' ? (
              <Suspense fallback={
                <div className="w-full flex items-center justify-center" style={{ height: 480 }}>
                  <div className="flex items-center gap-2 text-sm text-[#737373]">
                    <Loader2 className="w-5 h-5 animate-spin text-[#C4A265]" /> Loading 3D scene...
                  </div>
                </div>
              }>
                <div style={{ width: '100%', height: 480 }}>
                  <SystemVisualizer3D
                    config={config}
                    fixtureStates={fixtureStates}
                    globalDim={globalDim}
                    selectedFixture={selectedFixture}
                  />
                </div>
              </Suspense>
            ) : (
            <svg ref={svgRef} viewBox={`0 0 ${canvasW} ${canvasH}`}
              className="w-full" style={{ transform: `scale(${zoom})`, transformOrigin: 'center', cursor: placingFixture ? 'crosshair' : draggingId ? 'grabbing' : 'default' }}
              onClick={placingFixture ? handleSvgClick : undefined}
              onMouseMove={placingFixture ? handleSvgHover : undefined}
              data-testid="viz-svg">
              <defs>
                <pattern id="viz-grid" width="40" height="40" patternUnits="userSpaceOnUse">
                  <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#2A2A2A" strokeWidth="0.3" />
                </pattern>
                <linearGradient id="ceil" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stopColor="#1C1C1E" /><stop offset="100%" stopColor="#141416" />
                </linearGradient>
                {/* Floor gradient for perspective mode */}
                <linearGradient id="floor-grad" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stopColor="#1C1C1E" /><stop offset="100%" stopColor="#111113" />
                </linearGradient>
                {/* Ambient glow behind track */}
                <radialGradient id="ambient-glow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#C4A265" stopOpacity="0.04" />
                  <stop offset="70%" stopColor="#C4A265" stopOpacity="0.01" />
                  <stop offset="100%" stopColor="#000" stopOpacity="0" />
                </radialGradient>
                {/* Vignette effect */}
                <radialGradient id="vignette" cx="50%" cy="50%" r="50%">
                  <stop offset="50%" stopColor="#000" stopOpacity="0" />
                  <stop offset="100%" stopColor="#000" stopOpacity="0.35" />
                </radialGradient>
              </defs>
              {/* Background */}
              <rect width={canvasW} height={canvasH} fill="url(#ceil)" />
              <rect width={canvasW} height={canvasH} fill="url(#viz-grid)" opacity="0.5" />
              {/* Ambient glow center */}
              <rect width={canvasW} height={canvasH} fill="url(#ambient-glow)" />
              {/* Vignette overlay */}
              <rect width={canvasW} height={canvasH} fill="url(#vignette)" />

              {/* Room boundary hint (subtle) */}
              <rect x={40} y={40} width={canvasW - 80} height={canvasH - 80}
                fill="none" stroke="#2A2A2A" strokeWidth={0.8} strokeDasharray="6 6" rx={6} />

              {/* ── TRACK SEGMENTS ── */}
              {(() => {
                const isCurvedTrack = trackSegs.length > 0 && trackSegs[0]._curved;
                if (isCurvedTrack) {
                  // Render curved track as a single SVG arc
                  const s0 = trackSegs[0];
                  const { _cx, _cy, _r, _startAngle, _endAngle } = s0;
                  const arcLen = _endAngle - _startAngle;
                  const isFullCircle = Math.abs(arcLen - Math.PI * 2) < 0.01;
                  const label = s0.label;

                  if (isFullCircle) {
                    return (
                      <g>
                        {/* Track ambient glow */}
                        <circle cx={_cx} cy={_cy} r={_r} fill="none" stroke="#C4A265" strokeWidth={32} opacity={0.03} />
                        {/* Track shadow */}
                        <circle cx={_cx} cy={_cy + 5} r={_r} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={18} />
                        {/* Outer rail */}
                        <circle cx={_cx} cy={_cy} r={_r} fill="none" stroke="#2A2A2A" strokeWidth={14} />
                        {/* Inner channel */}
                        <circle cx={_cx} cy={_cy} r={_r} fill="none" stroke="#1A1A1A" strokeWidth={10} />
                        {/* Slot groove */}
                        <circle cx={_cx} cy={_cy} r={_r} fill="none" stroke="#111" strokeWidth={4} />
                        {/* Magnetic strip */}
                        <circle cx={_cx} cy={_cy} r={_r} fill="none" stroke="#C4A265" strokeWidth={2} />
                        {/* Highlight */}
                        <circle cx={_cx} cy={_cy - 1} r={_r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={14} />
                        {/* Label */}
                        {showLabels && label && (
                          <g transform={`translate(${_cx},${_cy})`}>
                            <rect x={-40} y={-10} width={80} height={20} rx={6}
                              fill="#1A1A1A" stroke="#333" strokeWidth={0.5}
                              style={{ filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.3))' }} />
                            <text x={0} y={4} textAnchor="middle" dominantBaseline="middle"
                              className="text-[10px] fill-[#C4A265] select-none"
                              style={{ fontFamily: 'monospace', fontWeight: 600 }}>{label}</text>
                          </g>
                        )}
                      </g>
                    );
                  }

                  // Arc path (not full circle)
                  const x1 = _cx + _r * Math.cos(_startAngle);
                  const y1 = _cy + _r * Math.sin(_startAngle);
                  const x2 = _cx + _r * Math.cos(_endAngle);
                  const y2 = _cy + _r * Math.sin(_endAngle);
                  const largeArc = arcLen > Math.PI ? 1 : 0;
                  const d = `M ${x1} ${y1} A ${_r} ${_r} 0 ${largeArc} 1 ${x2} ${y2}`;
                  const mx = _cx + _r * Math.cos((_startAngle + _endAngle) / 2);
                  const my = _cy + _r * Math.sin((_startAngle + _endAngle) / 2);

                  return (
                    <g>
                      {/* Track ambient glow */}
                      <path d={d} fill="none" stroke="#C4A265" strokeWidth={32} opacity={0.03} strokeLinecap="round" />
                      {/* Shadow */}
                      <path d={`M ${x1} ${y1 + 5} A ${_r} ${_r} 0 ${largeArc} 1 ${x2} ${y2 + 5}`}
                        fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={18} strokeLinecap="round" />
                      {/* Outer rail */}
                      <path d={d} fill="none" stroke="#2A2A2A" strokeWidth={14} strokeLinecap="round" />
                      {/* Inner channel */}
                      <path d={d} fill="none" stroke="#1A1A1A" strokeWidth={10} strokeLinecap="round" />
                      {/* Slot groove */}
                      <path d={d} fill="none" stroke="#111" strokeWidth={4} strokeLinecap="round" />
                      {/* Magnetic strip */}
                      <path d={d} fill="none" stroke="#C4A265" strokeWidth={2} strokeLinecap="round" />
                      {/* Highlight */}
                      <path d={d} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={14} strokeLinecap="round" />
                      {/* End caps for arcs */}
                      <EndCap x={x1} y={y1} angle={_startAngle + Math.PI / 2} />
                      <EndCap x={x2} y={y2} angle={_endAngle - Math.PI / 2} />
                      {/* Label */}
                      {showLabels && label && (
                        <g transform={`translate(${mx},${my - 20})`}>
                          <rect x={-44} y={-10} width={88} height={20} rx={6}
                            fill="#1A1A1A" stroke="#333" strokeWidth={0.5}
                            style={{ filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.3))' }} />
                          <text x={0} y={4} textAnchor="middle" dominantBaseline="middle"
                            className="text-[10px] fill-[#C4A265] select-none"
                            style={{ fontFamily: 'monospace', fontWeight: 600 }}>{label}</text>
                        </g>
                      )}
                    </g>
                  );
                }

                // Standard straight track rendering
                return trackSegs.map((seg, i) => {
                  const mx = (seg.x1 + seg.x2) / 2, my = (seg.y1 + seg.y2) / 2;
                  return (
                    <g key={i}>
                      {/* Track ambient glow */}
                      <line x1={seg.x1} y1={seg.y1} x2={seg.x2} y2={seg.y2}
                        stroke="#C4A265" strokeWidth={32} strokeLinecap="round" opacity={0.03} />
                      {/* Track shadow */}
                      <line x1={seg.x1} y1={seg.y1 + 5} x2={seg.x2} y2={seg.y2 + 5}
                        stroke="rgba(0,0,0,0.4)" strokeWidth={18} strokeLinecap="round" />
                      {/* Outer rail (aluminum body) */}
                      <line x1={seg.x1} y1={seg.y1} x2={seg.x2} y2={seg.y2}
                        stroke="#2A2A2A" strokeWidth={14} strokeLinecap="round" />
                      {/* Inner channel */}
                      <line x1={seg.x1} y1={seg.y1} x2={seg.x2} y2={seg.y2}
                        stroke="#1A1A1A" strokeWidth={10} strokeLinecap="round" />
                      {/* Slot groove */}
                      <line x1={seg.x1} y1={seg.y1} x2={seg.x2} y2={seg.y2}
                        stroke="#111" strokeWidth={4} strokeLinecap="round" />
                      {/* Magnetic strip (gold) */}
                      <line x1={seg.x1} y1={seg.y1} x2={seg.x2} y2={seg.y2}
                        stroke="#C4A265" strokeWidth={2} strokeLinecap="round" />
                      {/* Rail top highlight */}
                      <line x1={seg.x1} y1={seg.y1 - 1} x2={seg.x2} y2={seg.y2 - 1}
                        stroke="rgba(255,255,255,0.06)" strokeWidth={14} strokeLinecap="round" />

                      {/* Dimension label */}
                      {showLabels && seg.label && (
                        <g transform={`translate(${mx},${my - 20})`}>
                          <rect x={-28} y={-10} width={56} height={20} rx={6}
                            fill="#1A1A1A" stroke="#333" strokeWidth={0.5}
                            style={{ filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.3))' }} />
                          <text x={0} y={4} textAnchor="middle" dominantBaseline="middle"
                            className="text-[10px] fill-[#C4A265] select-none"
                            style={{ fontFamily: 'monospace', fontWeight: 600 }}>{seg.label}</text>
                        </g>
                      )}
                    </g>
                  );
                });
              })()}

              {/* Corner joints — only for straight tracks */}
              {trackSegs.length > 1 && !trackSegs[0]?._curved && trackSegs.slice(0, -1).map((seg, i) => (
                <CornerJoint key={`c-${i}`} x={seg.x2} y={seg.y2} />
              ))}

              {/* End caps — only for straight non-rectangle tracks */}
              {config.layout !== 'rectangle' && !trackSegs[0]?._curved && trackSegs.length > 0 && (
                <>
                  <EndCap x={trackSegs[0].x1} y={trackSegs[0].y1}
                    angle={Math.atan2(trackSegs[0].y1 - trackSegs[0].y2, trackSegs[0].x1 - trackSegs[0].x2)} />
                  <EndCap x={trackSegs[trackSegs.length - 1].x2} y={trackSegs[trackSegs.length - 1].y2}
                    angle={Math.atan2(trackSegs[trackSegs.length - 1].y2 - trackSegs[trackSegs.length - 1].y1, trackSegs[trackSegs.length - 1].x2 - trackSegs[trackSegs.length - 1].x1)} />
                </>
              )}

              {/* ── PLACED FIXTURES ── */}
              {placed.map(f => {
                const state = fixtureStates[f.config_id] || { on: true, dim: globalDim };
                return <FixtureSVG key={f.config_id} f={f} isOn={state.on} dimLevel={state.dim}
                  isSelected={selectedFixture === f.config_id} isDragging={draggingId === f.config_id}
                  onSelect={id => setSelectedFixture(id)} onStartDrag={startDrag} />;
              })}

              {/* Driver box */}
              {config.drivers.length > 0 && (
                <g transform={`translate(${canvasW - 75},${canvasH - 55})`}>
                  <rect x={-32} y={-20} width={64} height={40} rx={6}
                    fill="#111" stroke="#2A2A2A" strokeWidth={1}
                    style={{ filter: 'drop-shadow(0 3px 8px rgba(0,0,0,0.4))' }} />
                  <rect x={-28} y={-16} width={56} height={32} rx={4} fill="#1A1A1A" />
                  {/* LED indicator */}
                  <circle cx={-20} cy={-8} r={2} fill="#4CAF50" opacity={0.9} />
                  <circle cx={-20} cy={-8} r={4} fill="#4CAF50" opacity={0.15} />
                  <text x={0} y={-2} textAnchor="middle" className="text-[9px] fill-[#C4A265] font-mono select-none font-bold">
                    {config.drivers[0]?.specs?.power || 'PSU'}
                  </text>
                  <text x={0} y={10} textAnchor="middle" className="text-[7px] fill-[#555] font-mono select-none">DALI DRIVER</text>
                </g>
              )}

              {/* Empty state */}
              {config.fixtures.length === 0 && !placingFixture && (
                <text x={canvasW / 2} y={canvasH / 2 + 50} textAnchor="middle"
                  className="text-[12px] fill-[#444] select-none" style={{ fontFamily: "'Inter', sans-serif" }}>
                  Add fixtures from the panel to see them here
                </text>
              )}

              {/* Ghost preview for click-to-place */}
              {placingFixture && hoverPos !== null && (() => {
                const gp = posAtDist(trackSegs, hoverPos);
                const ft = fixtureType(placingFixture);
                return (
                  <g transform={`translate(${gp.x},${gp.y})`} opacity={0.5} className="pointer-events-none">
                    <circle r={24} fill="#C4A265" opacity={0.15} />
                    <circle r={12} fill="#C4A265" opacity={0.3} />
                    {ft === 'linear' ? (
                      <rect x={-18} y={-5} width={36} height={10} rx={2} fill="#C4A265" stroke="#FFC940" strokeWidth={1} />
                    ) : (
                      <circle r={6} fill="#C4A265" stroke="#FFC940" strokeWidth={1} />
                    )}
                    <text x={0} y={-20} textAnchor="middle" className="text-[8px] fill-[#FFC940] select-none pointer-events-none"
                      style={{ fontFamily: 'monospace', fontWeight: 700 }}>
                      Click to place
                    </text>
                  </g>
                );
              })()}

              {/* Placing mode indicator */}
              {placingFixture && (
                <g>
                  <rect x={canvasW / 2 - 110} y={16} width={220} height={28} rx={14}
                    fill="#C4A265" opacity={0.9} />
                  <text x={canvasW / 2} y={34} textAnchor="middle" dominantBaseline="middle"
                    className="text-[10px] fill-white select-none pointer-events-none"
                    style={{ fontFamily: 'monospace', fontWeight: 700 }}>
                    PLACING: {placingFixture.base_code} — click on track
                  </text>
                </g>
              )}
            </svg>
            )}

            {/* Bottom info with illumination */}
            <div className="absolute bottom-0 left-0 right-0 bg-black/70 backdrop-blur-sm border-t border-[#2A2A2A] px-4 py-2 flex items-center justify-between">
              <div className="flex items-center gap-4 text-[10px] text-[#888] font-mono">
                <span>{config.layout}</span>
                <span>{config.metadata?.total_length?.toFixed(1) || 0}m</span>
                <span>{config.fixtures.length} fixtures</span>
                <span>{config.metadata?.total_wattage?.toFixed(0) || 0}W</span>
                {illumination.activeLumens > 0 && (
                  <span className="text-[#FFC940] font-bold flex items-center gap-0.5">
                    <Lightbulb className="w-3 h-3 inline" /> {illumination.activeLumens} lm active
                  </span>
                )}
              </div>
              <span className="text-[9px] text-[#C4A265] flex items-center gap-1">
                <Sparkles className="w-3 h-3" /> {placingFixture ? `Placing ${placingFixture.base_code} — click on track` : draggingId ? 'Dragging — release to place' : viewMode === '3d' ? 'Interactive 3D — orbit with mouse' : viewMode === 'perspective' ? 'Perspective tilt' : 'Drag fixtures to reposition'}
              </span>
            </div>
          </div>

          {/* ── ADD PRODUCT CATALOG (collapsible below canvas) ── */}
          <div className="mt-4">
            <button onClick={() => setShowCatalog(!showCatalog)}
              className={`w-full flex items-center justify-between px-4 py-3 rounded-xl border transition-colors duration-200 ${showCatalog ? 'border-[#C4A265] bg-[#C4A265]/5' : 'border-[#E6E6E6] bg-white hover:border-[#C4A265]/30'}`}
              data-testid="toggle-catalog-panel">
              <span className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider" style={{ fontFamily: "'Satoshi', sans-serif" }}>
                <Plus className={`w-4 h-4 transition-transform ${showCatalog ? 'rotate-45 text-[#C4A265]' : 'text-[#737373]'}`} />
                <span className={showCatalog ? 'text-[#C4A265]' : 'text-[#1A1A1A]'}>Add Products to Track</span>
              </span>
              <span className="text-[10px] text-[#737373]">{(allFixtures || []).length} available</span>
            </button>

            {showCatalog && (
              <div className="mt-2 border border-[#E6E6E6] rounded-xl p-4 bg-white shadow-[0_4px_24px_rgba(0,0,0,0.04)]"
                data-testid="catalog-panel">
                <div className="flex items-center gap-2 mb-3">
                  <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-[#BBB]" />
                    <input type="text" placeholder="Search fixtures..." value={catalogSearch}
                      onChange={e => setCatalogSearch(e.target.value)}
                      className="w-full h-8 pl-8 pr-3 text-xs border border-[#E6E6E6] rounded-lg focus:outline-none focus:border-[#C4A265]"
                      data-testid="catalog-search" />
                  </div>
                  <span className="text-[10px] text-[#737373]">{catalogItems.length} items</span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-2 max-h-60 overflow-y-auto">
                  {catalogItems.map(f => {
                    const ft2 = fixtureType(f);
                    const already = config.fixtures.filter(cf => cf.base_code === f.base_code).length;
                    return (
                      <div key={f.product_id} className="border border-[#E6E6E6] rounded-lg p-2.5 hover:border-[#C4A265]/30 transition-colors cfg-card-hover"
                        data-testid={`catalog-item-${f.base_code}`}>
                        <div className="h-12 bg-[#F5F5F5] rounded flex items-center justify-center mb-1.5">
                          {f.image ? <img src={f.image} alt="" className="max-h-full max-w-full object-contain" /> :
                            <svg width="24" height="24" viewBox="0 0 24 24">
                              {ft2 === 'spotlight' && <circle cx="12" cy="12" r="8" fill="#2A2A2A" stroke="#444" strokeWidth="1" />}
                              {ft2 === 'linear' && <rect x="2" y="8" width="20" height="8" rx="2" fill="#2A2A2A" stroke="#444" strokeWidth="1" />}
                              {ft2 !== 'spotlight' && ft2 !== 'linear' && <circle cx="12" cy="12" r="8" fill="#2A2A2A" stroke="#444" strokeWidth="1" />}
                            </svg>
                          }
                        </div>
                        <p className="text-[9px] font-bold text-[#1A1A1A] truncate">{f.base_code}</p>
                        <p className="text-[8px] text-[#999] truncate mb-1.5">{f.specs?.power || ''} {parseLumens(f) > 0 ? `${parseLumens(f)}lm` : ''}</p>
                        <div className="flex gap-1">
                          <Button size="sm" onClick={() => startPlacing(f)}
                            className="flex-1 h-6 text-[9px] rounded bg-[#C4A265] text-white hover:bg-[#C4A265]/90"
                            data-testid={`catalog-place-${f.base_code}`}>
                            Place
                          </Button>
                          <Button size="sm" variant="outline" onClick={() => addFixture(f)}
                            className="h-6 text-[9px] rounded px-2 border-[#E6E6E6]"
                            data-testid={`catalog-add-${f.base_code}`}>
                            {already > 0 ? `+1 (${already})` : '+1'}
                          </Button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* ═══ RIGHT PANEL ═══ */}
        <div className="space-y-4">
          {/* Scene Controls */}
          <div className="border border-[#E6E6E6] rounded-xl p-4 bg-white shadow-[0_4px_24px_rgba(0,0,0,0.03)]">
            <div className="flex items-center justify-between mb-3">
              <p className="text-[10px] font-bold uppercase tracking-wider text-[#737373]" style={{ fontFamily: "'Satoshi', sans-serif" }}>Scene Controls</p>
              <button onClick={() => setShowScenes(!showScenes)}
                className={`text-[9px] px-2 py-0.5 rounded-full flex items-center gap-1 transition-colors ${showScenes ? 'bg-[#C4A265] text-white' : 'bg-[#F0F0F0] text-[#737373]'}`}
                data-testid="toggle-scenes-panel">
                <Layers className="w-3 h-3" /> Scenes
              </button>
            </div>

            {/* ── Illumination Summary with Room Target ── */}
            {config.fixtures.length > 0 && (
              <div className="mb-4 p-3 rounded-lg bg-[#1A1A1A] text-white" data-testid="illumination-summary">
                <div className="flex items-center justify-between mb-2.5">
                  <div className="flex items-center gap-1.5">
                    <Lightbulb className="w-3.5 h-3.5 text-[#FFC940]" />
                    <span className="text-[9px] font-bold uppercase tracking-wider text-[#FFC940]">Illumination</span>
                  </div>
                </div>
                <div className="grid grid-cols-3 gap-2 text-center mb-3">
                  <div>
                    <p className="text-lg font-mono font-bold text-[#FFC940]">{illumination.activeLumens}</p>
                    <p className="text-[8px] text-[#666] uppercase">Active lm</p>
                  </div>
                  <div>
                    <p className="text-lg font-mono font-bold text-white">{illumination.totalLumens}</p>
                    <p className="text-[8px] text-[#666] uppercase">Total lm</p>
                  </div>
                  <div>
                    <p className="text-lg font-mono font-bold text-white">{illumination.activeCount}<span className="text-[#555] text-[10px]">/{config.fixtures.length}</span></p>
                    <p className="text-[8px] text-[#666] uppercase">Active</p>
                  </div>
                </div>
                {illumination.roomArea > 0 && (
                  <p className="text-[8px] text-[#555] mb-2">Room area: ~{illumination.roomArea}m² (UF 0.55 × MF 0.85)</p>
                )}

                {/* Avg Lux + Room Target */}
                {(() => {
                  const target = ROOM_LUX_TARGETS.find(r => r.id === roomType);
                  const targetLux = target?.lux || 500;
                  const ratio = illumination.avgLux / targetLux;
                  const statusColor = ratio >= 0.9 ? '#4CAF50' : ratio >= 0.6 ? '#FFC940' : '#FF5252';
                  const statusLabel = ratio >= 0.9 ? 'Meets standard' : ratio >= 0.6 ? 'Below target' : 'Insufficient';
                  return (
                    <div className="mb-2" data-testid="room-lux-target">
                      <div className="flex items-center gap-1.5 mb-1.5">
                        <select value={roomType} onChange={e => setRoomType(e.target.value)}
                          className="bg-[#2A2A2A] border border-[#333] text-[9px] text-white rounded px-1.5 py-0.5 focus:outline-none focus:border-[#C4A265]"
                          data-testid="room-type-select">
                          {ROOM_LUX_TARGETS.map(r => (
                            <option key={r.id} value={r.id}>{r.label} ({r.lux} lux)</option>
                          ))}
                        </select>
                      </div>
                      <div className="flex items-center justify-between text-[9px] mb-1">
                        <span className="text-[#888]">Avg <span className="text-white font-mono font-bold">{illumination.avgLux}</span> lux</span>
                        <span style={{ color: statusColor }} className="font-bold text-[8px] uppercase">{statusLabel}</span>
                      </div>
                      <div className="w-full h-2 bg-[#2A2A2A] rounded-full overflow-hidden relative">
                        <div className="h-full rounded-full transition-all duration-500"
                          style={{ width: `${Math.min(ratio * 100, 100)}%`, background: `linear-gradient(90deg, ${statusColor}88, ${statusColor})` }} />
                        {/* Target marker */}
                        <div className="absolute top-0 h-full w-0.5 bg-white/40" style={{ left: '100%', transform: 'translateX(-1px)' }} />
                      </div>
                      <div className="flex items-center justify-between mt-0.5">
                        <span className="text-[7px] text-[#555]">0 lux</span>
                        <span className="text-[7px] text-[#555]">{targetLux} lux target</span>
                      </div>
                    </div>
                  );
                })()}

                {/* Efficiency bar */}
                <div>
                  <div className="w-full h-1 bg-[#333] rounded-full overflow-hidden">
                    <div className="h-full bg-[#FFC940] rounded-full transition-all duration-300"
                      style={{ width: `${illumination.totalLumens > 0 ? (illumination.activeLumens / illumination.totalLumens) * 100 : 0}%` }} />
                  </div>
                  <p className="text-[8px] text-[#555] mt-1">{illumination.totalLumens > 0 ? Math.round((illumination.activeLumens / illumination.totalLumens) * 100) : 0}% output</p>
                </div>
              </div>
            )}

            <div className="flex items-center justify-between mb-4">
              <span className="text-xs text-[#1A1A1A] font-medium">All Lights</span>
              <button onClick={toggleAll}
                className={`relative w-10 h-5 rounded-full transition-colors duration-300 ${allOn ? 'bg-[#C4A265]' : 'bg-[#E6E6E6]'}`}
                data-testid="toggle-all-lights">
                <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white shadow transition-transform duration-300 ${allOn ? 'left-[22px]' : 'left-0.5'}`} />
              </button>
            </div>
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-xs text-[#1A1A1A] font-medium">Global Dim</span>
                <span className="text-xs font-mono text-[#C4A265]">{globalDim}%</span>
              </div>
              <input type="range" min="5" max="100" value={globalDim}
                onChange={e => applyGlobalDim(parseInt(e.target.value))}
                className="w-full h-1.5 bg-[#E6E6E6] rounded-full appearance-none cursor-pointer cfg-dim-slider"
                data-testid="global-dim-slider" />
              <div className="flex items-center justify-between mt-1 text-[9px] text-[#BBB]">
                <span className="flex items-center gap-0.5"><SunDim className="w-3 h-3" /> Low</span>
                <span className="flex items-center gap-0.5"><Sun className="w-3 h-3" /> Full</span>
              </div>
            </div>
          </div>

          {/* AI Recommend Button */}
          {askAI && (
            <div className="border border-[#E6E6E6] rounded-xl p-4 bg-white shadow-[0_4px_24px_rgba(0,0,0,0.03)]">
              <p className="text-[10px] font-bold uppercase tracking-wider text-[#737373] mb-3" style={{ fontFamily: "'Satoshi', sans-serif" }}>AI Assistant</p>
              <Button
                onClick={() => askAI(
                  `Based on the current ${config.layout} track layout (${config.metadata?.total_length?.toFixed(1) || 0}m), mounting type ${config.mountingType}, and ${config.fixtures.length} existing fixtures, recommend the optimal luminaires. Consider room illumination standards. Return structured product recommendations with SKU codes from the ILUME-DIM family.`,
                  `Family: ILUME-DIM, Available products: ${(allFixtures || []).map(f => `${f.base_code} (${f.specs?.power || ''} ${parseLumens(f)}lm ${fixtureType(f)})`).join(', ')}`,
                  true
                )}
                disabled={aiLoading}
                className="w-full h-8 text-[10px] rounded-lg bg-[#1A1A1A] text-white hover:bg-[#1A1A1A]/90 mb-2"
                data-testid="ai-recommend-btn">
                {aiLoading ? <><Loader2 className="w-3 h-3 mr-1 animate-spin" /> Analysing...</> : <><Sparkles className="w-3 h-3 mr-1" /> AI Recommend Luminaires</>}
              </Button>
              {aiTip && (
                <div className="p-2 rounded-lg bg-[#F5F5F5] border border-[#E6E6E6]">
                  <p className="text-[9px] text-[#555] leading-relaxed" data-testid="ai-tip-text">{typeof aiTip === 'string' ? aiTip : aiTip.text || JSON.stringify(aiTip)}</p>
                </div>
              )}
            </div>
          )}

          {/* Accessories Preview (live from config) */}
          {(config.connectors?.length > 0 || config.accessories?.length > 0) && (
            <div className="border border-[#E6E6E6] rounded-xl p-4 bg-white shadow-[0_4px_24px_rgba(0,0,0,0.03)]">
              <p className="text-[10px] font-bold uppercase tracking-wider text-[#737373] mb-2" style={{ fontFamily: "'Satoshi', sans-serif" }}>
                Auto-Accessories
              </p>
              <div className="space-y-1" data-testid="accessories-preview">
                {[...(config.connectors || []), ...(config.accessories || [])].map((a, i) => (
                  <div key={i} className="flex items-center justify-between px-2 py-1 rounded bg-[#F5F5F5]">
                    <span className="text-[9px] text-[#1A1A1A] font-medium truncate">{a.name?.substring(0, 40) || a.base_code}</span>
                    <span className="text-[9px] text-[#C4A265] font-mono font-bold">×{a.quantity || 1}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Compare Scenes */}
          {showScenes && (
            <div className="border border-[#C4A265]/20 rounded-xl p-4 bg-[#C4A265]/3" data-testid="scenes-panel">
              <p className="text-[10px] font-bold uppercase tracking-wider text-[#C4A265] mb-3">Compare Scenes</p>
              <p className="text-[9px] uppercase tracking-wider text-[#737373] mb-2 font-semibold">Presets</p>
              <div className="grid grid-cols-2 gap-1.5 mb-3">
                {PRESET_SCENES.map(pr => (
                  <button key={pr.name} onClick={() => loadPreset(pr)}
                    className="text-left px-2 py-1.5 rounded-lg border border-[#E6E6E6] bg-white hover:border-[#C4A265]/40 transition-colors"
                    data-testid={`preset-${pr.name.toLowerCase().replace(/\s/g, '-')}`}>
                    <span className="text-[10px] font-semibold text-[#1A1A1A] block leading-tight">{pr.name}</span>
                  </button>
                ))}
              </div>
              <p className="text-[9px] uppercase tracking-wider text-[#737373] mb-2 font-semibold">Saved</p>
              {scenes.length > 0 ? (
                <div className="space-y-1 mb-3">
                  {scenes.map((sc, i) => (
                    <div key={i} className={`flex items-center gap-2 px-2 py-1.5 rounded-lg border ${activeScene === i ? 'border-[#C4A265] bg-[#C4A265]/10' : 'border-[#E6E6E6] bg-white'}`}>
                      <button onClick={() => loadScene(i)} className="flex-1 text-left" data-testid={`load-scene-${i}`}>
                        <span className="text-[10px] font-semibold text-[#1A1A1A] truncate block">{sc.name}</span>
                      </button>
                      <button onClick={() => deleteScene(i)} className="text-[#CCC] hover:text-red-500" data-testid={`delete-scene-${i}`}>
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  ))}
                </div>
              ) : <p className="text-[9px] text-[#BBB] mb-3">No saved scenes</p>}
              <div className="flex items-center gap-1.5">
                <input type="text" placeholder="Scene name..." value={newSceneName} onChange={e => setNewSceneName(e.target.value)}
                  className="flex-1 h-7 px-2 text-[10px] border border-[#E6E6E6] rounded-md focus:outline-none focus:border-[#C4A265]"
                  data-testid="scene-name-input" />
                <Button size="sm" onClick={saveScene} disabled={!config.fixtures.length}
                  className="h-7 px-3 text-[9px] bg-[#C4A265] text-white hover:bg-[#C4A265]/90 rounded-md"
                  data-testid="save-scene-btn"><Save className="w-3 h-3 mr-1" /> Save</Button>
              </div>
            </div>
          )}

          {/* Selected Fixture Detail */}
          {selF && selState && (
            <div className="border border-[#C4A265]/30 rounded-xl p-4 bg-[#C4A265]/3" data-testid="fixture-detail-panel">
              <p className="text-[10px] font-bold uppercase tracking-wider text-[#C4A265] mb-2">Selected Fixture</p>
              <p className="text-sm font-bold text-[#1A1A1A] mb-0.5">{selF.base_code}</p>
              <p className="text-[10px] text-[#737373] mb-1 truncate">{selF.name?.substring(0, 40)}</p>
              <Badge className="bg-[#F5F5F5] text-[#737373] border-0 text-[8px] font-mono mb-3">{fixtureType(selF)}</Badge>

              {/* LUX/Lumen info */}
              {parseLumens(selF) > 0 && (
                <div className="mb-3 p-2 rounded-lg bg-[#1A1A1A]" data-testid="fixture-lux-info">
                  <div className="grid grid-cols-3 gap-1.5 text-center">
                    <div>
                      <p className="text-xs font-mono font-bold text-[#FFC940]">
                        {selState.on ? calcFixtureLux(selF, selState.dim) : 0}
                      </p>
                      <p className="text-[7px] text-[#888] uppercase">Lux</p>
                    </div>
                    <div>
                      <p className="text-xs font-mono font-bold text-white">
                        {selState.on ? Math.round(parseLumens(selF) * selState.dim / 100) : 0}
                      </p>
                      <p className="text-[7px] text-[#888] uppercase">Lumens</p>
                    </div>
                    <div>
                      <p className="text-xs font-mono font-bold text-white">
                        {parseWattage(selF) > 0 ? `${Math.round(parseWattage(selF) * selState.dim / 100)}W` : '--'}
                      </p>
                      <p className="text-[7px] text-[#888] uppercase">Power</p>
                    </div>
                  </div>
                </div>
              )}

              <div className="flex items-center justify-between mb-3">
                <span className="text-xs text-[#1A1A1A]">Power</span>
                <button onClick={() => toggleFixture(selectedFixture)}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-bold transition-colors ${selState.on ? 'bg-[#C4A265] text-white' : 'bg-[#E6E6E6] text-[#737373]'}`}
                  data-testid="fixture-power-toggle">
                  <Power className="w-3 h-3" /> {selState.on ? 'ON' : 'OFF'}
                </button>
              </div>
              {selState.on && (
                <div className="mb-3">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs text-[#1A1A1A]">Dim Level</span>
                    <span className="text-xs font-mono text-[#C4A265]">
                      {selState.dim}%
                      {parseLumens(selF) > 0 && <span className="text-[#999] ml-1">({calcFixtureLux(selF, selState.dim)} lux)</span>}
                    </span>
                  </div>
                  <input type="range" min="5" max="100" value={selState.dim}
                    onChange={e => setFixtureDim(selectedFixture, parseInt(e.target.value))}
                    className="w-full h-1.5 bg-[#E6E6E6] rounded-full appearance-none cursor-pointer cfg-dim-slider"
                    data-testid="fixture-dim-slider" />
                </div>
              )}

              {/* Position controls */}
              <div className="mb-3">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-[#1A1A1A]">Position</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <button onClick={() => nudgeFixture(selectedFixture, -15)}
                    className="h-7 w-7 flex items-center justify-center rounded-md border border-[#E6E6E6] hover:border-[#C4A265] transition-colors"
                    data-testid="nudge-left">
                    <ChevronLeft className="w-4 h-4 text-[#737373]" />
                  </button>
                  <button onClick={() => nudgeFixture(selectedFixture, -5)}
                    className="h-7 px-2 flex items-center justify-center rounded-md border border-[#E6E6E6] hover:border-[#C4A265] text-[9px] text-[#737373] transition-colors"
                    data-testid="nudge-left-fine">
                    <ChevronLeft className="w-3 h-3" />fine
                  </button>
                  <div className="flex-1 text-center text-[9px] text-[#999] font-mono">drag or nudge</div>
                  <button onClick={() => nudgeFixture(selectedFixture, 5)}
                    className="h-7 px-2 flex items-center justify-center rounded-md border border-[#E6E6E6] hover:border-[#C4A265] text-[9px] text-[#737373] transition-colors"
                    data-testid="nudge-right-fine">
                    fine<ChevronRight className="w-3 h-3" />
                  </button>
                  <button onClick={() => nudgeFixture(selectedFixture, 15)}
                    className="h-7 w-7 flex items-center justify-center rounded-md border border-[#E6E6E6] hover:border-[#C4A265] transition-colors"
                    data-testid="nudge-right">
                    <ChevronRight className="w-4 h-4 text-[#737373]" />
                  </button>
                </div>
              </div>

              {selF.specs?.power && (
                <div className="flex gap-1.5 mb-3">
                  <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[9px] font-mono">{selF.specs.power}</Badge>
                  {selF.specs?.lumen_output && <Badge className="bg-[#F5F5F5] text-[#1A1A1A] border-0 text-[9px] font-mono">{selF.specs.lumen_output}</Badge>}
                </div>
              )}
              <div className="flex gap-2">
                <Button size="sm" variant="outline" className="flex-1 h-7 text-[9px] text-red-500 border-red-200 rounded-md"
                  onClick={() => { removeItem('fixtures', selectedFixture); setSelectedFixture(null); }}
                  data-testid="remove-fixture-viz">
                  <Trash2 className="w-3 h-3 mr-1" /> Remove
                </Button>
              </div>
            </div>
          )}

          {/* Fixture List with remove buttons */}
          <div className="border border-[#E6E6E6] rounded-xl p-4 bg-white shadow-[0_4px_24px_rgba(0,0,0,0.03)]">
            <p className="text-[10px] font-bold uppercase tracking-wider text-[#737373] mb-3">
              On Track ({config.fixtures.length})
            </p>
            <div className="space-y-1 max-h-56 overflow-y-auto">
              {config.fixtures.map(f => {
                const state = fixtureStates[f.config_id] || { on: true, dim: globalDim };
                const ft2 = fixtureType(f);
                const lux = state.on ? calcFixtureLux(f, state.dim) : 0;
                const lm = parseLumens(f);
                return (
                  <div key={f.config_id}
                    className={`flex items-center gap-2 px-2 py-1.5 rounded-lg transition-colors ${selectedFixture === f.config_id ? 'bg-[#C4A265]/10 border border-[#C4A265]/30' : 'hover:bg-[#F5F5F5] border border-transparent'}`}>
                    <button onClick={() => setSelectedFixture(f.config_id)} className="flex items-center gap-2 flex-1 min-w-0 text-left">
                      <div className="w-5 h-5 flex-shrink-0 flex items-center justify-center">
                        {ft2 === 'spotlight' && <svg width="14" height="14"><circle cx="7" cy="7" r="5" fill={state.on ? '#1A1A1A' : '#BBB'} /><circle cx="7" cy="7" r="2" fill={state.on ? '#C4A265' : '#DDD'} /></svg>}
                        {ft2 === 'linear' && <svg width="14" height="14"><rect x="1" y="4" width="12" height="6" rx="1" fill={state.on ? '#1A1A1A' : '#BBB'} /><rect x="3" y="6" width="8" height="2" fill={state.on ? '#C4A265' : '#DDD'} /></svg>}
                        {ft2 !== 'spotlight' && ft2 !== 'linear' && <svg width="14" height="14"><circle cx="7" cy="7" r="5" fill={state.on ? '#1A1A1A' : '#BBB'} /></svg>}
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-[10px] font-bold text-[#1A1A1A] truncate">{f.base_code}</p>
                        <p className="text-[8px] text-[#999] truncate">
                          {f.specs?.power || parseWattage(f) > 0 ? `${parseWattage(f)}W` : ''}
                          {lm > 0 && <span className="ml-1">{Math.round(lm * state.dim / 100)}lm</span>}
                        </p>
                      </div>
                    </button>
                    <div className="flex items-center gap-1 flex-shrink-0">
                      {lux > 0 && <span className="text-[8px] font-mono text-[#C4A265] font-bold">{lux}lx</span>}
                      <span className="text-[9px] font-mono text-[#BBB] w-7 text-right">{state.dim}%</span>
                      <button
                        onClick={(e) => { e.stopPropagation(); removeItem('fixtures', f.config_id); if (selectedFixture === f.config_id) setSelectedFixture(null); }}
                        className="w-5 h-5 flex items-center justify-center rounded text-[#CCC] hover:text-red-500 hover:bg-red-50 transition-colors"
                        data-testid={`remove-fixture-${f.config_id}`}
                        title="Remove fixture">
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                );
              })}
              {!config.fixtures.length && <p className="text-[10px] text-[#BBB] text-center py-4">No fixtures yet</p>}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
