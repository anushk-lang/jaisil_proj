import React from 'react';

/**
 * MainBrandLogo Component
 * 
 * Renders "LUMIBRIGHT" with the signature dual-weight typography:
 * - "LUMI" part: thin font-weight (300)
 * - "BRIGHT" part: bold font-weight (700)
 * 
 * This maintains brand consistency across all pages.
 * 
 * Usage:
 *   <MainBrandLogo />
 *   <MainBrandLogo className="text-4xl" />
 */
export default function MainBrandLogo({ className = '', style = {} }) {
  return (
    <span className={className} style={style}>
      <span style={{ fontWeight: 300, display: 'inline' }}>LUMI</span>
      <span style={{ fontWeight: 700, display: 'inline' }}>BRIGHT</span>
    </span>
  );
}
