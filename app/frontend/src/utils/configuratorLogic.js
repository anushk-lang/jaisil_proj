/**
 * Smart Configurator Logic
 * Auto-calculates tracks, accessories, and driver recommendations
 * based on user dimensions and selections.
 */

/* ── Component SKU Mapping (per-family) ── */
const FAMILY_MAPS = {
  'ILUME-DIM': {
    recessed: {
      tracks: { '3': 'LBTMGA24', '2': 'LBTMGA36', '1': 'LBTMGA17' },
      endCap: 'LBTMGA37', corner90: 'LBTMGA21', cornerPlus: 'LBTMGA41', cornerT: 'LBTMGA39',
    },
    surface: {
      tracks: { '3': 'LBTMGA33', '2': 'LBTMGA27', '1': 'LBTMGA32' },
      endCap: 'LBTMGA18', corner90: 'LBTMGA35', cornerPlus: 'LBTMGA40', cornerT: 'LBTMGA38',
    },
    common: {
      straightJoiner: 'LBTMGA19', feeder: 'LBTMGA20', suspensionKit: 'LBTMGA26',
      cornerPower: 'LBTMGA22', tConnector: 'LBTMGA42', plusConnector: 'LBTMGA43',
    },
    drivers: [
      { sku: 'LBTMGA31', capacity: 100, label: '100W DALI' },
      { sku: 'LBTMGA25', capacity: 200, label: '200W DALI' },
      { sku: 'LBTMGA34', capacity: 250, label: '250W DALI' },
    ],
  },
  'OMNIA': {
    recessed: {
      tracks: { '3': 'LBMGA109', '2': 'LBMGA108', '1': 'LBMGA129' },
      endCap: 'LBMGA117', corner90: 'LBMGA112', cornerT: 'LBMGA114',
    },
    surface: {
      tracks: { '3': 'LBMGA111', '2': 'LBMGA110', '1': 'LBMGA128' },
      endCap: 'LBMGA118', corner90: 'LBMGA115',
    },
    common: {
      straightJoiner: 'LBMGA121', feeder: 'LBMGA122', suspensionKit: 'LBMGA119',
      powerJoiner: 'LBMGA123',
    },
    drivers: [
      { sku: 'LBMGA126', capacity: 100, label: '100W 48VDC' },
      { sku: 'LBMGA127', capacity: 200, label: '200W 48VDC' },
    ],
  },
  'CURVED MAGNETO': {
    curved: {
      tracks: {
        'full-circle': 'LB0860',
        'half-circle': 'LB0861',
        'quarter-circle': 'LB0862',
        'custom-arc': 'LB0862',
      },
      connector: 'LB0863',
    },
    recessed: { tracks: {} },
    surface: { tracks: {} },
    common: {
      straightJoiner: 'LB0863',
      feeder: null,
      suspensionKit: 'LB0864',
      surfaceKit: 'LB0867',
    },
    drivers: [],
    isCurved: true,
  },
};

function getComponentMap(family) {
  return FAMILY_MAPS[(family || '').toUpperCase()] || FAMILY_MAPS['ILUME-DIM'];
}

// Default for backward compatibility
const COMPONENT_MAP = FAMILY_MAPS['ILUME-DIM'];

/* ── Calculate optimal track combination for a given length ── */
export function calculateTracksForArm(lengthM, availableLengths = [3, 2, 1]) {
  const sorted = [...availableLengths].sort((a, b) => b - a);
  const result = [];
  let remaining = lengthM;

  for (const len of sorted) {
    while (remaining >= len - 0.01) {
      result.push(len);
      remaining -= len;
    }
  }

  // If there's a small remainder (< 0.5m), we can't cover it exactly
  // with standard tracks. Suggest the smallest track.
  if (remaining > 0.1) {
    result.push(1);
  }

  return result;
}

/* ── Calculate all tracks needed based on layout + dimensions ── */
export function calculateTrackBOM(layout, dimensions, mountingType, family) {
  const cmap = getComponentMap(family);

  // ── Curved track families: diameter-based, no arms ──
  if (cmap.isCurved || ['full-circle', 'half-circle', 'quarter-circle', 'custom-arc'].includes(layout)) {
    return calculateCurvedTrackBOM(layout, dimensions, mountingType, cmap);
  }

  const mt = mountingType === 'surface' ? 'surface' : 'recessed';
  const trackMap = cmap[mt]?.tracks || {};
  const arms = getArmLengths(layout, dimensions);
  const trackItems = [];
  let totalJoiners = 0;

  arms.forEach((armLength, armIdx) => {
    const segments = calculateTracksForArm(armLength);
    segments.forEach(segLen => {
      const sku = trackMap[String(segLen)];
      if (sku) {
        trackItems.push({ sku, length: segLen, arm: armIdx + 1 });
      }
    });
    // Joiners needed = segments - 1 per arm
    if (segments.length > 1) {
      totalJoiners += segments.length - 1;
    }
  });

  return { trackItems, totalJoiners, arms };
}

/* ── Curved track BOM: uses preset track shapes instead of length-based segments ── */
function calculateCurvedTrackBOM(layout, dimensions, mountingType, cmap) {
  const curvedTracks = cmap.curved?.tracks || {};
  const trackItems = [];
  let totalJoiners = 0;

  // Map layout to the correct track SKU
  const sku = curvedTracks[layout] || curvedTracks['full-circle'];
  if (sku) {
    trackItems.push({ sku, length: 1, arm: 1 });
  }

  // For custom-arc, if angle > 90 degrees we may need connector(s)
  if (layout === 'custom-arc') {
    const angle = dimensions.arc_angle || 180;
    if (angle > 90) {
      const connectorSku = cmap.curved?.connector;
      if (connectorSku) totalJoiners = Math.ceil(angle / 90) - 1;
    }
  }

  // Full circle might need 1 connector to close the loop
  if (layout === 'full-circle') {
    totalJoiners = 1;
  }

  return { trackItems, totalJoiners, arms: [] };
}

/* ── Get arm lengths from layout + dimensions ── */
function getArmLengths(layout, dimensions) {
  const { length = 0, width = 0, arm1 = 0, arm2 = 0, arm3 = 0 } = dimensions;
  switch (layout) {
    case 'linear': return [length || arm1 || 3];
    case 'l-shape': return [arm1 || length || 3, arm2 || width || 2];
    case 'u-shape': return [arm1 || 3, arm2 || width || 2, arm3 || 3];
    case 'rectangle': return [length || 3, width || 2, length || 3, width || 2];
    default: return [length || 3];
  }
}

/* ── Auto-suggest accessories ── */
export function suggestAccessories(config, allConnectors, allAccessories) {
  const cmap = getComponentMap(config.family);
  const mt = config.mountingType === 'surface' ? 'surface' : 'recessed';
  const layout = config.layout || 'linear';
  const isCurved = cmap.isCurved || ['full-circle', 'half-circle', 'quarter-circle', 'custom-arc'].includes(layout);
  const suggestions = [];

  const findBySku = (list, sku) => sku ? list.find(c => c.base_code === sku) : null;

  if (isCurved) {
    // ── Curved-specific accessories ──

    // 1. Curved connector (for joining arc sections or closing a full circle)
    const connectorCount = config._autoJoiners || 0;
    if (connectorCount > 0) {
      const connSku = cmap.curved?.connector;
      const comp = findBySku(allConnectors, connSku);
      if (comp) {
        suggestions.push({
          ...comp, quantity: connectorCount, auto: true,
          reason: `${connectorCount} curved connector(s) for ${layout} layout`,
        });
      }
    }

    // 2. Mounting kit based on mounting type
    if (config.mountingType === 'suspended') {
      const kit = findBySku(allAccessories, cmap.common?.suspensionKit);
      if (kit) {
        suggestions.push({
          ...kit, quantity: 1, auto: true,
          reason: 'Pendant mounting kit for suspended installation',
        });
      }
    } else if (config.mountingType === 'surface') {
      const kit = findBySku(allAccessories, cmap.common?.surfaceKit);
      if (kit) {
        suggestions.push({
          ...kit, quantity: 1, auto: true,
          reason: 'Surface mounting kit for ceiling installation',
        });
      }
    }

    return suggestions;
  }

  // ── Standard (straight) accessories ──

  // 1. End Caps
  const endCapCount = layout === 'rectangle' ? 0 : 2;
  if (endCapCount > 0) {
    const endCapSku = cmap[mt]?.endCap;
    const comp = findBySku(allConnectors, endCapSku);
    if (comp) {
      suggestions.push({
        ...comp, quantity: endCapCount, auto: true,
        reason: `${endCapCount} end caps to seal open track ends`,
      });
    }
  }

  // 2. Corner Connectors
  const cornerCount = { linear: 0, 'l-shape': 1, 'u-shape': 2, rectangle: 4 }[layout] || 0;
  if (cornerCount > 0) {
    const cornerSku = cmap[mt]?.corner90;
    const comp = findBySku(allConnectors, cornerSku);
    if (comp) {
      suggestions.push({
        ...comp, quantity: cornerCount, auto: true,
        reason: `${cornerCount} corner connector(s) for ${layout} turns`,
      });
    }
  }

  // 3. Straight Joiners (from track calculation)
  const joinerCount = config._autoJoiners || 0;
  if (joinerCount > 0) {
    const comp = findBySku(allConnectors, cmap.common?.straightJoiner);
    if (comp) {
      suggestions.push({
        ...comp, quantity: joinerCount, auto: true,
        reason: `${joinerCount} joiner(s) to connect track segments`,
      });
    }
  }

  // 4. Feeder Cable (always 1)
  const feederSku = cmap.common?.feeder;
  const feeder = findBySku(allAccessories, feederSku);
  if (feeder) {
    suggestions.push({
      ...feeder, quantity: 1, auto: true,
      reason: 'Power feed cable (driver to track connection)',
    });
  }

  // 5. Suspension Kits (only if suspended)
  if (config.mountingType === 'suspended') {
    const totalLength = config.metadata?.total_length || 3;
    const suspCount = Math.max(2, Math.ceil(totalLength / 1.5));
    const kit = findBySku(allAccessories, cmap.common?.suspensionKit);
    if (kit) {
      suggestions.push({
        ...kit, quantity: suspCount, auto: true,
        reason: `${suspCount} suspension kits (every ~1.5m)`,
      });
    }
  }

  return suggestions;
}

/* ── Recommend driver based on wattage ── */
export function recommendDriver(totalWattage, allDrivers, family) {
  const cmap = getComponentMap(family);
  const safeWattage = totalWattage * 1.3; // 30% headroom
  const driverList = cmap.drivers.length > 0 ? cmap.drivers : COMPONENT_MAP.drivers;
  const sorted = [...driverList].sort((a, b) => a.capacity - b.capacity);

  // If no family-specific drivers, try to match from allDrivers by wattage
  if (sorted.length === 0 && allDrivers.length > 0) {
    // Pick the first available driver
    return {
      recommended: { sku: allDrivers[0].base_code, capacity: 200, label: allDrivers[0].name },
      warning: null,
      all: [],
    };
  }
  const recommended = sorted.find(d => d.capacity >= safeWattage);
  
  if (!recommended && sorted.length > 0) {
    // Wattage exceeds all drivers — recommend the largest
    return {
      recommended: sorted[sorted.length - 1],
      warning: `Total wattage (${totalWattage.toFixed(0)}W) is high. Consider splitting into multiple driver zones.`,
      all: sorted,
    };
  }

  return {
    recommended: recommended || sorted[0],
    warning: null,
    all: sorted,
  };
}

/* ── Fixture count suggestion based on track length ── */
export function suggestFixtureCount(totalTrackLength, fixtureType = 'spot') {
  const spacingMap = {
    spot: { min: 0.6, ideal: 0.9, max: 1.2, label: 'spotlights' },
    linear: { min: 0.3, ideal: 0.6, max: 1.0, label: 'linear modules' },
    accent: { min: 0.4, ideal: 0.5, max: 0.8, label: 'accent lights' },
  };
  const spacing = spacingMap[fixtureType] || spacingMap.spot;
  return {
    min: Math.ceil(totalTrackLength / spacing.max),
    ideal: Math.ceil(totalTrackLength / spacing.ideal),
    max: Math.ceil(totalTrackLength / spacing.min),
    label: spacing.label,
  };
}
