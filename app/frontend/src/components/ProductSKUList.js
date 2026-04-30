import React, { useState } from 'react';
import { FileText, Download, ChevronDown, ChevronUp } from 'lucide-react';
import { CCTSwatch, FinishSwatch, BeamAngleIndicator } from './ColorSwatches';

const ProductSKUList = ({ product }) => {
  const [expandedSKU, setExpandedSKU] = useState(null);
  const [showAll, setShowAll] = useState(false);
  const VISIBLE_COUNT = 6;
  const [downloadingGeneral, setDownloadingGeneral] = useState(false);
  
  const baseCode = product.base_code || '';

  // Get all available SKUs from the product - use either skus or available_skus field
  const rawSKUs = product.skus || product.available_skus || [];
  
  // Normalize SKUs to objects with all fields
  const availableSKUs = rawSKUs
    .filter(sku => sku)
    .map(sku => {
      if (typeof sku === 'object') {
        // Fill missing fields from enriched product data
        return {
          sku_code: sku.sku_code || '',
          color_temperature: sku.color_temperature || null,
          beam_angle: sku.beam_angle || null,
          body_finish: sku.body_finish || null,
          cri: sku.cri || null,
          ip_rating: sku.ip_rating || product.ip_rating || null,
          dimension: sku.dimension || product.cutout_size || null,
          wattage: sku.wattage || product.power || null,
          lumen_output: sku.lumen_output || product.lumen_output || null,
        };
      }
      return { sku_code: String(sku) };
    })
    .filter(sku => sku.sku_code && sku.sku_code !== baseCode);
  
  // Download GENERAL product feature PDF (shows all options)
  const handleDownloadGeneralPDF = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL || ''}/api/products/${product.product_id}/general-datasheet`, {
        method: 'GET'
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${product.base_code || product.product_id}_Product_Features.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        alert('Failed to generate general product datasheet.');
      }
    } catch (error) {
      console.error('Error downloading general datasheet:', error);
      alert('Error generating datasheet. Please try again.');
    }
  };
  
  const handleDownloadDatasheet = async (sku, config) => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL || ''}/api/products/${product.product_id}/datasheet`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          order_code: sku,
          configuration: config
        })
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${sku}_datasheet.pdf`;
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
    }
  };

  if (!availableSKUs || availableSKUs.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 text-center">
        <FileText className="w-12 h-12 mx-auto mb-3 text-gray-400" />
        <p className="text-gray-600">No standard configurations available.</p>
        <p className="text-sm text-gray-500 mt-2">Please contact us for custom options.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="product-sku-list">
      {/* Header with General PDF Download */}
      <div className="border-b border-gray-200 pb-4">
        <div className="flex items-start justify-between gap-4 mb-3">
          <div className="flex-1">
            <h2 className="text-2xl font-bold uppercase tracking-tight heading-mixed">
              <span className="thin">AVAILABLE</span> <span className="bold">CONFIGURATIONS</span>
            </h2>
            <p className="text-sm text-gray-600 mt-2">
              {availableSKUs.length} standard configurations ready for immediate order
            </p>
          </div>
          
          {/* General Product Feature PDF Button */}
          <button
            onClick={handleDownloadGeneralPDF}
            disabled={downloadingGeneral}
            className="flex items-center gap-2 px-4 py-2.5 bg-foreground text-background rounded-md hover:bg-foreground/90 transition-colors text-sm font-medium disabled:opacity-50"
            style={{ fontFamily: 'var(--font-body)' }}
            data-testid="download-general-pdf-button"
          >
            <FileText className="w-4 h-4" />
            {downloadingGeneral ? 'Generating...' : 'Product Overview PDF'}
          </button>
        </div>
        
        {/* Info about using configurator */}
        <div className="flex items-start gap-2 p-3 bg-blue-50 border border-blue-200 rounded-md">
          <FileText className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
          <p className="text-xs text-blue-900" style={{ fontFamily: 'var(--font-body)' }}>
            <strong>Smart PDF Generation:</strong> Use the configurator above to select your specific options (light type, CCT, finish, length), then click "Download Datasheet" to generate a custom PDF for your exact configuration.
          </p>
        </div>
      </div>

      {/* SKU List */}
      <div className="space-y-3">
        {(showAll ? availableSKUs : availableSKUs.slice(0, VISIBLE_COUNT)).map((sku, index) => {
          const isExpanded = expandedSKU === index;
          
          return (
            <div 
              key={sku.sku_code || index}
              className="border border-gray-200 rounded-lg hover:border-gray-400 transition-all bg-white"
              data-testid={`sku-item-${index}`}
            >
              {/* Main SKU Row */}
              <div className="p-4">
                <div className="flex items-center justify-between gap-4">
                  <div className="flex-1">
                    {/* Order Code */}
                    <div className="font-semibold text-lg mb-2" style={{fontFamily: 'Courier New, monospace', letterSpacing: '0.02em'}}>
                      {sku.sku_code}
                    </div>
                    
                    {/* Quick Specs with Visual Swatches */}
                    <div className="flex flex-wrap items-center gap-4 text-sm">
                      {sku.color_temperature && (
                        <div className="flex items-center gap-1.5">
                          <span className="text-xs text-gray-500 uppercase tracking-wide">CCT:</span>
                          <CCTSwatch value={sku.color_temperature} />
                        </div>
                      )}
                      {sku.wattage && (
                        <div className="flex items-center gap-1.5">
                          <span className="text-xs text-gray-500 uppercase tracking-wide">Power:</span>
                          <span className="font-medium text-gray-900">{sku.wattage}</span>
                        </div>
                      )}
                      {sku.lumen_output && (
                        <div className="flex items-center gap-1.5">
                          <span className="text-xs text-gray-500 uppercase tracking-wide">Lumen:</span>
                          <span className="font-medium text-gray-900">{sku.lumen_output}</span>
                        </div>
                      )}
                      {sku.beam_angle && sku.beam_angle !== 'null' && (
                        <div className="flex items-center gap-1.5">
                          <span className="text-xs text-gray-500 uppercase tracking-wide">Beam:</span>
                          <BeamAngleIndicator value={sku.beam_angle} />
                        </div>
                      )}
                      {sku.body_finish && (
                        <div className="flex items-center gap-1.5">
                          <span className="text-xs text-gray-500 uppercase tracking-wide">Finish:</span>
                          <FinishSwatch value={sku.body_finish} />
                        </div>
                      )}
                      {sku.cri && (
                        <span className="px-2 py-0.5 bg-purple-50 text-purple-700 rounded-full text-xs font-medium border border-purple-200">
                          {String(sku.cri).startsWith('CRI') ? sku.cri : `CRI ${sku.cri}`}
                        </span>
                      )}
                      {sku.ip_rating && (
                        <span className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded-full text-xs font-medium border border-blue-200">
                          {sku.ip_rating}
                        </span>
                      )}
                    </div>
                  </div>
                  
                  {/* Action Buttons */}
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleDownloadDatasheet(sku.sku_code, {
                        cct: sku.color_temperature || '',
                        finish: sku.body_finish || '',
                        beam_angle: sku.beam_angle || '',
                        wattage: sku.wattage || '',
                        lumen: sku.lumen_output || '',
                      })}
                      className="px-3 py-2 bg-foreground text-background rounded-lg hover:bg-foreground/90 transition-all text-sm font-medium flex items-center gap-1.5"
                      style={{ fontFamily: 'var(--font-body)' }}
                      data-testid={`download-datasheet-btn-${index}`}
                    >
                      <Download className="w-4 h-4" />
                      PDF
                    </button>
                    <button
                      onClick={() => setExpandedSKU(isExpanded ? null : index)}
                      className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-all text-sm font-medium"
                      style={{ fontFamily: 'var(--font-body)' }}
                      data-testid={`view-specs-btn-${index}`}
                    >
                      {isExpanded ? (
                        <>
                          <ChevronUp className="w-4 h-4 inline mr-1.5" />
                          Hide
                        </>
                      ) : (
                        <>
                          <ChevronDown className="w-4 h-4 inline mr-1.5" />
                          Specs
                        </>
                      )}
                    </button>
                  </div>
                </div>
                
                {/* Expanded Details */}
                {isExpanded && (
                  <div className="mt-4 pt-4 border-t border-gray-100">
                    <h4 className="text-sm font-bold uppercase tracking-wider text-gray-700 mb-3">
                      Full Specification
                    </h4>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                      {[
                        { label: 'Order Code', value: sku.sku_code },
                        { label: 'CCT', value: sku.color_temperature },
                        { label: 'Power', value: sku.wattage },
                        { label: 'Lumen Output', value: sku.lumen_output },
                        { label: 'Beam Angle', value: sku.beam_angle },
                        { label: 'Body Finish', value: sku.body_finish },
                        { label: 'CRI', value: sku.cri },
                        { label: 'IP Rating', value: sku.ip_rating },
                        { label: 'Dimensions', value: sku.dimension },
                      ].filter(item => item.value).map(item => (
                        <div key={item.label} className="bg-gray-50 p-2 rounded">
                          <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                            {item.label}
                          </div>
                          <div className="font-medium">{item.value}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Show more / Show less toggle */}
      {availableSKUs.length > VISIBLE_COUNT && (
        <div className="text-center py-2">
          <button
            onClick={() => setShowAll(!showAll)}
            className="inline-flex items-center gap-2 px-6 py-2.5 border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 transition-all"
            data-testid="toggle-sku-list-btn"
          >
            {showAll ? (
              <>
                <ChevronUp className="w-4 h-4" />
                Show Less
              </>
            ) : (
              <>
                <ChevronDown className="w-4 h-4" />
                Show All {availableSKUs.length} Configurations
              </>
            )}
          </button>
        </div>
      )}

      {/* Custom Configuration Section */}
      <div className="bg-gradient-to-br from-gray-50 to-gray-100 border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
        <h3 className="text-lg font-bold mb-2">Need Custom Options?</h3>
        <p className="text-sm text-gray-600 mb-4">
          Looking for different CCT, finish, beam angle, or other specifications? Our team can help configure the perfect solution for your project.
        </p>
        <button 
          className="bg-black text-white px-6 py-3 rounded-lg font-semibold hover:bg-gray-800 transition-all inline-flex items-center gap-2"
          onClick={() => alert('Custom configuration request form would open here. This will be integrated with your quote system.')}
        >
          <FileText className="w-5 h-5" />
          Request Custom Configuration
        </button>
      </div>

      {/* Help Text */}
      <div className="text-xs text-gray-500 text-center">
        Questions about configurations? Contact our sales team for technical assistance.
      </div>
    </div>
  );
};

export default ProductSKUList;
