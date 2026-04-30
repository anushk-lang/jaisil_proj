import React, { useState, useEffect } from 'react';
import { Check, AlertCircle, Package, FileText, Download, Copy, MessageSquare } from 'lucide-react';
import { CCTSwatch, FinishSwatch, BeamAngleIndicator, DimmingIndicator } from './ColorSwatches';

const ProductConfigurator = ({ product }) => {
  const [selectedOptions, setSelectedOptions] = useState({});
  const [generatedCode, setGeneratedCode] = useState('');
  const [isValidSKU, setIsValidSKU] = useState(null);
  const [matchedSKU, setMatchedSKU] = useState(null);
  const [downloadingPDF, setDownloadingPDF] = useState(false);

  const configurator = product.configurator || {};
  const rawOptions = configurator.options || {};
  const labels = configurator.option_labels || {};
  const template = configurator.order_code_template || '';
  const availableSKUs = product.available_skus || [];
  const baseCode = product.base_code || '';

  // Merge enriched top-level fields into configurator options
  const options = { ...rawOptions };
  // CCT: prefer enriched if it has more values
  if (product.cct_options && product.cct_options.length > (rawOptions.color_temperature || []).length) {
    options.color_temperature = product.cct_options;
  }
  // CRI: add from enriched data
  if (product.cri_values && product.cri_values.length > 0 && (!rawOptions.cri || rawOptions.cri.length === 0)) {
    options.cri = product.cri_values;
  }
  // Body Finish: add from enriched data
  if (product.colors && product.colors.length > 0 && (!rawOptions.body_finish || rawOptions.body_finish.length === 0)) {
    options.body_finish = product.colors;
  }
  // Dimming: add from enriched data
  if (product.dimming_options && product.dimming_options.length > 0 && (!rawOptions.dimming || rawOptions.dimming.length === 0)) {
    options.dimming = product.dimming_options;
  }
  // Beam Angle: add if enriched
  if (product.beam_angle && (!rawOptions.beam_angle || rawOptions.beam_angle.length === 0)) {
    options.beam_angle = Array.isArray(product.beam_angle) ? product.beam_angle : [product.beam_angle];
  }

  // Initialize with first option of each type
  useEffect(() => {
    const initialOptions = {};
    Object.keys(options).forEach(key => {
      if (options[key] && options[key].length > 0) {
        initialOptions[key] = options[key][0];
      }
    });
    setSelectedOptions(initialOptions);
  }, [product]);

  // Get structured SKU objects from product
  const skuObjects = (product.skus || product.available_skus || [])
    .filter(s => s && typeof s === 'object' && s.sku_code && s.sku_code !== baseCode);

  // Match selected options against actual SKU entries from the database
  useEffect(() => {
    if (Object.keys(selectedOptions).length === 0) return;

    const selCCT = selectedOptions.color_temperature || selectedOptions.cct || '';
    const selFinish = selectedOptions.body_finish || '';

    // Strategy 1: Match against structured SKU objects by CCT + Finish
    if (skuObjects.length > 0) {
      const match = skuObjects.find(s => {
        const cctMatch = !selCCT || (s.color_temperature || '').toLowerCase() === selCCT.toLowerCase();
        const finishMatch = !selFinish || (s.body_finish || '').toLowerCase() === selFinish.toLowerCase();
        return cctMatch && finishMatch;
      });

      if (match) {
        setGeneratedCode(match.sku_code);
        setMatchedSKU(match.sku_code);
        setIsValidSKU(true);
        return;
      }
    }

    // Strategy 2: Match against flat string SKU list
    if (availableSKUs.length > 0) {
      const cctCodeMap = { '2700K': '927', '3000K': '930', '4000K': '940', '5000K': '950', '6000K': '960' };
      const cctCode = cctCodeMap[selCCT] || '';
      const finishCodeMap = { 'White': '01', 'Black': '03' };
      const finishCode = finishCodeMap[selFinish] || '';

      // Try matching by CCT and finish codes in the SKU string
      const match = availableSKUs.find(sku => {
        if (!sku) return false;
        const skuUpper = sku.toUpperCase();
        const hasCCT = !cctCode || skuUpper.includes(cctCode);
        const hasFinish = !finishCode || skuUpper.includes(`.${finishCode}.`);
        return hasCCT && hasFinish && skuUpper !== baseCode.toUpperCase();
      });

      if (match) {
        setGeneratedCode(match);
        setMatchedSKU(match);
        setIsValidSKU(true);
        return;
      }
    }

    // Strategy 3: Fallback — build a reasonable code from selections
    const parts = [baseCode];
    const cctCodeMap = { '2700K': '927', '3000K': '930', '4000K': '940', '5000K': '950', '6000K': '960' };
    if (selCCT && cctCodeMap[selCCT]) parts.push(cctCodeMap[selCCT]);
    const finishCodeMap = { 'White': '01', 'Black': '03', 'WWH': 'WWH', 'WBK': 'WBK', 'SSS': 'SSS', 'WSG': 'WSG' };
    if (selFinish && finishCodeMap[selFinish]) parts.push(finishCodeMap[selFinish]);

    const code = parts.join('.');
    setGeneratedCode(code);
    setMatchedSKU(null);
    setIsValidSKU(false);

  }, [selectedOptions, baseCode, availableSKUs, skuObjects]);

  const handleOptionChange = (optionKey, value) => {
    setSelectedOptions(prev => {
      const newOptions = {
        ...prev,
        [optionKey]: value
      };
      
      // Auto-sync color_temperature when light_type changes
      if (optionKey === 'light_type') {
        // When RGB/RGBW/TW is selected, update color_temperature to match
        if (value === 'RGB') {
          newOptions.color_temperature = 'RGB';
        } else if (value === 'RGBW') {
          newOptions.color_temperature = 'RGBW';
        } else if (value === 'TW') {
          newOptions.color_temperature = 'TW';
        } else if (value === 'W') {
          // For white LED, default to 3000K if not already a white temp
          if (!['3000K', '4000K'].includes(prev.color_temperature)) {
            newOptions.color_temperature = '3000K';
          }
        }
      }
      
      return newOptions;
    });
  };

  const getOptionLabel = (key) => {
    return labels[key] || key.split('_').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
  };

  // Helper: Get user-friendly labels for dropdown options
  const getValueLabel = (optionKey, value) => {
    const labelMaps = {
      'light_type': {
        'W': 'White LED',
        'RGB': 'RGB Color Changing',
        'RGBW': 'RGBW (RGB + White)',
        'TW': 'Tunable White'
      },
      'color_temperature': {
        '2700K': '2700K - Extra Warm White',
        '3000K': '3000K - Warm White',
        '4000K': '4000K - Neutral White',
        '5000K': '5000K - Daylight White',
        '6000K': '6000K - Cool White',
        'RGB': 'RGB - 16.7M Colors',
        'RGBW': 'RGBW - RGB + White',
        'TW': 'Tunable (2700K-6500K)'
      },
      'cct': {
        '2700K': '2700K - Extra Warm White',
        '3000K': '3000K - Warm White',
        '4000K': '4000K - Neutral White',
        '5000K': '5000K - Daylight White',
        '6000K': '6000K - Cool White'
      },
      'body_finish': {
        'SSS': 'Stainless Steel (Marine Grade)',
        'WWH': 'White - Powder Coated',
        'WBK': 'Black - Powder Coated',
        'WSG': 'Silver Grey - Powder Coated',
        'SLV': 'Silver - Anodized Aluminum',
        'Black': 'Black',
        'White': 'White',
      },
      'length': {
        '500mm': '500mm (Compact)',
        '900mm': '900mm (Standard)',
        '1000mm': '1000mm (Standard)',
        '1200mm': '1200mm (Extended)',
        '1500mm': '1500mm (Long)'
      },
      'beam_angle': {
        '15°': '15° - Narrow Spot',
        '30°': '30° - Spot',
        '60°': '60° - Flood',
        '90°': '90° - Wide Flood'
      },
      'dimming': {
        'STD': 'Standard (On/Off)',
        'DALI': 'DALI Protocol Dimming',
        'Non-Dimmable': 'Non-Dimmable (On/Off)',
        'Triac': 'Triac Phase Dimming',
        '0/1-10V': '0/1-10V Signal Dimming',
      },
      'cri': {}
    };
    
    return labelMaps[optionKey]?.[value] || value;
  };

  const renderOptionSelector = (optionKey, optionValues) => {
    if (!optionValues || optionValues.length === 0) return null;

    const label = getOptionLabel(optionKey);
    const currentValue = selectedOptions[optionKey];
    
    // Filter color_temperature options based on selected light_type
    let filteredValues = optionValues;
    if (optionKey === 'color_temperature' && selectedOptions.light_type) {
      const lightType = selectedOptions.light_type;
      if (lightType === 'W') {
        // White LED only supports 3000K and 4000K
        filteredValues = optionValues.filter(v => ['3000K', '4000K'].includes(v));
      } else if (lightType === 'RGB') {
        // RGB only supports RGB mode
        filteredValues = ['RGB'];
      } else if (lightType === 'RGBW') {
        // RGBW only supports RGBW mode
        filteredValues = ['RGBW'];
      } else if (lightType === 'TW') {
        // Tunable White only supports TW mode
        filteredValues = ['TW'];
      }
    }

    // If only one option after filtering, show as read-only
    if (filteredValues.length === 1) {
      return (
        <div key={optionKey} className="space-y-2" data-testid={`config-${optionKey}`}>
          <label className="block text-sm font-medium text-gray-700 uppercase tracking-wider">
            {label}
          </label>
          <div className="px-4 py-3 bg-gray-50 border border-gray-200 rounded-lg text-sm font-medium">
            {getValueLabel(optionKey, filteredValues[0])}
          </div>
        </div>
      );
    }

    return (
      <div key={optionKey} className="space-y-2" data-testid={`config-${optionKey}`}>
        <label className="block text-sm font-medium text-gray-700 uppercase tracking-wider">
          {label}
        </label>
        <select
          value={currentValue || ''}
          onChange={(e) => handleOptionChange(optionKey, e.target.value)}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-black focus:border-black transition-all text-base font-medium bg-white hover:border-gray-400"
          data-testid={`select-${optionKey}`}
        >
          {filteredValues.map(value => (
            <option key={value} value={value}>
              {getValueLabel(optionKey, value)}
            </option>
          ))}
        </select>
      </div>
    );
  };

  const handleRequestQuote = () => {
    // In real implementation, this would add to cart or open quote request form
    alert(`Request quote for: ${generatedCode || matchedSKU}\n\nThis will be integrated with your quote/cart system.`);
  };

  const handleDownloadDatasheet = async () => {
    setDownloadingPDF(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL || ''}/api/products/${product.product_id}/datasheet`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          order_code: generatedCode || matchedSKU || baseCode,
          configuration: selectedOptions
        })
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${generatedCode || baseCode}_datasheet.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        alert('Failed to generate datasheet. Please try again.');
      }
    } catch (error) {
      console.error('Error downloading datasheet:', error);
      alert('Error generating datasheet. Please try again.');
    } finally {
      setDownloadingPDF(false);
    }
  };

  if (!options || Object.keys(options).length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 text-center">
        <Package className="w-12 h-12 mx-auto mb-3 text-gray-400" />
        <p className="text-gray-600">No configuration options available for this product.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="product-configurator">
      {/* Header */}
      <div className="border-b border-gray-200 pb-4">
        <h2 className="text-2xl font-bold uppercase tracking-tight" style={{fontFamily: 'Satoshi, system-ui'}}>
          <span style={{fontWeight: 300}}>CONFIGURE </span>
          <span style={{fontWeight: 700}}>YOUR PRODUCT</span>
        </h2>
        <p className="text-sm text-gray-600 mt-2">
          Select your preferred specifications to generate the exact order code.
        </p>
      </div>

      {/* Configuration Options Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {Object.entries(options).map(([key, values]) => 
          renderOptionSelector(key, values)
        )}
      </div>

      {/* Generated Order Code */}
      <div className="bg-gradient-to-br from-black to-gray-800 rounded-lg p-6 text-white" data-testid="generated-code-section">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-2">
              <FileText className="w-5 h-5" />
              <span className="text-sm font-medium uppercase tracking-wider opacity-90">
                Generated Order Code
              </span>
            </div>
            <div className="text-2xl font-semibold tracking-wide break-all" style={{fontFamily: 'Courier New, monospace', letterSpacing: '0.05em'}} data-testid="order-code-display">
              {generatedCode || matchedSKU || baseCode}
            </div>
          </div>
          
          {isValidSKU !== null && (
            <div className="flex-shrink-0">
              {isValidSKU ? (
                <div className="flex items-center gap-2 bg-green-500 text-white px-4 py-2 rounded-lg">
                  <Check className="w-5 h-5" />
                  <span className="text-sm font-medium">Available</span>
                </div>
              ) : (
                <div className="flex items-center gap-2 bg-yellow-500 text-white px-4 py-2 rounded-lg">
                  <AlertCircle className="w-5 h-5" />
                  <span className="text-sm font-medium">Check Availability</span>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Additional Info */}
        <div className="mt-4 pt-4 border-t border-white/20 text-sm opacity-90">
          <p>
            Total Available Configurations: <span className="font-bold">{product.total_configurations || skuObjects.length || product.sku_count || 0}</span>
          </p>
          {matchedSKU && matchedSKU !== generatedCode && (
            <p className="mt-1 text-yellow-300">
              Exact SKU: {matchedSKU}
            </p>
          )}
        </div>
      </div>

      {/* Action Buttons - PROMINENT PDF BUTTON */}
      <div className="grid grid-cols-1 gap-3">
        {/* PRIMARY: Generate & Download PDF Button */}
        <button
          onClick={handleDownloadDatasheet}
          disabled={downloadingPDF}
          className="w-full bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90 text-white px-6 py-4 rounded-lg font-bold uppercase tracking-wide transition-all transform hover:scale-[1.02] active:scale-[0.98] flex items-center justify-center gap-3 shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
          style={{ fontFamily: 'var(--font-display)' }}
          data-testid="generate-download-pdf-button"
        >
          <Download className="w-5 h-5" />
          {downloadingPDF ? 'GENERATING PDF...' : 'GENERATE & DOWNLOAD PDF'}
        </button>
        
        {/* Secondary Actions */}
        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={handleRequestQuote}
            className="bg-black text-white px-6 py-3.5 rounded-lg font-semibold uppercase tracking-wide hover:bg-gray-800 transition-all"
            data-testid="request-quote-btn"
          >
            Request Quote
          </button>
          <button
            onClick={() => {
              navigator.clipboard.writeText(generatedCode || matchedSKU || baseCode);
              alert('Order code copied to clipboard!');
            }}
            className="px-6 py-3.5 border-2 border-white/30 text-white rounded-lg font-semibold uppercase tracking-wide hover:bg-white/10 transition-all"
            data-testid="copy-code-btn"
          >
            Copy Code
          </button>
        </div>
      </div>

      {/* Configuration Summary */}
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <h3 className="text-sm font-bold uppercase tracking-wider mb-3 text-gray-700">
          Your Configuration
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          {Object.entries(selectedOptions).map(([key, value]) => {
            // Import visual indicators dynamically
            const showVisualSwatch = ['color_temperature', 'cct', 'body_finish', 'beam_angle', 'dimming'].includes(key);
            
            return (
              <div key={key} className="flex flex-col gap-1">
                <span className="text-gray-500 text-xs uppercase tracking-wider">
                  {getOptionLabel(key)}
                </span>
                <div className="flex items-center gap-2">
                  {/* Show visual indicator if applicable */}
                  {key === 'color_temperature' || key === 'cct' ? (
                    <div className="flex items-center gap-2">
                      <CCTSwatch value={value} />
                    </div>
                  ) : key === 'body_finish' ? (
                    <div className="flex items-center gap-2">
                      <FinishSwatch value={value} />
                    </div>
                  ) : key === 'beam_angle' ? (
                    <div className="flex items-center gap-2">
                      <BeamAngleIndicator value={value} />
                    </div>
                  ) : key === 'dimming' ? (
                    <div className="flex items-center gap-2">
                      <DimmingIndicator value={value} />
                    </div>
                  ) : (
                    <span className="font-semibold text-gray-900">
                      {getValueLabel(key, value)}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Help Text */}
      <div className="text-xs text-gray-500 text-center">
        Need help configuring? Contact our sales team for assistance.
      </div>
    </div>
  );
};

export default ProductConfigurator;
