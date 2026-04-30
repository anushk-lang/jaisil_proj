import React from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent } from '../ui/card';
import { Badge } from '../ui/badge';
import { ArrowRight } from 'lucide-react';
import { getProductUrl } from '../../utils/productUrl';

export const FeaturedProductCard = ({ product }) => {
  // Use the new hierarchical URL utility
  const productUrl = getProductUrl(product);
  
  // Get the main image with proper backend URL
  const getImageUrl = () => {
    const rawUrl = product.image_url || product.primary_image || product.images?.[0];
    
    // Skip if no image or if it's a placeholder
    if (!rawUrl || rawUrl.includes('placeholder')) {
      return null; // Will show icon instead
    }
    
    // If it starts with /product-images/, add cache buster
    if (rawUrl.startsWith('/product-images/')) {
      return `${rawUrl}?v2`;
    }
    
    // If it starts with /files/, prepend backend URL
    if (rawUrl.startsWith('/files/')) {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || '';
      return `${backendUrl}${rawUrl}`;
    }
    
    // If it's already a full URL, use it
    if (rawUrl.startsWith('http://') || rawUrl.startsWith('https://')) {
      return rawUrl;
    }
    
    // Otherwise prepend backend URL
    const backendUrl = process.env.REACT_APP_BACKEND_URL || '';
    return `${backendUrl}${rawUrl}`;
  };
  
  const imageUrl = getImageUrl();
  
  // Extract key highlight (just one main spec)
  const getKeyHighlight = () => {
    if (product.cri && parseInt(product.cri) >= 90) {
      return `CRI ${product.cri}`;
    }
    if (product.power) {
      return product.power;
    }
    if (product.ip_rating) {
      return product.ip_rating;
    }
    return null;
  };

  const highlight = getKeyHighlight();

  return (
    <Link to={productUrl} className="group block">
      <Card 
        className="border-gray-200 hover:border-black transition-all duration-300 overflow-hidden h-full"
        data-testid={`featured-product-${productId}`}
      >
        {/* Product Image - Large and prominent */}
        <div className="aspect-square bg-gray-50 overflow-hidden relative">
          {imageUrl ? (
            <>
              <img
                src={imageUrl}
                alt={product.name}
                className="w-full h-full object-contain p-6 group-hover:scale-105 transition-transform duration-500"
                loading="lazy"
              />
              
              {/* Key Highlight Badge */}
              {highlight && (
                <div className="absolute top-4 right-4">
                  <Badge 
                    variant="secondary"
                    className="bg-black text-white border-0 text-xs font-semibold px-3 py-1"
                  >
                    {highlight}
                  </Badge>
                </div>
              )}
              
              {/* Hover Overlay */}
              <div className="absolute inset-0 bg-black/0 group-hover:bg-black/5 transition-colors pointer-events-none" />
            </>
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <div className="text-gray-300">
                <svg className="w-16 h-16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                </svg>
              </div>
            </div>
          )}
        </div>

        {/* Product Info - Minimal */}
        <CardContent className="p-5">
          <div className="space-y-3">
            {/* Series/Family Badge */}
            {product.family && (
              <Badge 
                variant="outline" 
                className="text-xs uppercase tracking-wider font-medium border-gray-300"
              >
                {product.family}
              </Badge>
            )}
            
            {/* Product Name */}
            <h3 
              className="text-sm font-medium text-gray-900 line-clamp-2 leading-relaxed group-hover:text-black transition-colors"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              {product.name}
            </h3>
            
            {/* View Details Link */}
            <div className="flex items-center text-xs text-gray-600 group-hover:text-black transition-colors pt-2">
              <span className="uppercase tracking-wider font-semibold" style={{ fontFamily: 'Inter, system-ui' }}>
                View Details
              </span>
              <ArrowRight className="w-3 h-3 ml-1.5 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
};
