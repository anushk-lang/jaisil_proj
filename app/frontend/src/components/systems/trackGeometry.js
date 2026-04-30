/**
 * Track geometry calculation helpers for the System Visualizer.
 * Supports both straight (linear, L, U, rectangle) and curved (circle, arc) layouts.
 */

export function getTrackPath(layout, dims, W, H) {
  const pad = 80, cx = W / 2, cy = H / 2;

  // ── Curved layouts ──
  if (layout === 'full-circle' || layout === 'half-circle' || layout === 'quarter-circle' || layout === 'custom-arc') {
    return getCurvedTrackPath(layout, dims, W, H);
  }

  if (layout === 'l-shape') {
    const a1 = Math.min(400, (W - pad * 3) * 0.55), a2 = Math.min(300, (H - pad * 3) * 0.55);
    const ox = cx - a1 * 0.3, oy = cy - a2 * 0.3;
    return [
      { x1: ox, y1: oy, x2: ox + a1, y2: oy, label: `${dims.arm1 || 3}m` },
      { x1: ox + a1, y1: oy, x2: ox + a1, y2: oy + a2, label: `${dims.arm2 || 2}m` },
    ];
  }
  if (layout === 'u-shape') {
    const a1 = Math.min(250, (H - pad * 3) * 0.4), a2 = Math.min(500, (W - pad * 3) * 0.6);
    const ox = cx - a2 / 2, oy = cy - a1 * 0.4;
    return [
      { x1: ox, y1: oy + a1, x2: ox, y2: oy, label: `${dims.arm1 || 3}m` },
      { x1: ox, y1: oy, x2: ox + a2, y2: oy, label: `${dims.arm2 || 2}m` },
      { x1: ox + a2, y1: oy, x2: ox + a2, y2: oy + a1, label: `${dims.arm3 || 3}m` },
    ];
  }
  if (layout === 'rectangle') {
    const w = Math.min(600, W - pad * 3), h = Math.min(300, H - pad * 3);
    const ox = cx - w / 2, oy = cy - h / 2;
    return [
      { x1: ox, y1: oy, x2: ox + w, y2: oy, label: `${dims.length || 3}m` },
      { x1: ox + w, y1: oy, x2: ox + w, y2: oy + h, label: `${dims.width || 2}m` },
      { x1: ox + w, y1: oy + h, x2: ox, y2: oy + h, label: `${dims.length || 3}m` },
      { x1: ox, y1: oy + h, x2: ox, y2: oy, label: `${dims.width || 2}m` },
    ];
  }
  // linear (default)
  const len = Math.min(W - pad * 2, 800);
  return [{ x1: cx - len / 2, y1: cy, x2: cx + len / 2, y2: cy, label: `${dims.length || 3}m` }];
}

/**
 * Generate arc segments for curved track layouts.
 * Returns array of small line segments approximating the arc for fixture placement,
 * plus metadata for SVG rendering.
 */
function getCurvedTrackPath(layout, dims, W, H) {
  const cx = W / 2, cy = H / 2;
  const diameterMM = dims.diameter || 800;
  // Scale: fit diameter within canvas with padding
  const maxR = Math.min(W, H) * 0.35;
  const r = Math.min(maxR, diameterMM / 2 * 0.35); // visual radius in px

  let startAngle, endAngle, label;
  if (layout === 'full-circle') {
    startAngle = 0; endAngle = Math.PI * 2;
    label = `${diameterMM}mm full circle`;
  } else if (layout === 'half-circle') {
    startAngle = Math.PI; endAngle = Math.PI * 2;
    label = `${diameterMM}mm half circle`;
  } else if (layout === 'quarter-circle') {
    startAngle = Math.PI; endAngle = Math.PI * 1.5;
    label = `${diameterMM}mm quarter circle`;
  } else {
    // custom-arc
    const angle = (dims.arc_angle || 180) * (Math.PI / 180);
    startAngle = Math.PI - angle / 2;
    endAngle = Math.PI + angle / 2;
    label = `${diameterMM}mm ${dims.arc_angle || 180}° arc`;
  }

  // Generate small segments to approximate the arc
  const arcLen = Math.abs(endAngle - startAngle);
  const numSegs = Math.max(12, Math.round(arcLen / (Math.PI / 24)));
  const segs = [];
  for (let i = 0; i < numSegs; i++) {
    const a1 = startAngle + (arcLen * i) / numSegs;
    const a2 = startAngle + (arcLen * (i + 1)) / numSegs;
    segs.push({
      x1: cx + r * Math.cos(a1),
      y1: cy + r * Math.sin(a1),
      x2: cx + r * Math.cos(a2),
      y2: cy + r * Math.sin(a2),
      label: i === 0 ? label : undefined,
      _curved: true,
      _cx: cx, _cy: cy, _r: r,
      _startAngle: startAngle, _endAngle: endAngle,
    });
  }
  return segs;
}

export function segTotalLen(segs) {
  return segs.reduce((s, seg) => s + Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1), 0);
}

export function posAtDist(segs, dist) {
  let acc = 0;
  for (const seg of segs) {
    const dx = seg.x2 - seg.x1, dy = seg.y2 - seg.y1, segL = Math.hypot(dx, dy);
    if (acc + segL >= dist) {
      const t = (dist - acc) / segL;
      return { x: seg.x1 + dx * t, y: seg.y1 + dy * t, angle: Math.atan2(dy, dx) };
    }
    acc += segL;
  }
  const last = segs[segs.length - 1];
  return { x: last.x2, y: last.y2, angle: 0 };
}

export function distributeFixtures(fixtures, segs, overrides) {
  if (!fixtures.length || !segs.length) return [];
  const total = segTotalLen(segs);
  const spacing = total / (fixtures.length + 1);
  return fixtures.map((f, i) => {
    const dist = overrides[f.config_id] ?? spacing * (i + 1);
    const pos = posAtDist(segs, dist);
    return { ...f, _vx: pos.x, _vy: pos.y, _angle: pos.angle, _dist: dist };
  });
}

export function snapToTrack(segs, mx, my) {
  let bestDist = Infinity, bestTrackDist = 0, acc = 0;
  for (const seg of segs) {
    const dx = seg.x2 - seg.x1, dy = seg.y2 - seg.y1, segL = Math.hypot(dx, dy);
    if (segL === 0) { acc += segL; continue; }
    const t = Math.max(0, Math.min(1, ((mx - seg.x1) * dx + (my - seg.y1) * dy) / (segL * segL)));
    const px = seg.x1 + dx * t, py = seg.y1 + dy * t;
    const d = Math.hypot(mx - px, my - py);
    if (d < bestDist) { bestDist = d; bestTrackDist = acc + t * segL; }
    acc += segL;
  }
  return bestTrackDist;
}
