/**
 * SVG fixture rendering components for the System Visualizer.
 */
import React from 'react';
import { parseLumens, calcFixtureLux, fixtureType } from './luxCalculations';

export function SpotlightSVG({ isOn, dim, isSelected, isDragging }) {
  const glow = isOn ? dim / 100 : 0;
  return (
    <g>
      <rect x={-3.5} y={-9} width={7} height={9} rx={1.5} fill="#333" />
      <rect x={-2} y={-8} width={4} height={2} rx={0.5} fill="#C4A265" opacity={0.6} />
      <circle r={12} fill="#222" stroke={isSelected ? '#C4A265' : isDragging ? '#4CAF50' : '#333'} strokeWidth={isSelected || isDragging ? 2.5 : 1.2} />
      <circle r={10.5} fill="none" stroke="#3A3A3A" strokeWidth={1.2} />
      <circle r={10.5} fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth={0.5} />
      <circle r={7.5} fill="#282828" stroke="#333" strokeWidth={0.5} />
      {[0, 45, 90, 135, 180, 225, 270, 315].map(a => (
        <line key={a} x1={0} y1={-7.5} x2={0} y2={-5.5}
          transform={`rotate(${a})`} stroke="#333" strokeWidth={0.5} />
      ))}
      <circle r={4} fill={isOn ? `rgba(255,201,64,${0.3 + glow * 0.7})` : '#1A1A1A'} />
      {isOn && <circle r={5} fill="#FFC940" opacity={glow * 0.15} />}
      <circle r={2.2} fill={isOn ? `rgba(255,230,150,${glow})` : '#222'} />
      {[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330].map(a => (
        <line key={a} x1={0} y1={-12} x2={0} y2={-10.2}
          transform={`rotate(${a})`} stroke="#2A2A2A" strokeWidth={0.7} />
      ))}
      {isOn && <circle r={1.3} fill="#FFC940" className="cfg-power-glow" />}
      <g transform="translate(0, 16)" opacity={0.4}>
        <path d="M-5,-3 L-6,0 L-5,5 L5,5 L6,0 L5,-3 Z" fill="#222" stroke="#333" strokeWidth={0.3} />
        <line x1={-4} y1={-3} x2={4} y2={-3} stroke="#C4A265" strokeWidth={0.5} />
      </g>
    </g>
  );
}

export function LinearSVG({ isOn, dim, isSelected, isDragging }) {
  const glow = isOn ? dim / 100 : 0;
  const w = 50, h = 11;
  return (
    <g>
      {[-18, 18].map(dx => (
        <g key={dx}>
          <rect x={dx - 2.5} y={-7} width={5} height={7} rx={1} fill="#333" />
          <rect x={dx - 1.5} y={-6} width={3} height={2} rx={0.5} fill="#C4A265" opacity={0.5} />
        </g>
      ))}
      <rect x={-w / 2} y={0} width={w} height={h} rx={2.5}
        fill="#222" stroke={isSelected ? '#C4A265' : isDragging ? '#4CAF50' : '#333'}
        strokeWidth={isSelected || isDragging ? 2.5 : 1.2} />
      <rect x={-w / 2 + 1} y={0.5} width={w - 2} height={1.5} rx={0.5} fill="rgba(255,255,255,0.03)" />
      <rect x={-w / 2 + 3} y={2} width={w - 6} height={h - 4} rx={1.5} fill="#282828" stroke="#333" strokeWidth={0.3} />
      <rect x={-w / 2 + 5} y={3.5} width={w - 10} height={3.5} rx={1}
        fill={isOn ? `rgba(255,201,64,${0.25 + glow * 0.5})` : '#1A1A1A'} />
      {isOn && <rect x={-w / 2 + 5} y={3} width={w - 10} height={5} rx={1.5} fill="#FFC940" opacity={glow * 0.1} />}
      {isOn && [-20, -14, -8, -2, 4, 10, 16, 20].map(dx => (
        <circle key={dx} cx={dx} cy={5.2} r={0.9}
          fill={`rgba(255,230,150,${0.5 + glow * 0.5})`} />
      ))}
      {[-1, 1].map(side => (
        <g key={side}>
          <rect x={side > 0 ? w / 2 - 1.5 : -w / 2 - 0.5} y={0.5} width={2} height={h - 1} rx={0.8} fill="#2A2A2A" stroke="#333" strokeWidth={0.3} />
        </g>
      ))}
      <g transform={`translate(0, ${h + 5})`} opacity={0.35}>
        <rect x={-w / 2 + 5} y={0} width={w - 10} height={4} rx={1} fill="#222" stroke="#333" strokeWidth={0.3} />
        <rect x={-w / 2 + 7} y={1} width={w - 14} height={1.5} rx={0.5} fill={isOn ? '#FFC940' : '#1A1A1A'} opacity={0.5} />
      </g>
    </g>
  );
}

export function WallWasherSVG({ isOn, dim, isSelected, isDragging }) {
  const glow = isOn ? dim / 100 : 0;
  return (
    <g>
      <rect x={-3.5} y={-8} width={7} height={8} rx={1.5} fill="#333" />
      <circle cx={0} cy={-2} r={2} fill="#2A2A2A" stroke="#333" strokeWidth={0.5} />
      <circle cx={0} cy={-2} r={0.8} fill="#C4A265" opacity={0.6} />
      <ellipse rx={15} ry={9} fill="#222" stroke={isSelected ? '#C4A265' : isDragging ? '#4CAF50' : '#333'}
        strokeWidth={isSelected || isDragging ? 2.5 : 1.2} />
      <ellipse rx={14} ry={8} fill="none" stroke="rgba(255,255,255,0.03)" strokeWidth={0.5} />
      <ellipse rx={11} ry={6} fill="#282828" stroke="#333" strokeWidth={0.3} />
      <ellipse rx={9} ry={4} fill={isOn ? `rgba(255,201,64,${0.2 + glow * 0.5})` : '#1A1A1A'} />
      {isOn && <ellipse rx={10} ry={5} fill="#FFC940" opacity={glow * 0.08} />}
      {isOn && [-6, -2, 2, 6].map(dx => (
        <circle key={dx} cx={dx} cy={0} r={1.3} fill={`rgba(255,230,150,${glow})`} />
      ))}
      <path d="M0,6 L-3,9 L3,9 Z" fill="#333" opacity={0.5} />
      <g transform="translate(0, 14)" opacity={0.35}>
        <ellipse rx={8} ry={3} fill="#222" stroke="#333" strokeWidth={0.3} />
        <path d="M-6,0 L0,4 L6,0" fill="none" stroke={isOn ? '#FFC940' : '#444'} strokeWidth={0.5} opacity={0.6} />
      </g>
    </g>
  );
}

export function FixtureSVG({ f, isOn, dimLevel, isSelected, isDragging, onSelect, onStartDrag }) {
  const x = f._vx, y = f._vy;
  const ft = fixtureType(f);
  const lumens = parseLumens(f);
  const lux = calcFixtureLux(f, dimLevel);
  const luxFactor = lumens > 0 ? Math.min(lumens / 600, 2.2) : 1;
  const coneLen = (45 + dimLevel * 0.4) * luxFactor;
  const lightColor = '#FFC940';

  return (
    <g transform={`translate(${x},${y})`}
      className={`cfg-fixture-group ${isDragging ? 'cursor-grabbing' : 'cursor-grab'}`}
      data-testid={`viz-fixture-${f.base_code}`}>
      {isOn && lumens > 0 && (
        <g style={{ opacity: (dimLevel / 110) * Math.min(luxFactor, 1.6) }}>
          <defs>
            <radialGradient id={`glow-${f.config_id}`} cx="50%" cy="15%" r="85%">
              <stop offset="0%" stopColor={lightColor} stopOpacity={0.65 * (dimLevel / 100) * Math.min(luxFactor, 1.4)} />
              <stop offset="30%" stopColor={lightColor} stopOpacity={0.3 * (dimLevel / 100)} />
              <stop offset="65%" stopColor="#FFA500" stopOpacity={0.08 * (dimLevel / 100)} />
              <stop offset="100%" stopColor="#FFA500" stopOpacity={0} />
            </radialGradient>
            <radialGradient id={`floor-spot-${f.config_id}`} cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={lightColor} stopOpacity={0.25 * (dimLevel / 100) * Math.min(luxFactor, 1.2)} />
              <stop offset="40%" stopColor={lightColor} stopOpacity={0.08 * (dimLevel / 100)} />
              <stop offset="100%" stopColor={lightColor} stopOpacity={0} />
            </radialGradient>
          </defs>
          {ft === 'linear' ? (
            <>
              <ellipse cx={0} cy={coneLen * 0.55 + 12} rx={38 * luxFactor} ry={coneLen * 0.55}
                fill={`url(#glow-${f.config_id})`} className="cfg-light-cone" />
              <ellipse cx={0} cy={coneLen * 0.8 + 20} rx={45 * luxFactor} ry={coneLen * 0.15}
                fill={`url(#floor-spot-${f.config_id})`} />
            </>
          ) : ft === 'wall-washer' ? (
            <>
              <ellipse cx={0} cy={coneLen * 0.45 + 10} rx={coneLen * 0.6} ry={coneLen * 0.38}
                fill={`url(#glow-${f.config_id})`} className="cfg-light-cone" />
              <ellipse cx={0} cy={coneLen * 0.7 + 16} rx={coneLen * 0.5} ry={coneLen * 0.12}
                fill={`url(#floor-spot-${f.config_id})`} />
            </>
          ) : (
            <>
              <polygon
                points={`${-3.5},12 ${-coneLen * 0.38},${coneLen} ${coneLen * 0.38},${coneLen} ${3.5},12`}
                fill={`url(#glow-${f.config_id})`} className="cfg-light-cone" />
              <polygon
                points={`${-6},14 ${-coneLen * 0.48},${coneLen * 1.05} ${coneLen * 0.48},${coneLen * 1.05} ${6},14`}
                fill={lightColor} opacity={0.02 * (dimLevel / 100) * luxFactor} />
              <ellipse cx={0} cy={coneLen + 8} rx={coneLen * 0.35} ry={coneLen * 0.14}
                fill={`url(#floor-spot-${f.config_id})`} />
              <ellipse cx={0} cy={coneLen + 8} rx={coneLen * 0.25} ry={coneLen * 0.08}
                fill="none" stroke={lightColor} strokeWidth={0.5}
                opacity={0.12 * (dimLevel / 100) * Math.min(luxFactor, 1.2)} />
            </>
          )}
        </g>
      )}

      <g className="cfg-magnetic-attach">
        <rect x={-4} y={-3} width={8} height={3} rx={0.5} fill="#C4A265" opacity={0.9} />
        <rect x={-2} y={-2.5} width={1} height={2} fill="#DAB977" />
        <rect x={1} y={-2.5} width={1} height={2} fill="#DAB977" />
      </g>

      <g onMouseDown={(e) => { e.stopPropagation(); e.preventDefault(); onStartDrag(f.config_id); }}
         style={{ cursor: isDragging ? 'grabbing' : 'grab' }}>
        {ft === 'spotlight' && <SpotlightSVG isOn={isOn} dim={dimLevel} isSelected={isSelected} isDragging={isDragging} />}
        {ft === 'linear' && <LinearSVG isOn={isOn} dim={dimLevel} isSelected={isSelected} isDragging={isDragging} />}
        {ft === 'wall-washer' && <WallWasherSVG isOn={isOn} dim={dimLevel} isSelected={isSelected} isDragging={isDragging} />}
        {ft !== 'spotlight' && ft !== 'linear' && ft !== 'wall-washer' && (
          <SpotlightSVG isOn={isOn} dim={dimLevel} isSelected={isSelected} isDragging={isDragging} />
        )}
      </g>

      {isOn && lux > 0 && (
        <g transform={`translate(0, ${ft === 'linear' ? 18 : 16})`}>
          <rect x={-18} y={-7} width={36} height={14} rx={7} fill="#1A1A1A" opacity={0.85} />
          <text x={0} y={2} textAnchor="middle" dominantBaseline="middle"
            className="select-none pointer-events-none"
            style={{ fontSize: '7.5px', fill: '#FFC940', fontFamily: 'monospace', fontWeight: 700 }}>
            {lux} lux
          </text>
        </g>
      )}

      <text x={0} y={-16} textAnchor="middle"
        className="text-[7px] fill-[#666] select-none pointer-events-none"
        style={{ fontFamily: 'monospace', letterSpacing: '0.04em' }}>{f.base_code}</text>
    </g>
  );
}

export function CornerJoint({ x, y }) {
  return (
    <g transform={`translate(${x},${y})`}>
      <circle r={9} fill="#111" stroke="#333" strokeWidth={0.8} />
      <circle r={6} fill="#1A1A1A" />
      <circle r={3} fill="#C4A265" />
      <circle r={1.2} fill="#DAB977" />
    </g>
  );
}

export function EndCap({ x, y, angle }) {
  return (
    <g transform={`translate(${x},${y}) rotate(${(angle || 0) * 180 / Math.PI})`}>
      <rect x={-5} y={-7} width={10} height={14} rx={3} fill="#222" stroke="#333" strokeWidth={0.5} />
      <rect x={-3} y={-5} width={6} height={10} rx={2} fill="#1A1A1A" />
    </g>
  );
}
