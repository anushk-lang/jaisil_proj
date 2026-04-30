import React from 'react';

// LUMIBRIGHT Logo - Weight Gradient: LUMI (Light 350) → BRIGHT (Bold 700)
export default function Logo({ variant = 'white', className = '' }) {
  const color = variant === 'white' ? '#FFFFFF' : '#000000';
  
  return (
    <svg 
      viewBox="0 0 280 36" 
      className={className}
      xmlns="http://www.w3.org/2000/svg"
    >
      <text
        x="0"
        y="28"
        fontFamily="Satoshi, system-ui, sans-serif"
        fontSize="32"
        letterSpacing="-0.5"
        fill={color}
      >
        <tspan fontWeight="350">LUMI</tspan><tspan fontWeight="700">BRIGHT</tspan>
      </text>
    </svg>
  );
}
