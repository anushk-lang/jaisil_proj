import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { 
  Zap, 
  Hammer, 
  Settings, 
  ChevronRight, 
  Check, 
  AlertCircle,
  Star,
  Package
} from 'lucide-react';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || import.meta.env.REACT_APP_BACKEND_URL;

// Analytics helper
const trackAccessoryEvent = async (eventType, data = {}) => {
  try {
    await fetch(`${BACKEND_URL}/api/analytics/accessory-event`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        event_type: eventType,
        timestamp: new Date().toISOString(),
        session_id: sessionStorage.getItem('session_id') || generateSessionId(),
        ...data
      })
    });
  } catch (err) {
    console.error('Analytics tracking error:', err);
    // Fail silently - don't impact UX
  }
};

const generateSessionId = () => {
  const sessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  sessionStorage.setItem('session_id', sessionId);
  return sessionId;
};

// Icon mapping for accessory types
const ACCESSORY_TYPE_CONFIG = {
  driver: {
    icon: Zap,
    label: 'Power Supply',
    description: 'LED drivers and power modules',
    color: 'text-amber-600 dark:text-amber-400'
  },
  module: {
    icon: Package,
    label: 'LED Modules',
    description: 'Light source modules',
    color: 'text-blue-600 dark:text-blue-400'
  },
  controller: {
    icon: Settings,
    label: 'Controllers',
    description: 'Dimming and control systems',
    color: 'text-purple-600 dark:text-purple-400'
  },
  'track-accessory': {
    icon: Hammer,
    label: 'Track System',
    description: 'Track rails and connectors',
    color: 'text-green-600 dark:text-green-400'
  },
  'track-connector': {
    icon: Hammer,
    label: 'Track Connectors',
    description: 'Track joining components',
    color: 'text-green-600 dark:text-green-400'
  },
  'mounting-accessory': {
    icon: Hammer,
    label: 'Mounting Hardware',
    description: 'Brackets and fixtures',
    color: 'text-slate-600 dark:text-slate-400'
  },
  default: {
    icon: Package,
    label: 'Accessories',
    description: 'Additional components',
    color: 'text-gray-600 dark:text-gray-400'
  }
};

// Match type badge configuration
const getMatchBadge = (matchType) => {
  switch (matchType) {
    case 'exact':
      return {
        icon: Check,
        label: 'Exact Match',
        variant: 'default',
        className: 'bg-green-500 hover:bg-green-600'
      };
    case 'compatible':
      return {
        icon: Check,
        label: 'Compatible',
        variant: 'secondary',
        className: 'bg-blue-500 hover:bg-blue-600 text-white'
      };
    case 'recommended':
      return {
        icon: Star,
        label: 'Recommended',
        variant: 'outline',
        className: ''
      };
    default:
      return {
        icon: AlertCircle,
        label: 'Check',
        variant: 'outline',
        className: ''
      };
  }
};

function AccessoryCard({ accessory, compact = false, productId, productName, position }) {
  const config = ACCESSORY_TYPE_CONFIG[accessory.accessory_type] || ACCESSORY_TYPE_CONFIG.default;
  const Icon = config.icon;
  const matchBadge = getMatchBadge(accessory.match_type);
  const MatchIcon = matchBadge.icon;

  const handleClick = async (e) => {
    // Track click event
    await trackAccessoryEvent('accessory_click', {
      product_id: productId,
      product_name: productName,
      accessory_id: accessory.product_id,
      accessory_name: accessory.product_name,
      accessory_type: accessory.accessory_type,
      compatibility_score: accessory.compatibility_score,
      position_in_list: position
    });
  };

  if (compact) {
    return (
      <Link 
        to={`/products/${accessory.product_id}`}
        className="block group"
        data-testid={`accessory-card-${accessory.product_id}`}
        onClick={handleClick}
      >
        <Card className="h-full hover:shadow-md transition-all duration-200 hover:border-primary/50">
          <CardContent className="p-4">
            <div className="flex gap-3">
              {/* Icon */}
              <div className={`flex-shrink-0 w-10 h-10 rounded-lg bg-muted flex items-center justify-center ${config.color}`}>
                <Icon className="w-5 h-5" />
              </div>
              
              {/* Content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2 mb-1">
                  <h4 className="text-sm font-semibold line-clamp-2 group-hover:text-primary transition-colors">
                    {accessory.product_name}
                  </h4>
                  <Badge 
                    variant={matchBadge.variant} 
                    className={`text-xs flex-shrink-0 ${matchBadge.className}`}
                  >
                    <MatchIcon className="w-3 h-3 mr-1" />
                    {accessory.compatibility_score}
                  </Badge>
                </div>
                
                {accessory.product_category && (
                  <p className="text-xs text-muted-foreground mb-2 capitalize">
                    {accessory.product_category.replace(/-/g, ' ')}
                  </p>
                )}

                {/* Compatibility reasons - show first reason */}
                {accessory.reasons && accessory.reasons.length > 0 && (
                  <TooltipProvider>
                    <Tooltip>
                      <TooltipTrigger asChild>
                        <p className="text-xs text-muted-foreground line-clamp-1 cursor-help">
                          {accessory.reasons[0].split('(')[0].trim()}
                        </p>
                      </TooltipTrigger>
                      <TooltipContent side="bottom" className="max-w-xs">
                        <div className="space-y-1">
                          {accessory.reasons.map((reason, idx) => (
                            <div key={idx} className="text-xs flex items-start gap-1">
                              <Check className="w-3 h-3 mt-0.5 flex-shrink-0" />
                              <span>{reason}</span>
                            </div>
                          ))}
                        </div>
                      </TooltipContent>
                    </Tooltip>
                  </TooltipProvider>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      </Link>
    );
  }

  // Full card view (for expanded sections)
  return (
    <Link 
      to={`/products/${accessory.product_id}`}
      className="block group"
      data-testid={`accessory-card-${accessory.product_id}`}
      onClick={handleClick}
    >
      <Card className="h-full hover:shadow-lg transition-all duration-200 hover:border-primary/50">
        <CardContent className="p-6">
          <div className="flex items-start gap-4">
            {/* Icon */}
            <div className={`flex-shrink-0 w-12 h-12 rounded-lg bg-muted flex items-center justify-center ${config.color}`}>
              <Icon className="w-6 h-6" />
            </div>
            
            {/* Content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-3 mb-2">
                <h4 className="text-base font-semibold line-clamp-2 group-hover:text-primary transition-colors">
                  {accessory.product_name}
                </h4>
                <Badge 
                  variant={matchBadge.variant} 
                  className={`flex-shrink-0 ${matchBadge.className}`}
                >
                  <MatchIcon className="w-3 h-3 mr-1" />
                  {matchBadge.label}
                </Badge>
              </div>
              
              <p className="text-sm text-muted-foreground mb-3">
                Score: {accessory.compatibility_score}/100
              </p>

              {/* Compatibility reasons */}
              {accessory.reasons && accessory.reasons.length > 0 && (
                <div className="space-y-1">
                  {accessory.reasons.map((reason, idx) => (
                    <div key={idx} className="text-xs text-muted-foreground flex items-start gap-2">
                      <Check className="w-3 h-3 mt-0.5 flex-shrink-0 text-green-600" />
                      <span>{reason}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}

function CompatibleAccessories({ productId }) {
  const [accessories, setAccessories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expandedCategory, setExpandedCategory] = useState(null);
  const [product, setProduct] = useState(null);

  useEffect(() => {
    const fetchAccessories = async () => {
      try {
        setLoading(true);
        const url = `${BACKEND_URL}/api/products/${productId}/suggested-accessories`;
        console.log('[CompatibleAccessories] Fetching from:', url);
        
        const response = await fetch(url);
        console.log('[CompatibleAccessories] Response status:', response.status);
        
        if (!response.ok) {
          // If endpoint doesn't exist yet, silently handle
          if (response.status === 404) {
            console.log('[CompatibleAccessories] 404 - No accessories found');
            setAccessories([]);
            setLoading(false);
            return;
          }
          throw new Error(`Failed to fetch accessories: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('[CompatibleAccessories] Received data:', {
          productId: data.product_id,
          count: data.accessories?.length || 0,
          hasAccessories: data.has_accessories
        });
        
        setAccessories(data.accessories || []);
        setLoading(false);
        
        // Track section view after accessories load
        if (data.accessories && data.accessories.length > 0) {
          // Fetch product details for analytics
          const productResponse = await fetch(`${BACKEND_URL}/api/product-catalog/${productId}`);
          if (productResponse.ok) {
            const productData = await productResponse.json();
            setProduct(productData);
            
            // Track that user viewed the accessories section
            await trackAccessoryEvent('section_view', {
              product_id: productId,
              product_name: productData.name,
              product_category: productData.category_slug,
              accessories_shown: data.accessories.length
            });
          }
        }
      } catch (err) {
        console.error('[CompatibleAccessories] Error:', err);
        setError(err.message);
        setLoading(false);
      }
    };

    if (productId) {
      console.log('[CompatibleAccessories] Component mounted with productId:', productId);
      fetchAccessories();
    } else {
      console.log('[CompatibleAccessories] No productId provided');
    }
  }, [productId]);

  // Group accessories by type
  const groupedAccessories = accessories.reduce((acc, accessory) => {
    const type = accessory.accessory_type || 'default';
    if (!acc[type]) {
      acc[type] = [];
    }
    acc[type].push(accessory);
    return acc;
  }, {});

  // Sort groups by priority
  const priorityOrder = ['driver', 'module', 'track-accessory', 'track-connector', 'mounting-accessory', 'controller'];
  const sortedGroups = Object.entries(groupedAccessories).sort(([a], [b]) => {
    const aIndex = priorityOrder.indexOf(a);
    const bIndex = priorityOrder.indexOf(b);
    if (aIndex === -1) return 1;
    if (bIndex === -1) return -1;
    return aIndex - bIndex;
  });

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Package className="w-5 h-5" />
            Compatible Accessories
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-24 w-full" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error || accessories.length === 0) {
    console.log('[CompatibleAccessories] Not rendering:', { error, accessoriesCount: accessories.length, loading });
    return null; // Don't show if no accessories
  }

  console.log('[CompatibleAccessories] Rendering with', accessories.length, 'accessories');

  return (
    <Card data-testid="compatible-accessories-section">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Package className="w-5 h-5" />
          Compatible Accessories
          <Badge variant="secondary" className="ml-auto">
            {accessories.length} items
          </Badge>
        </CardTitle>
        <p className="text-sm text-muted-foreground mt-2">
          Recommended accessories for optimal installation and performance
        </p>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {sortedGroups.map(([type, items]) => {
            const config = ACCESSORY_TYPE_CONFIG[type] || ACCESSORY_TYPE_CONFIG.default;
            const Icon = config.icon;
            const isExpanded = expandedCategory === type;
            const displayItems = isExpanded ? items : items.slice(0, 3);
            const hasMore = items.length > 3;

            return (
              <div key={type} className="space-y-3">
                {/* Category Header */}
                <div className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-lg bg-muted flex items-center justify-center ${config.color}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-sm font-semibold">{config.label}</h3>
                    <p className="text-xs text-muted-foreground">{config.description}</p>
                  </div>
                  <Badge variant="outline">{items.length}</Badge>
                </div>

                {/* Accessory Grid */}
                <div className="grid grid-cols-1 gap-3">
                  {displayItems.map((accessory, idx) => (
                    <AccessoryCard 
                      key={accessory.product_id} 
                      accessory={accessory}
                      compact={true}
                      productId={productId}
                      productName={product?.name}
                      position={idx + 1}
                    />
                  ))}
                </div>

                {/* View All Button */}
                {hasMore && (
                  <Button
                    variant="ghost"
                    size="sm"
                    className="w-full"
                    onClick={async () => {
                      const newState = isExpanded ? null : type;
                      setExpandedCategory(newState);
                      
                      // Track expansion/collapse
                      await trackAccessoryEvent(
                        isExpanded ? 'category_collapse' : 'category_expand',
                        {
                          product_id: productId,
                          product_name: product?.name,
                          category_name: config.label,
                          accessories_in_category: items.length
                        }
                      );
                    }}
                  >
                    {isExpanded ? (
                      <>Show Less</>
                    ) : (
                      <>
                        View All {items.length} {config.label}
                        <ChevronRight className="w-4 h-4 ml-1" />
                      </>
                    )}
                  </Button>
                )}
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}

export default CompatibleAccessories;
