/**
 * Interactive 2D Plan View / Track Builder
 * - Layout presets (Linear, L-Shape, U-Shape, Rectangle)
 * - Visual track segments with fixture placement slots
 * - Click-to-place fixtures onto tracks
 * - Real-time BOM stats
 */
import React, { useMemo } from 'react';
import { Badge } from '@/components/ui/badge';
import { Layers, Zap, Ruler } from 'lucide-react';

// Track segment rendering
function TrackSegment({ x1, y1, x2, y2, label, isVertical, fixtures, index }) {
  const length = Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2);
  const midX = (x1 + x2) / 2;
  const midY = (y1 + y2) / 2;

  return (
    <g data-testid={`track-segment-${index}`}>
      {/* Track shadow */}
      <line x1={x1} y1={y1 + 2} x2={x2} y2={y2 + 2} stroke="rgba(0,0,0,0.06)" strokeWidth="14" strokeLinecap="round" />
      {/* Track body */}
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--track-color, #2a2a2a)" strokeWidth="10" strokeLinecap="round" />
      {/* Track channel */}
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--channel-color, #444)" strokeWidth="4" strokeLinecap="round" />

      {/* Length label */}
      {label && (
        <text
          x={midX}
          y={isVertical ? midY : midY - 14}
          textAnchor="middle"
          className="text-[9px] fill-current text-muted-foreground font-mono"
          transform={isVertical ? `rotate(-90, ${midX}, ${midY})` : ''}
        >
          {label}
        </text>
      )}

      {/* Fixture slots along track */}
      {fixtures.map((fixture, idx) => {
        const t = (idx + 1) / (fixtures.length + 1);
        const fx = x1 + (x2 - x1) * t;
        const fy = y1 + (y2 - y1) * t;
        const isSpot = fixture.component_type === 'spot_light' || (fixture.name || '').toLowerCase().includes('spot');

        return (
          <g key={fixture.config_id || idx}>
            {/* Fixture glow */}
            <circle cx={fx} cy={fy} r={isSpot ? 14 : 10} fill="rgba(212,164,74,0.12)" />
            {/* Fixture body */}
            {isSpot ? (
              <circle cx={fx} cy={fy} r={7} fill="var(--track-color, #2a2a2a)" stroke="#d4a44a" strokeWidth="2" />
            ) : (
              <rect
                x={fx - (isVertical ? 4 : 16)} y={fy - (isVertical ? 16 : 4)}
                width={isVertical ? 8 : 32} height={isVertical ? 32 : 8}
                rx="3" fill="var(--track-color, #2a2a2a)" stroke="#d4a44a" strokeWidth="1.5"
              />
            )}
            {/* Fixture label */}
            <text
              x={fx} y={fy + (isVertical ? 0 : 22)}
              textAnchor="middle" dominantBaseline="middle"
              className="text-[7px] fill-current text-muted-foreground/60"
            >
              {isSpot ? 'S' : 'L'}{idx + 1}
            </text>
          </g>
        );
      })}
    </g>
  );
}

// Connector rendering
function Connector({ x, y, type }) {
  const color = "var(--track-color, #2a2a2a)";
  return (
    <g>
      <circle cx={x} cy={y} r={8} fill={color} stroke="#555" strokeWidth="1" />
      {type === 'corner' && <text x={x} y={y} textAnchor="middle" dominantBaseline="central" className="text-[7px] fill-amber-400/80 font-bold">L</text>}
      {type === 'tee' && <text x={x} y={y} textAnchor="middle" dominantBaseline="central" className="text-[7px] fill-amber-400/80 font-bold">T</text>}
      {type === 'plus' && <text x={x} y={y} textAnchor="middle" dominantBaseline="central" className="text-[7px] fill-amber-400/80 font-bold">+</text>}
      {type === 'endcap' && <circle cx={x} cy={y} r={4} fill="#555" />}
    </g>
  );
}

// Layout presets
function getLayoutGeometry(layout, trackLengths, viewBox) {
  const pad = 60;
  const w = viewBox.w - pad * 2;
  const h = viewBox.h - pad * 2;
  const cx = viewBox.w / 2;
  const cy = viewBox.h / 2;

  const totalLen = trackLengths.reduce((s, t) => s + t.lengthM, 0);

  switch (layout) {
    case 'l-shape': {
      const seg1 = w * 0.6;
      const seg2 = h * 0.5;
      return {
        segments: [
          { x1: pad, y1: cy - 20, x2: pad + seg1, y2: cy - 20, label: trackLengths[0]?.label, isVertical: false },
          { x1: pad + seg1, y1: cy - 20, x2: pad + seg1, y2: cy - 20 + seg2, label: trackLengths[1]?.label || trackLengths[0]?.label, isVertical: true },
        ],
        connectors: [
          { x: pad + seg1, y: cy - 20, type: 'corner' },
          { x: pad, y: cy - 20, type: 'endcap' },
          { x: pad + seg1, y: cy - 20 + seg2, type: 'endcap' },
        ]
      };
    }
    case 'u-shape': {
      const segH = w * 0.35;
      const segV = h * 0.45;
      return {
        segments: [
          { x1: cx - segH, y1: cy - segV / 2, x2: cx - segH, y2: cy + segV / 2, label: trackLengths[0]?.label, isVertical: true },
          { x1: cx - segH, y1: cy + segV / 2, x2: cx + segH, y2: cy + segV / 2, label: trackLengths[1]?.label || trackLengths[0]?.label, isVertical: false },
          { x1: cx + segH, y1: cy + segV / 2, x2: cx + segH, y2: cy - segV / 2, label: trackLengths[2]?.label || trackLengths[0]?.label, isVertical: true },
        ],
        connectors: [
          { x: cx - segH, y: cy + segV / 2, type: 'corner' },
          { x: cx + segH, y: cy + segV / 2, type: 'corner' },
          { x: cx - segH, y: cy - segV / 2, type: 'endcap' },
          { x: cx + segH, y: cy - segV / 2, type: 'endcap' },
        ]
      };
    }
    case 'rectangle': {
      const rw = w * 0.4;
      const rh = h * 0.35;
      return {
        segments: [
          { x1: cx - rw, y1: cy - rh, x2: cx + rw, y2: cy - rh, label: trackLengths[0]?.label, isVertical: false },
          { x1: cx + rw, y1: cy - rh, x2: cx + rw, y2: cy + rh, label: trackLengths[1]?.label || trackLengths[0]?.label, isVertical: true },
          { x1: cx + rw, y1: cy + rh, x2: cx - rw, y2: cy + rh, label: trackLengths[2]?.label || trackLengths[0]?.label, isVertical: false },
          { x1: cx - rw, y1: cy + rh, x2: cx - rw, y2: cy - rh, label: trackLengths[3]?.label || trackLengths[0]?.label, isVertical: true },
        ],
        connectors: [
          { x: cx - rw, y: cy - rh, type: 'corner' },
          { x: cx + rw, y: cy - rh, type: 'corner' },
          { x: cx + rw, y: cy + rh, type: 'corner' },
          { x: cx - rw, y: cy + rh, type: 'corner' },
        ]
      };
    }
    default: { // linear
      const trackW = Math.min(w, totalLen > 0 ? totalLen * 80 : w * 0.8);
      return {
        segments: [
          { x1: cx - trackW / 2, y1: cy, x2: cx + trackW / 2, y2: cy, label: `${totalLen}m total`, isVertical: false },
        ],
        connectors: [
          { x: cx - trackW / 2, y: cy, type: 'endcap' },
          { x: cx + trackW / 2, y: cy, type: 'endcap' },
        ]
      };
    }
  }
}

export default function PlanView2D({ configuration, familyData }) {
  const { fixtures = [], tracks = [] } = configuration;
  const layout = configuration.layout || 'linear';
  const bodyFinish = configuration.bodyFinish || 'black';
  const hasItems = fixtures.length > 0 || tracks.length > 0;
  const totalWattage = configuration.metadata?.total_wattage || 0;
  const totalLength = configuration.metadata?.total_length || 0;

  const viewBox = { w: 600, h: 400 };

  // Build track length data
  const trackLengths = useMemo(() => {
    return tracks.map(t => {
      const match = (t.name || '').match(/(\d+)\s*M/i);
      const len = match ? parseInt(match[1]) : 1;
      return { lengthM: len * (t.quantity || 1), label: `${len}M` };
    });
  }, [tracks]);

  const geo = useMemo(() => getLayoutGeometry(layout, trackLengths, viewBox), [layout, trackLengths]);

  // Distribute fixtures across segments
  const fixturesPerSegment = useMemo(() => {
    const result = geo.segments.map(() => []);
    fixtures.forEach((f, i) => {
      const segIdx = i % geo.segments.length;
      const qty = f.quantity || 1;
      for (let q = 0; q < qty; q++) {
        result[segIdx].push(f);
      }
    });
    return result;
  }, [fixtures, geo.segments]);

  const trackColor = bodyFinish === 'white' ? '#e8e8e0' : '#2a2a2a';
  const channelColor = bodyFinish === 'white' ? '#d5d5c8' : '#444';

  if (!hasItems) {
    return (
      <div className="w-full max-w-3xl p-12 text-center border border-border bg-white" data-testid="plan-view-empty">
        <Layers className="w-14 h-14 mx-auto mb-4 text-muted-foreground/20" />
        <h3 className="text-base font-semibold tracking-tight mb-1.5" style={{ fontFamily: "'Satoshi', sans-serif" }}>System Visualization</h3>
        <p className="text-sm text-muted-foreground mb-4">
          Configure your system to see the layout preview
        </p>
        <div className="flex justify-center gap-5 text-xs text-muted-foreground/50">
          <span>Select mounting</span>
          <span>&rarr;</span>
          <span>Add tracks</span>
          <span>&rarr;</span>
          <span>Place fixtures</span>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full max-w-3xl overflow-hidden border border-border bg-white" data-testid="plan-view-2d">
      {/* Stats bar */}
      <div className="flex items-center gap-4 px-5 py-2.5 border-b border-border">
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Ruler className="w-3.5 h-3.5" />
          <span className="font-mono">{totalLength.toFixed(1)}m</span>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Zap className="w-3.5 h-3.5" />
          <span className="font-mono">{totalWattage.toFixed(0)}W</span>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Layers className="w-3.5 h-3.5" />
          <span>{fixtures.length} module{fixtures.length !== 1 ? 's' : ''}</span>
        </div>
        <Badge variant="outline" className="ml-auto text-[10px] capitalize">{layout}</Badge>
        <Badge variant="outline" className="text-[10px] capitalize">{bodyFinish}</Badge>
      </div>

      {/* Canvas */}
      <div className="bg-white relative">
        {/* Grid pattern */}
        <svg
          viewBox={`0 0 ${viewBox.w} ${viewBox.h}`}
          className="w-full"
          style={{
            '--track-color': trackColor,
            '--channel-color': channelColor,
          }}
        >
          <defs>
            <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
              <path d="M 20 0 L 0 0 0 20" fill="none" stroke="currentColor" strokeWidth="0.3" className="text-neutral-100 dark:text-neutral-800" />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#grid)" />

          {/* Mounting type label */}
          <text x="16" y="24" className="text-[10px] fill-current text-muted-foreground/40 font-mono uppercase">
            {configuration.mountingType || 'mounting'} mount &bull; {layout} layout
          </text>

          {/* Track segments */}
          {geo.segments.map((seg, i) => (
            <TrackSegment
              key={i}
              index={i}
              {...seg}
              fixtures={fixturesPerSegment[i] || []}
            />
          ))}

          {/* Connectors */}
          {geo.connectors.map((conn, i) => (
            <Connector key={i} {...conn} />
          ))}

          {/* Driver indicator */}
          {configuration.drivers?.length > 0 && (
            <g>
              <rect x={viewBox.w - 90} y={viewBox.h - 40} width="74" height="24" rx="4" fill="var(--track-color, #2a2a2a)" stroke="#666" strokeWidth="0.5" />
              <text x={viewBox.w - 53} y={viewBox.h - 25} textAnchor="middle" className="text-[8px] fill-amber-400 font-mono">
                {configuration.drivers.reduce((s, d) => {
                  const m = (d.name || '').match(/(\d+)W/);
                  return s + (m ? parseInt(m[1]) : 0) * (d.quantity || 1);
                }, 0)}W DRIVER
              </text>
            </g>
          )}
        </svg>
      </div>
    </div>
  );
}
