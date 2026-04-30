import React from 'react';

// CCT Color Swatch Component
export const CCTSwatch = ({ value }) => {
  // Map CCT values to color representations
  const getCCTColor = (cct) => {
    if (!cct) return { bg: '#gray', label: 'N/A' };
    
    const cctStr = String(cct).toUpperCase();
    
    // Very warm (2700K)
    if (cctStr.includes('2700') || cctStr.includes('927') || cctStr.includes('827')) {
      return { 
        bg: 'linear-gradient(135deg, #FFA500 0%, #FFB84D 100%)',
        border: '#FF8C00',
        label: '2700K',
        textColor: '#7C3C00'
      };
    }
    
    // Warm (3000K)
    if (cctStr.includes('3000') || cctStr.includes('930') || cctStr.includes('830')) {
      return { 
        bg: 'linear-gradient(135deg, #FFD700 0%, #FFE066 100%)',
        border: '#FFC700',
        label: '3000K',
        textColor: '#806600'
      };
    }
    
    // Neutral (4000K)
    if (cctStr.includes('4000') || cctStr.includes('940') || cctStr.includes('840')) {
      return { 
        bg: 'linear-gradient(135deg, #F5F5DC 0%, #FFFFFF 100%)',
        border: '#D4D4C8',
        label: '4000K',
        textColor: '#505050'
      };
    }
    
    // Cool (5000K)
    if (cctStr.includes('5000') || cctStr.includes('950') || cctStr.includes('850')) {
      return { 
        bg: 'linear-gradient(135deg, #E0F2FF 0%, #F0F8FF 100%)',
        border: '#B0D4FF',
        label: '5000K',
        textColor: '#1E4B7C'
      };
    }
    
    // Very cool (6000K)
    if (cctStr.includes('6000') || cctStr.includes('960') || cctStr.includes('860')) {
      return { 
        bg: 'linear-gradient(135deg, #B0D4FF 0%, #D6E9FF 100%)',
        border: '#7EB8FF',
        label: '6000K',
        textColor: '#0A3A6B'
      };
    }
    
    // Daylight (6500K)
    if (cctStr.includes('6500') || cctStr.includes('965') || cctStr.includes('865')) {
      return { 
        bg: 'linear-gradient(135deg, #87CEEB 0%, #A8D8F0 100%)',
        border: '#5AADDB',
        label: '6500K',
        textColor: '#003366'
      };
    }
    
    // Tunable
    if (cctStr.includes('TUNABLE') || cctStr.includes('TW') || cctStr.includes('9TW')) {
      return { 
        bg: 'linear-gradient(90deg, #FFA500 0%, #FFE066 50%, #87CEEB 100%)',
        border: '#7C7C7C',
        label: 'Tunable',
        textColor: '#333333'
      };
    }
    
    // RGB (16.7 million colors)
    if (cctStr.includes('RGB') && !cctStr.includes('RGBW')) {
      return { 
        bg: 'conic-gradient(from 0deg, #FF0000 0deg 120deg, #00FF00 120deg 240deg, #0000FF 240deg 360deg)',
        border: '#666666',
        label: 'RGB',
        textColor: '#1F2937'
      };
    }
    
    // RGBW (RGB + White)
    if (cctStr.includes('RGBW')) {
      return { 
        bg: 'conic-gradient(from 0deg, #FF0000 0deg 90deg, #00FF00 90deg 180deg, #0000FF 180deg 270deg, #FFE5B4 270deg 360deg)',
        border: '#666666',
        label: 'RGBW',
        textColor: '#1F2937'
      };
    }
    
    // Default
    return { 
      bg: '#E5E7EB',
      border: '#9CA3AF',
      label: value,
      textColor: '#374151'
    };
  };
  
  const colorData = getCCTColor(value);
  
  return (
    <div className="inline-flex items-center gap-2" data-testid={`cct-swatch-${value}`}>
      <div 
        className="w-8 h-8 rounded-full border-2 shadow-sm flex-shrink-0"
        style={{ 
          background: colorData.bg,
          borderColor: colorData.border 
        }}
        title={`Color Temperature: ${colorData.label}`}
      />
      <span className="text-xs font-medium" style={{ color: colorData.textColor }}>
        {colorData.label}
      </span>
    </div>
  );
};

// Finish/Color Swatch Component
export const FinishSwatch = ({ value }) => {
  // Map finish names to visual representations
  const getFinishStyle = (finish) => {
    if (!finish) return { bg: '#gray', label: 'N/A' };
    
    const finishStr = String(finish).toUpperCase();
    
    // Stainless Steel finishes
    if (finishStr.includes('STAINLESS') || finishStr.includes('SSS') || finishStr.includes('STEEL')) {
      return {
        bg: 'linear-gradient(135deg, #A8A8A8 0%, #D1D1D1 50%, #B8B8B8 100%)',
        border: '#888888',
        label: 'Stainless',
        pattern: null,
        textColor: '#4B5563'
      };
    }
    
    // Silver finishes (SLV - Anodized Aluminum)
    if (finishStr.includes('SILVER') || finishStr.includes('SLV')) {
      return {
        bg: 'linear-gradient(135deg, #C0C0C0 0%, #E8E8E8 50%, #D3D3D3 100%)',
        border: '#999999',
        label: 'Silver',
        pattern: null,
        textColor: '#374151'
      };
    }
    
    // White finishes
    if (finishStr.includes('WHITE') || finishStr.includes('WWH') || finishStr.includes('PAW')) {
      return {
        bg: '#FFFFFF',
        border: '#D1D5DB',
        label: 'White',
        pattern: null,
        textColor: '#374151'
      };
    }
    
    // Black finishes
    if (finishStr.includes('BLACK') || finishStr.includes('WBK') || finishStr.includes('PAB')) {
      return {
        bg: '#1F2937',
        border: '#111827',
        label: 'Black',
        pattern: null,
        textColor: '#111827'
      };
    }
    
    // Golden/Brass finishes
    if (finishStr.includes('GOLDEN') || finishStr.includes('WGL') || finishStr.includes('BRASS') || finishStr.includes('GOLD')) {
      return {
        bg: 'linear-gradient(135deg, #FFD700 0%, #FFA500 50%, #FFD700 100%)',
        border: '#DAA520',
        label: 'Gold',
        pattern: null,
        textColor: '#B8860B'
      };
    }
    
    // Silver finishes
    if (finishStr.includes('SILVER') || finishStr.includes('WSI') || finishStr.includes('CHROME')) {
      return {
        bg: 'linear-gradient(135deg, #C0C0C0 0%, #E8E8E8 50%, #C0C0C0 100%)',
        border: '#A8A8A8',
        label: 'Silver',
        pattern: null,
        textColor: '#6B7280'
      };
    }
    
    // RAL colors
    if (finishStr.includes('RAL 9003')) {
      return {
        bg: '#F4F4F4',
        border: '#D1D5DB',
        label: 'RAL 9003',
        pattern: null,
        textColor: '#6B7280'
      };
    }
    
    // Sand finishes
    if (finishStr.includes('SAND')) {
      return {
        bg: 'linear-gradient(135deg, #C2B280 0%, #D4C5A9 100%)',
        border: '#A89968',
        label: 'Sand',
        pattern: 'dots',
        textColor: '#78674A'
      };
    }
    
    // Combo finishes (e.g., White+Black)
    if (finishStr.includes('+') || finishStr.includes('&')) {
      return {
        bg: 'linear-gradient(90deg, #FFFFFF 0%, #FFFFFF 50%, #1F2937 50%, #1F2937 100%)',
        border: '#6B7280',
        label: 'Dual',
        pattern: null,
        textColor: '#374151'
      };
    }
    
    // Default
    return {
      bg: '#E5E7EB',
      border: '#9CA3AF',
      label: finish.substring(0, 10),
      pattern: null,
      textColor: '#374151'
    };
  };
  
  const finishData = getFinishStyle(value);
  
  return (
    <div className="inline-flex items-center gap-2" data-testid={`finish-swatch-${value}`}>
      <div 
        className="w-8 h-8 rounded border-2 shadow-sm flex-shrink-0 relative"
        style={{ 
          background: finishData.bg,
          borderColor: finishData.border 
        }}
        title={`Finish: ${finishData.label}`}
      >
        {finishData.pattern === 'dots' && (
          <div className="absolute inset-0 opacity-20" style={{
            backgroundImage: 'radial-gradient(circle, #000 1px, transparent 1px)',
            backgroundSize: '4px 4px'
          }} />
        )}
      </div>
      <span className="text-xs font-medium text-gray-700">
        {finishData.label}
      </span>
    </div>
  );
};

// Beam Angle Visual Indicator
export const BeamAngleIndicator = ({ value }) => {
  if (!value) return null;
  
  const angle = parseInt(String(value).replace(/[^0-9]/g, ''));
  if (isNaN(angle)) return null;
  
  // Determine width based on angle (narrow to wide)
  const getWidth = (angle) => {
    if (angle <= 15) return 'w-4';
    if (angle <= 30) return 'w-6';
    if (angle <= 45) return 'w-8';
    if (angle <= 60) return 'w-10';
    return 'w-12';
  };
  
  return (
    <div className="inline-flex items-center gap-2" data-testid={`beam-angle-${value}`}>
      <div className="relative h-8 flex items-end justify-center">
        <div 
          className={`${getWidth(angle)} bg-gradient-to-t from-yellow-400 to-transparent opacity-60`}
          style={{
            height: '100%',
            clipPath: 'polygon(50% 0%, 0% 100%, 100% 100%)'
          }}
          title={`Beam Angle: ${angle}°`}
        />
      </div>
      <span className="text-xs font-medium text-gray-700">
        {angle}°
      </span>
    </div>
  );
};

// Dimming Control Visual Indicator
export const DimmingIndicator = ({ value }) => {
  if (!value) return <span className="text-xs text-gray-500">N/A</span>;
  
  const valueStr = String(value).toUpperCase();
  
  const getDimmingStyle = (dimming) => {
    // DALI Protocol
    if (dimming.includes('DALI')) {
      return {
        icon: '⚡',
        bg: 'linear-gradient(135deg, #3B82F6 0%, #60A5FA 100%)',
        border: '#2563EB',
        label: 'DALI',
        description: 'Digital Addressable Lighting Interface',
        textColor: '#1E40AF'
      };
    }
    
    // DMX Protocol
    if (dimming.includes('DMX')) {
      return {
        icon: '🎭',
        bg: 'linear-gradient(135deg, #8B5CF6 0%, #A78BFA 100%)',
        border: '#7C3AED',
        label: 'DMX',
        description: 'DMX512 Protocol',
        textColor: '#5B21B6'
      };
    }
    
    // 0-10V Dimming
    if (dimming.includes('0-10V') || dimming.includes('010V')) {
      return {
        icon: '🔆',
        bg: 'linear-gradient(135deg, #10B981 0%, #34D399 100%)',
        border: '#059669',
        label: '0-10V',
        description: 'Analog Dimming',
        textColor: '#047857'
      };
    }
    
    // PWM Dimming
    if (dimming.includes('PWM')) {
      return {
        icon: '📊',
        bg: 'linear-gradient(135deg, #F59E0B 0%, #FBBF24 100%)',
        border: '#D97706',
        label: 'PWM',
        description: 'Pulse Width Modulation',
        textColor: '#B45309'
      };
    }
    
    // Standard (On/Off)
    if (dimming.includes('STD') || dimming.includes('STANDARD') || dimming.includes('ON/OFF')) {
      return {
        icon: '💡',
        bg: 'linear-gradient(135deg, #6B7280 0%, #9CA3AF 100%)',
        border: '#4B5563',
        label: 'On/Off',
        description: 'Standard Switch Control',
        textColor: '#374151'
      };
    }
    
    // Default
    return {
      icon: '💡',
      bg: '#E5E7EB',
      border: '#9CA3AF',
      label: value,
      description: '',
      textColor: '#374151'
    };
  };
  
  const dimmingData = getDimmingStyle(valueStr);
  
  return (
    <div className="inline-flex items-center gap-2" data-testid={`dimming-indicator-${value}`}>
      <div 
        className="w-8 h-8 rounded border-2 shadow-sm flex items-center justify-center text-lg flex-shrink-0"
        style={{ 
          background: dimmingData.bg,
          borderColor: dimmingData.border 
        }}
        title={dimmingData.description}
      >
        {dimmingData.icon}
      </div>
      <span className="text-xs font-medium text-gray-700">
        {dimmingData.label}
      </span>
    </div>
  );
};
