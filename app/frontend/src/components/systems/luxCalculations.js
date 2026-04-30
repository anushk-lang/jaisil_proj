/**
 * LUX / LUMEN calculation helpers for the System Visualizer.
 */
export const MOUNTING_HEIGHT = 2.8; // meters — standard ceiling

export function parseLumens(f) {
  const raw = f.lumen_output || f.specs?.lumen_output || '';
  const m = String(raw).match(/([\d.]+)/);
  return m ? parseFloat(m[1]) : 0;
}

export function parseWattage(f) {
  const raw = f.power || f.specs?.power || f.name || '';
  const m = String(raw).match(/([\d.]+)\s*W/i);
  return m ? parseFloat(m[1]) : 0;
}

export function parseBeamAngle(f) {
  const raw = f.beam_angle || f.specs?.beam_angle || '';
  const m = String(raw).match(/([\d.]+)/);
  if (m) return parseFloat(m[1]);
  const ft = fixtureType(f);
  if (ft === 'linear') return 120;
  if (ft === 'wall-washer') return 90;
  return 36; // default spotlight
}

/** Calculate lux at floor level for a single fixture */
export function calcFixtureLux(f, dimPercent) {
  const lumens = parseLumens(f);
  if (!lumens) return 0;
  const angle = parseBeamAngle(f) * Math.PI / 180;
  const radius = MOUNTING_HEIGHT * Math.tan(angle / 2);
  const area = Math.PI * radius * radius;
  return Math.round((lumens * (dimPercent / 100)) / Math.max(area, 0.1));
}

/** Estimate room floor area from config dimensions */
export function estimateRoomArea(config) {
  const d = config.dimensions || {};
  if (config.layout === 'rectangle') {
    return (d.length || 3) * (d.width || 2);
  } else if (config.layout === 'l-shape') {
    return (d.arm1 || 3) * (d.arm2 || 2) * 1.2;
  } else if (config.layout === 'u-shape') {
    return ((d.arm1 || 3) + (d.arm3 || 3)) * (d.arm2 || 2) * 0.8;
  }
  return (d.length || 3) * 4;
}

/** Calculate total room illumination estimate */
export function calcTotalIllumination(fixtures, fixtureStates, globalDim, config) {
  const UF = 0.55;
  const MF = 0.85;
  let totalLumens = 0;
  let activeLumens = 0;
  let activeCount = 0;
  fixtures.forEach(f => {
    const lm = parseLumens(f);
    totalLumens += lm;
    const state = fixtureStates[f.config_id] || { on: true, dim: globalDim };
    if (state.on) {
      activeLumens += lm * (state.dim / 100);
      activeCount++;
    }
  });
  const roomArea = estimateRoomArea(config);
  const avgLux = roomArea > 0 ? Math.round((activeLumens * UF * MF) / roomArea) : 0;
  return { totalLumens: Math.round(totalLumens), activeLumens: Math.round(activeLumens), activeCount, avgLux, roomArea: Math.round(roomArea) };
}

/** Categorize fixture type from name */
export function fixtureType(f) {
  const n = (f.name || '').toUpperCase();
  if (/LINEAR|L\d+XW/i.test(n)) return 'linear';
  if (/WALL|WASHER/i.test(n)) return 'wall-washer';
  if (/PENDANT|HANG/i.test(n)) return 'pendant';
  return 'spotlight';
}

/** Room Type Lux Recommendations (EN 12464-1) */
export const ROOM_LUX_TARGETS = [
  { id: 'office', label: 'Office', lux: 500, icon: 'O' },
  { id: 'retail', label: 'Retail / Showroom', lux: 750, icon: 'R' },
  { id: 'gallery', label: 'Gallery / Museum', lux: 300, icon: 'G' },
  { id: 'hospitality', label: 'Hospitality', lux: 200, icon: 'H' },
  { id: 'residential', label: 'Residential', lux: 150, icon: 'L' },
  { id: 'conference', label: 'Conference', lux: 400, icon: 'C' },
];

/** Preset Scenes */
export const PRESET_SCENES = [
  { name: 'Full Bright', states: (ids) => Object.fromEntries(ids.map(id => [id, { on: true, dim: 100 }])) },
  { name: 'Task Lighting', states: (ids) => Object.fromEntries(ids.map((id, i) => [id, { on: i % 2 === 0, dim: 90 }])) },
  { name: 'Ambient Mood', states: (ids) => Object.fromEntries(ids.map(id => [id, { on: true, dim: 35 }])) },
  { name: 'Accent Focus', states: (ids) => Object.fromEntries(ids.map((id, i) => [id, { on: i === 0, dim: 100 }])) },
];
