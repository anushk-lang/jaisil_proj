/**
 * Export Utilities for BOM
 * Generate CSV and PDF exports
 */

export function generateCSVBOM(configuration) {
  const allItems = [
    ...configuration.fixtures.map(item => ({ ...item, type: 'Fixture' })),
    ...configuration.tracks.map(item => ({ ...item, type: 'Track' })),
    ...configuration.drivers.map(item => ({ ...item, type: 'Driver' })),
    ...configuration.connectors.map(item => ({ ...item, type: 'Connector' })),
    ...configuration.accessories.map(item => ({ ...item, type: 'Accessory' }))
  ];

  // CSV Header
  let csv = 'Item Type,Base Code,Product Name,Quantity,Power,Specifications\n';

  // CSV Rows
  allItems.forEach(item => {
    const specs = [];
    if (item.specs?.cct_options?.length) specs.push(`CCT: ${item.specs.cct_options.join(', ')}`);
    if (item.specs?.lumens) specs.push(`Lumens: ${item.specs.lumens}`);
    if (item.specs?.ip_rating) specs.push(`IP: ${item.specs.ip_rating}`);
    
    // Escape commas in names
    const name = (item.name || '').replace(/,/g, ';');
    const specsStr = specs.join(' | ');
    
    csv += `${item.type},${item.base_code},"${name}",${item.quantity || 1},${item.specs?.power || 'N/A'},${specsStr}\n`;
  });

  // Add summary
  csv += '\n';
  csv += `Total Items,${allItems.reduce((sum, item) => sum + (item.quantity || 1), 0)}\n`;
  csv += `Total Power,${configuration.metadata.total_wattage.toFixed(1)}W\n`;
  csv += `Total Track Length,${configuration.metadata.total_length.toFixed(1)}m\n`;
  csv += `System Family,${configuration.family}\n`;
  csv += `Generated,${new Date().toISOString()}\n`;

  return csv;
}

export function downloadCSV(configuration) {
  const csv = generateCSVBOM(configuration);
  const blob = new Blob([csv], { type: 'text/csv' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${configuration.family}_BOM_${Date.now()}.csv`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function downloadJSON(configuration) {
  const json = JSON.stringify(configuration, null, 2);
  const blob = new Blob([json], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${configuration.family}_Config_${Date.now()}.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function generateSpecSheet(configuration, familyData) {
  let spec = `# ${configuration.family} SYSTEM SPECIFICATION\n\n`;
  spec += `Generated: ${new Date().toLocaleString()}\n\n`;
  spec += `## SYSTEM SUMMARY\n`;
  spec += `- Mounting: ${configuration.mountingType || 'N/A'}\n`;
  spec += `- Layout: ${configuration.layout || 'N/A'}\n`;
  spec += `- Body Finish: ${configuration.bodyFinish || 'N/A'}\n`;
  spec += `- Total Power: ${configuration.metadata.total_wattage.toFixed(1)}W\n`;
  spec += `- Track Length: ${configuration.metadata.total_length.toFixed(1)}m\n`;
  spec += `- Total Components: ${Object.values(configuration).reduce((sum, val) => Array.isArray(val) ? sum + val.length : sum, 0)}\n\n`;
  
  spec += `## BILL OF MATERIALS\n\n`;
  
  const sections = [
    { key: 'fixtures', title: 'FIXTURES' },
    { key: 'tracks', title: 'TRACKS & MOUNTING' },
    { key: 'drivers', title: 'DRIVERS & POWER' },
    { key: 'connectors', title: 'CONNECTORS' },
    { key: 'accessories', title: 'ACCESSORIES' }
  ];
  
  sections.forEach(section => {
    if (configuration[section.key]?.length > 0) {
      spec += `### ${section.title}\n`;
      configuration[section.key].forEach((item, idx) => {
        spec += `${idx + 1}. ${item.name} (${item.base_code})\n`;
        spec += `   - Quantity: ${item.quantity || 1}\n`;
        if (item.specs?.power) spec += `   - Power: ${item.specs.power}\n`;
        if (item.selected_options && Object.keys(item.selected_options).length > 0) {
          spec += `   - Options: ${Object.entries(item.selected_options).map(([k, v]) => `${k}: ${v}`).join(', ')}\n`;
        }
      });
      spec += `\n`;
    }
  });
  
  const blob = new Blob([spec], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${configuration.family}_SpecSheet_${Date.now()}.txt`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function copyToClipboard(configuration, familyData) {
  const allItems = [
    ...configuration.fixtures.map(item => ({ ...item, type: 'Fixture' })),
    ...configuration.tracks.map(item => ({ ...item, type: 'Track' })),
    ...configuration.drivers.map(item => ({ ...item, type: 'Driver' })),
    ...configuration.connectors.map(item => ({ ...item, type: 'Connector' })),
    ...configuration.accessories.map(item => ({ ...item, type: 'Accessory' }))
  ];

  let text = `${configuration.family} System BOM\n`;
  text += `Mounting: ${configuration.mountingType || 'N/A'} | Layout: ${configuration.layout} | Finish: ${configuration.bodyFinish}\n`;
  text += `Power: ${configuration.metadata.total_wattage.toFixed(1)}W | Track: ${configuration.metadata.total_length.toFixed(1)}m\n\n`;
  allItems.forEach(item => {
    text += `[${item.type}] ${item.base_code} - ${item.name} x${item.quantity || 1}\n`;
  });

  navigator.clipboard.writeText(text).catch(err => {
    console.error('Failed to copy:', err);
  });
}
