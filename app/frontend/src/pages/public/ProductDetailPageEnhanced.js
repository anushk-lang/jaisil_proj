import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeft, Download, Copy, Check, Share2, ZoomIn, ChevronRight,
  FileText, Zap, Lightbulb, Shield, Ruler, Package, ExternalLink, Plus, Search, Eye, Activity
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Dialog, DialogContent } from '@/components/ui/dialog';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Skeleton } from '@/components/ui/skeleton';
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from '@/components/ui/breadcrumb';
import { toast } from 'sonner';
import SEO, { generateProductSchema, generateBreadcrumbSchema } from '../../components/SEO';
import ProductConfigurator from '../../components/ProductConfigurator';
import ProductSKUList from '../../components/ProductSKUList';
import CompatibleAccessories from '../../components/CompatibleAccessories';
import { getCollectionUrl, getFamilyUrl, buildProductBreadcrumbs } from '../../utils/productUrl';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export default function ProductDetailPageEnhanced() {
  const { productId, family, collection } = useParams();
  const navigate = useNavigate();
  
  // Core state
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Gallery state
  const [selectedImage, setSelectedImage] = useState(0);
  const [fullscreenImage, setFullscreenImage] = useState(null);
  
  // UI state
  const [codeCopied, setCodeCopied] = useState(false);
  
  // Fetch product data - with legacy UUID redirect support
  useEffect(() => {
    const fetchProduct = async () => {
      try {
        setLoading(true);
        const response = await fetch(`${BACKEND_URL}/api/product-catalog/${productId}`);
        if (!response.ok) {
          // Product not found via legacy endpoint - try resolving to canonical family URL
          const resolveRes = await fetch(`${BACKEND_URL}/api/search/resolve/${productId}`);
          if (resolveRes.ok) {
            const resolved = await resolveRes.json();
            navigate(resolved.redirect_url, { replace: true });
            return;
          }
          throw new Error('Product not found');
        }
        const data = await response.json();
        
        // If accessing via /products/:productId (no family/collection in URL),
        // redirect to canonical family URL
        if (!family && !collection && data.family) {
          const resolveRes = await fetch(`${BACKEND_URL}/api/search/resolve/${productId}`);
          if (resolveRes.ok) {
            const resolved = await resolveRes.json();
            navigate(resolved.redirect_url, { replace: true });
            return;
          }
        }
        
        setProduct(data);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching product:', err);
        setError(err.message);
        setLoading(false);
      }
    };

    if (productId) {
      fetchProduct();
    }
  }, [productId, family, collection, navigate]);

  // Get ALL images: product images + application images combined
  const getAllImages = () => {
    if (!product) return [];
    
    const images = [];
    
    // Add product images (filter out brand logos)
    if (product.images && product.images.length > 0) {
      const cleanImages = product.images.filter(img => {
        const imgLower = img.toLowerCase();
        return !imgLower.includes('logo') && 
               !imgLower.includes('brand') && 
               !imgLower.includes('watermark');
      });
      images.push(...cleanImages.map(url => ({ url, type: 'product' })));
    } else if (product.primary_image) {
      images.push({ url: product.primary_image, type: 'product' });
    }
    
    // Add application images (ONLY if they exist and are unique/real AI-generated)
    if (product.application_images && product.application_images.length > 0) {
      images.push(...product.application_images.map(img => ({ 
        url: img.url, 
        type: 'application',
        context: img.context 
      })));
    }
    // Note: Generic placeholder images removed - will add real application images later
    
    return images;
  };

  // Copy SKU to clipboard
  const handleCopySKU = (sku) => {
    navigator.clipboard.writeText(sku);
    setCodeCopied(true);
    toast.success('SKU copied to clipboard');
    setTimeout(() => setCodeCopied(false), 2000);
  };

  // Share product
  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: product.name,
        text: product.description,
        url: window.location.href,
      });
    } else {
      navigator.clipboard.writeText(window.location.href);
      toast.success('Link copied to clipboard');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background pt-[72px]">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-12">
          <Skeleton className="h-8 w-64 mb-6" />
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            <div className="lg:col-span-7">
              <Skeleton className="h-[600px] w-full" />
            </div>
            <div className="lg:col-span-5">
              <Skeleton className="h-[400px] w-full" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="min-h-screen bg-background pt-[72px] flex items-center justify-center">
        <Card className="max-w-md">
          <CardContent className="pt-6 text-center">
            <Package className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h2 className="text-xl heading-mixed mb-4">
              <span className="thin">PRODUCT NOT</span> <span className="bold">FOUND</span>
            </h2>
            <p className="text-muted-foreground mb-6">The product you're looking for doesn't exist or has been removed.</p>
            <Button onClick={() => navigate('/products/catalog')} data-testid="back-to-catalog-btn">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back to Catalog
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const allImages = getAllImages();
  const selectedImageData = allImages[selectedImage] || allImages[0];
  
  // Extract base specifications and configurator
  const baseSpecs = product.base_specifications || {};
  const configurator = product.configurator || {};
  
  // Debug logging
  console.log('[ProductDetail] Total images:', allImages.length);
  console.log('[ProductDetail] Image types:', allImages.map(img => img.type));
  console.log('[ProductDetail] Base specs:', baseSpecs);
  console.log('[ProductDetail] Has configurator:', Object.keys(configurator.options || {}).length > 0);
  
  const productSchema = generateProductSchema(product);
  
  // Build hierarchical breadcrumb using centralized utility
  const breadcrumbItems = buildProductBreadcrumbs(product);
  const breadcrumbSchema = generateBreadcrumbSchema(breadcrumbItems.map(crumb => ({
    name: crumb.label,
    url: crumb.url || window.location.href
  })));

  return (
    <>
      <SEO 
        title={`${product.name} | ${product.family_name || 'LUMIBRIGHT'} Professional Lighting`}
        description={product.description || `${product.name} - Professional architectural lighting solution from LUMIBRIGHT.`}
        keywords={`${product.name}, ${product.family_name}, ${product.category}, professional lighting, architectural lighting, LED lighting`}
        image={allImages[0]?.url}
        schema={[productSchema, breadcrumbSchema]}
      />

      <div className="min-h-screen bg-background" data-testid="product-detail-page-enhanced">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-8 pt-[88px]">
          
          {/* Breadcrumb - Using centralized navigation utility */}
          <Breadcrumb className="mb-6" data-testid="product-breadcrumb">
            <BreadcrumbList>
              {breadcrumbItems.map((crumb, index) => (
                <React.Fragment key={index}>
                  {index > 0 && <BreadcrumbSeparator />}
                  <BreadcrumbItem>
                    {crumb.current ? (
                      <BreadcrumbPage>{crumb.label}</BreadcrumbPage>
                    ) : (
                      <BreadcrumbLink 
                        href={crumb.url}
                        className="text-gray-700 hover:text-black font-medium"
                      >
                        {crumb.label}
                      </BreadcrumbLink>
                    )}
                  </BreadcrumbItem>
                </React.Fragment>
              ))}
            </BreadcrumbList>
          </Breadcrumb>

          {/* Product Header */}
          <div className="mb-6">
            {/* Family Kicker */}
            {product.family && (
              <span className="text-xs uppercase tracking-[0.12em] text-muted-foreground font-medium mb-2 block">
                {product.family}
              </span>
            )}

            {/* Product Title - RESTORED thin/bold heading-mixed style */}
            <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3 mb-3">
              <div className="flex-1">
                <h1 
                  className="text-2xl sm:text-3xl heading-mixed mb-2 leading-tight tracking-tight"
                  data-testid="product-name"
                  style={{ fontFamily: 'var(--font-display)' }}
                >
                  {product.name}
                </h1>
                
                <div className="flex items-center gap-2">
                  <code 
                    className="font-mono text-xs bg-muted px-2.5 py-1 rounded border border-border"
                    data-testid="product-base-code"
                  >
                    BASE: {product.base_code || product.sku}
                  </code>
                  <TooltipProvider>
                    <Tooltip>
                      <TooltipTrigger asChild>
                        <Button 
                          variant="ghost" 
                          size="sm" 
                          onClick={() => handleCopySKU(product.base_code || product.sku)}
                          data-testid="copy-base-code-button"
                        >
                          {codeCopied ? <Check className="w-3.5 h-3.5 text-[hsl(var(--accent))]" /> : <Copy className="w-3.5 h-3.5" />}
                        </Button>
                      </TooltipTrigger>
                      <TooltipContent>Copy base code</TooltipContent>
                    </Tooltip>
                  </TooltipProvider>
                </div>
              </div>

              {/* Quick Actions */}
              <div className="flex gap-2">
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={handleShare}
                  data-testid="share-product-button"
                >
                  <Share2 className="w-3.5 h-3.5 sm:mr-2" />
                  <span className="hidden sm:inline text-sm">Share</span>
                </Button>
                <Button 
                  variant="outline"
                  size="sm"
                  data-testid="add-to-project-button"
                >
                  <Plus className="w-3.5 h-3.5 sm:mr-2" />
                  <span className="hidden sm:inline text-sm">Add to Project</span>
                </Button>
              </div>
            </div>

            {/* Short Description ONLY - no long description */}
            {product.description && (
              <p className="text-sm text-muted-foreground max-w-3xl leading-relaxed">
                {product.description}
              </p>
            )}
          </div>

          {/* Main Content Grid - OPTIMIZED to eliminate white space */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 mb-10">
            
            {/* Left Column: Product Image Gallery - TALLER */}
            <div className="lg:col-span-8">
              <div className="border border-border rounded-lg overflow-hidden bg-card shadow-sm" data-testid="product-image-card">
                
                {/* Main Image Container - TALLER, no white space */}
                <div className="relative bg-white flex items-center justify-center" style={{ minHeight: '600px' }}>
                  {selectedImageData.type === 'application' ? (
                    // Application images: full edge-to-edge coverage
                    <img 
                      src={selectedImageData.url}
                      alt={selectedImageData.context || product.name}
                      className="w-full h-full object-cover"
                      style={{ minHeight: '600px' }}
                      data-testid="application-image-display"
                    />
                  ) : (
                    // Product images: CONSISTENT center-symmetrical padding
                    <div className="w-full h-full flex items-center justify-center p-12">
                      <img 
                        src={selectedImageData.url}
                        alt={product.name}
                        className="max-w-full max-h-[520px] object-contain mx-auto"
                        style={{
                          filter: 'contrast(1.08) saturate(1.08) brightness(1.02)',
                          imageRendering: '-webkit-optimize-contrast'
                        }}
                        data-testid="product-main-image"
                      />
                    </div>
                  )}
                  
                  {/* Zoom Button */}
                  <Button
                    variant="secondary"
                    size="icon"
                    className="absolute top-3 right-3 z-10 h-9 w-9"
                    onClick={() => setFullscreenImage(selectedImageData.url)}
                    data-testid="zoom-image-button"
                  >
                    <ZoomIn className="w-4 h-4" />
                  </Button>
                </div>
                
                {/* Thumbnail Gallery */}
                {allImages.length > 1 && (
                  <div className="p-3 border-t border-border bg-muted/20">
                    <div className="flex gap-2.5 overflow-x-auto">
                      {allImages.map((imgData, idx) => (
                        <button
                          key={idx}
                          onClick={() => setSelectedImage(idx)}
                          className={`flex-shrink-0 w-20 h-20 rounded border-2 overflow-hidden transition-all ${
                            imgData.type === 'product' ? 'bg-white p-2' : 'bg-white p-0'
                          } ${
                            selectedImage === idx 
                              ? 'border-[hsl(var(--accent))] shadow-sm' 
                              : 'border-border/40 hover:border-[hsl(var(--accent))]/50'
                          }`}
                          data-testid={`image-thumbnail-${idx}`}
                        >
                          <img 
                            src={imgData.url} 
                            alt={imgData.type === 'application' ? imgData.context : `${product.name} view ${idx + 1}`}
                            className={`w-full h-full ${imgData.type === 'application' ? 'object-cover' : 'object-contain'}`}
                          />
                        </button>
                      ))}
                    </div>
                  </div>
                )}
                
              </div>
            </div>

            {/* Right Column: Specifications & Actions - ULTRA COMPACT, NO WHITE SPACE */}
            <div className="lg:col-span-4 space-y-2.5">
              
              {/* Quick Specs Card - Satoshi font with proper styling */}
              <Card data-testid="quick-specs-card">
                <CardHeader className="pb-2.5">
                  <h3 className="text-xs uppercase tracking-[0.1em] text-muted-foreground" style={{ fontFamily: 'var(--font-display)', fontWeight: 600 }}>
                    SPECIFICATIONS
                  </h3>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-2">
                    
                    {/* Color Temperature - ENHANCED for multiple options */}
                    {product.color_temp && (
                      <div className="rounded border border-border bg-card p-2.5 col-span-2" data-testid="spec-tile-color-options">
                        <Lightbulb className="w-3.5 h-3.5 text-[hsl(var(--accent))] mb-1" />
                        <div className="text-xs font-semibold text-foreground leading-tight">
                          {product.color_temp}
                        </div>
                        <div className="text-[9px] text-muted-foreground uppercase tracking-wider">
                          Color Options
                        </div>
                      </div>
                    )}
                    
                    {/* Wattage */}
                    {(product.power_numeric || baseSpecs.power) && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-wattage">
                        <Zap className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.power_numeric || baseSpecs.power}W
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          Power
                        </div>
                      </div>
                    )}
                    
                    {/* Lumens */}
                    {product.lumen_numeric && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-lumens">
                        <Lightbulb className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.lumen_numeric}lm
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          Lumen Output
                        </div>
                      </div>
                    )}
                    
                    {/* CCT */}
                    {(product.color_temp || baseSpecs.cct || (product.cct_options && product.cct_options[0])) && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-cct">
                        <Lightbulb className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.color_temp || baseSpecs.cct || product.cct_options[0]}
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          CCT
                        </div>
                      </div>
                    )}
                    
                    {/* CRI */}
                    {product.cri && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-cri">
                        <Eye className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.cri}
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          CRI
                        </div>
                      </div>
                    )}
                    
                    {/* IP Rating */}
                    {(product.ip_rating || baseSpecs.ip_rating) && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-ip">
                        <Shield className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.ip_rating || baseSpecs.ip_rating}
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          IP Rating
                        </div>
                      </div>
                    )}
                    
                    {/* Beam Angle */}
                    {product.beam_angle && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-beam">
                        <Activity className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="font-mono text-base font-bold text-foreground">
                          {product.beam_angle}°
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          Beam Angle
                        </div>
                      </div>
                    )}
                    
                    {/* Dimensions */}
                    {(product.dimension || baseSpecs.dimension) && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-dimensions">
                        <Ruler className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="text-xs font-semibold text-foreground">
                          {product.dimension || baseSpecs.dimension}
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          Dimensions
                        </div>
                      </div>
                    )}
                    
                    {/* Mounting Type */}
                    {product.mounting_method && (
                      <div className="rounded-md border border-border bg-card p-3" data-testid="spec-tile-mounting">
                        <Package className="w-4 h-4 text-[hsl(var(--accent))] mb-1.5" />
                        <div className="text-xs font-semibold text-foreground">
                          {product.mounting_method}
                        </div>
                        <div className="text-[10px] text-muted-foreground uppercase tracking-wide">
                          Mounting
                        </div>
                      </div>
                    )}
                    
                  </div>
                </CardContent>
              </Card>

              {/* Detailed Description - REMOVED, moved to header */}

              {/* CTA Buttons - TIGHTER */}
              <Card>
                <CardContent className="pt-4 space-y-2">
                  <Button 
                    className="w-full h-11 bg-foreground text-background hover:bg-foreground/90 text-sm"
                    size="lg"
                    data-testid="request-quote-button"
                  >
                    <FileText className="w-4 h-4 mr-2" />
                    Request Quote
                  </Button>
                  <Button 
                    className="w-full h-11 text-sm"
                    variant="secondary"
                    size="lg"
                    data-testid="find-distributor-button"
                  >
                    <Search className="w-4 h-4 mr-2" />
                    Find a Distributor
                  </Button>
                  <div className="grid grid-cols-2 gap-2">
                    <Button 
                      variant="outline"
                      size="sm"
                      className="text-xs"
                      data-testid="download-catalog-button"
                    >
                      <Download className="w-3.5 h-3.5 mr-1.5" />
                      Catalog
                    </Button>
                    <Button 
                      variant="outline"
                      size="sm"
                      className="text-xs"
                      data-testid="download-datasheet-button"
                    >
                      <Download className="w-3.5 h-3.5 mr-1.5" />
                      Datasheet
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* Order Code & Downloads - TIGHTER */}
              <Card>
                <CardContent className="pt-4">
                  <div className="flex items-center justify-between mb-2.5">
                    <div>
                      <p className="text-[10px] uppercase tracking-wider text-muted-foreground mb-1">
                        ORDER CODE
                      </p>
                      <code className="font-mono text-xs font-semibold">
                        {product.product_id || product.sku}
                      </code>
                    </div>
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => handleCopySKU(product.product_id || product.sku)}
                    >
                      <Copy className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                  <Separator className="my-2.5" />
                  <div className="space-y-1.5">
                    <Button 
                      variant="outline"
                      className="w-full justify-between text-xs h-10"
                      data-testid="download-technical-sheet"
                    >
                      <span className="flex items-center gap-2">
                        <FileText className="w-3.5 h-3.5 text-[hsl(var(--accent))]" />
                        Technical Datasheet
                      </span>
                      <Download className="w-3.5 h-3.5" />
                    </Button>
                    <Button 
                      variant="outline"
                      className="w-full justify-between text-xs h-10"
                      data-testid="download-ies-file"
                    >
                      <span className="flex items-center gap-2">
                        <FileText className="w-3.5 h-3.5 text-[hsl(var(--accent))]" />
                        IES File
                      </span>
                      <Download className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {/* Certifications - TIGHTER */}
              <Card>
                <CardContent className="pt-4">
                  <div className="flex items-center gap-2 mb-2.5">
                    <Shield className="w-4 h-4 text-muted-foreground" />
                    <span className="text-xs font-semibold uppercase tracking-wide">
                      Certifications & Compliance
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    <Badge variant="outline" className="text-xs">CE</Badge>
                    <Badge variant="outline" className="text-xs">RoHS</Badge>
                    {(product.ip_rating || baseSpecs.ip_rating) && (
                      <Badge variant="outline" className="text-xs font-mono">
                        {product.ip_rating || baseSpecs.ip_rating}
                      </Badge>
                    )}
                    <Badge variant="outline" className="text-xs">5 Year Warranty</Badge>
                  </div>
                </CardContent>
              </Card>

            </div>
          </div>


          {/* Product Configurator (if available) */}
          {configurator.options && Object.keys(configurator.options).length > 0 && (
            <div className="mb-8" data-testid="product-configurator-section">
              <ProductConfigurator product={product} />
            </div>
          )}

          {/* SKU List (if variants available) */}
          {product.skus && product.skus.length > 0 && (
            <div className="mb-8" data-testid="product-sku-list-section">
              <ProductSKUList product={product} />
            </div>
          )}

          {/* Compatible Accessories */}
          {product.product_id && (
            <div className="mb-8" data-testid="compatible-accessories-section">
              <CompatibleAccessories productId={product.product_id} />
            </div>
          )}

          {/* Full-Width Technical Specifications Tabs - SMALLER FONTS */}
          <div className="mb-10">
            <Card className="border-border shadow-sm">
              <Tabs defaultValue="overview" className="w-full">
                <CardHeader className="pb-2">
                  <TabsList className="grid w-full grid-cols-4 h-auto p-0.5 bg-muted/50">
                    <TabsTrigger 
                      value="overview"
                      className="py-2 text-xs data-[state=active]:bg-foreground data-[state=active]:text-background"
                      data-testid="tab-overview"
                    >
                      <FileText className="w-3.5 h-3.5 mr-1.5" />
                      Overview
                    </TabsTrigger>
                    <TabsTrigger 
                      value="specifications"
                      className="py-2 text-xs data-[state=active]:bg-foreground data-[state=active]:text-background"
                      data-testid="tab-specifications"
                    >
                      <FileText className="w-3.5 h-3.5 mr-1.5" />
                      Technical Specs
                    </TabsTrigger>
                    <TabsTrigger 
                      value="installation"
                      className="py-2 text-xs data-[state=active]:bg-foreground data-[state=active]:text-background"
                      data-testid="tab-installation"
                    >
                      <Ruler className="w-3.5 h-3.5 mr-1.5" />
                      Installation
                    </TabsTrigger>
                    <TabsTrigger 
                      value="applications"
                      className="py-2 text-xs data-[state=active]:bg-foreground data-[state=active]:text-background"
                      data-testid="tab-applications"
                    >
                      <Lightbulb className="w-3.5 h-3.5 mr-1.5" />
                      Applications
                    </TabsTrigger>
                  </TabsList>
                </CardHeader>
                
                <CardContent className="pt-4">
                
                  {/* Overview Tab - Product Description */}
                  <TabsContent value="overview" className="mt-0">
                    <div className="max-w-4xl">
                      <h3 className="text-sm font-semibold mb-3">About DUSTIN LA1163</h3>
                      {product.long_description ? (
                        <p className="text-sm text-muted-foreground leading-relaxed mb-4">
                          {product.long_description}
                        </p>
                      ) : (
                        <p className="text-sm text-muted-foreground leading-relaxed mb-4">
                          The DUSTIN LA1163 is a premium linear inground LED fixture designed for luxury architectural projects. 
                          Featuring multiple color options including 3000K, 4000K, RGB, RGBW, and Tunable White, 
                          this versatile fixture is perfect for high-end hospitality and residential applications in Dubai-style architecture.
                        </p>
                      )}
                      
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                        <div className="rounded-lg border border-border bg-muted/20 p-4">
                          <h4 className="text-xs uppercase tracking-wider text-muted-foreground font-semibold mb-2">
                            KEY FEATURES
                          </h4>
                          <ul className="text-xs text-muted-foreground space-y-1.5">
                            <li>• 5 Color Modes: 3000K, 4000K, RGB, RGBW, Tunable White</li>
                            <li>• IP67 Rated - Full weatherproof protection</li>
                            <li>• Linear form factor (1000mm x 36mm)</li>
                            <li>• 24VDC low voltage operation</li>
                            <li>• Multiple finish options available</li>
                          </ul>
                        </div>
                        <div className="rounded-lg border border-border bg-muted/20 p-4">
                          <h4 className="text-xs uppercase tracking-wider text-muted-foreground font-semibold mb-2">
                            IDEAL APPLICATIONS
                          </h4>
                          <ul className="text-xs text-muted-foreground space-y-1.5">
                            <li>• Luxury hotel entrances & pathways</li>
                            <li>• Villa pool surrounds & decks</li>
                            <li>• Architectural landscape features</li>
                            <li>• Commercial plaza lighting</li>
                            <li>• High-end residential projects</li>
                          </ul>
                        </div>
                      </div>
                    </div>
                  </TabsContent>
                  {/* Technical Specifications Tab */}
                  <TabsContent value="specifications" className="mt-0">
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                      
                      {/* Electrical */}
                      <div>
                        <h4 className="text-xs uppercase tracking-wider text-muted-foreground font-semibold mb-2.5">
                          ELECTRICAL
                        </h4>
                        <div className="space-y-1.5">
                        {product.power_numeric && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Power:</span>
                            <span className="text-xs font-mono font-semibold">{product.power_numeric}W</span>
                          </div>
                        )}
                        {(product.input_voltage || baseSpecs.input) && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Voltage:</span>
                            <span className="text-xs font-mono font-semibold">{product.input_voltage || baseSpecs.input}</span>
                          </div>
                        )}
                        {product.lumen_numeric && (
                          <div className="flex justify-between py-1.5 border-b border-border">
                            <span className="text-xs text-muted-foreground">Lumens:</span>
                            <span className="text-xs font-mono font-semibold">{product.lumen_numeric}lm</span>
                          </div>
                        )}
                        {product.color_temp && (
                          <div className="flex justify-between py-1.5 border-b border-border">
                            <span className="text-xs text-muted-foreground">CCT:</span>
                            <span className="text-xs font-mono font-semibold">{product.color_temp}K</span>
                          </div>
                        )}
                        {product.cri && (
                          <div className="flex justify-between py-1.5 border-b border-border">
                            <span className="text-xs text-muted-foreground">CRI:</span>
                            <span className="text-xs font-mono font-semibold">{product.cri}</span>
                          </div>
                        )}
                      </div>
                    </div>
                    
                    {/* Physical */}
                    <div>
                      <h4 className="text-xs uppercase tracking-wider text-muted-foreground font-semibold mb-2.5">
                        PHYSICAL
                      </h4>
                      <div className="space-y-1.5">
                        {(product.dimension || baseSpecs.dimension) && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Dimensions:</span>
                            <span className="text-xs font-mono font-semibold">{product.dimension || baseSpecs.dimension}</span>
                          </div>
                        )}
                        {product.cut_out && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Cut-Out:</span>
                            <span className="text-xs font-mono font-semibold">{product.cut_out}</span>
                          </div>
                        )}
                        {product.material && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Material:</span>
                            <span className="text-xs font-semibold">{product.material}</span>
                          </div>
                        )}
                        {product.body_finish && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Finish:</span>
                            <span className="text-xs font-semibold">{product.body_finish}</span>
                          </div>
                        )}
                        {product.beam_angle && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Beam:</span>
                            <span className="text-xs font-mono font-semibold">{product.beam_angle}°</span>
                          </div>
                        )}
                      </div>
                    </div>
                    
                    {/* Product Info */}
                    <div>
                      <h4 className="text-xs uppercase tracking-wider text-muted-foreground font-semibold mb-2.5">
                        PRODUCT INFO
                      </h4>
                      <div className="space-y-1.5">
                        {product.category && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Category:</span>
                            <span className="text-xs font-semibold">{product.category}</span>
                          </div>
                        )}
                        {(product.series || baseSpecs.series) && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Series:</span>
                            <span className="text-xs font-semibold">{product.series || baseSpecs.series}</span>
                          </div>
                        )}
                        {product.mounting_method && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Mounting:</span>
                            <span className="text-xs font-semibold">{product.mounting_method}</span>
                          </div>
                        )}
                        {product.application && (
                          <div className="flex justify-between py-1 border-b border-border/60">
                            <span className="text-xs text-muted-foreground">Application:</span>
                            <span className="text-xs font-semibold capitalize">{product.application}</span>
                          </div>
                        )}
                      </div>
                    </div>
                    
                  </div>
                </TabsContent>

                {/* Installation Tab */}
                <TabsContent value="installation" className="mt-0">
                  <div className="max-w-3xl">
                    <p className="text-sm text-muted-foreground mb-3 leading-relaxed">
                      {product.mounting_method ? 
                        `This product uses ${product.mounting_method} installation method. Professional installation is recommended to ensure optimal performance and compliance with local electrical codes.` :
                        'Professional installation recommended. Ensure compliance with local electrical codes and regulations.'
                      }
                    </p>
                    
                    {(product.dimension || baseSpecs.dimension) && (
                      <div className="rounded-lg border border-border bg-muted/20 p-3.5 mb-2.5">
                        <div className="flex items-start gap-2.5">
                          <Ruler className="w-4 h-4 text-[hsl(var(--accent))] flex-shrink-0 mt-0.5" />
                          <div>
                            <p className="text-[10px] uppercase tracking-wider text-muted-foreground mb-1 font-semibold">
                              PRODUCT DIMENSIONS
                            </p>
                            <p className="font-mono text-xs font-semibold">
                              {product.dimension || baseSpecs.dimension}
                            </p>
                          </div>
                        </div>
                      </div>
                    )}
                    
                    {product.cut_out && (
                      <div className="rounded-lg border border-border bg-muted/20 p-3.5">
                        <div className="flex items-start gap-2.5">
                          <Ruler className="w-4 h-4 text-[hsl(var(--accent))] flex-shrink-0 mt-0.5" />
                          <div>
                            <p className="text-[10px] uppercase tracking-wider text-muted-foreground mb-1 font-semibold">
                              CUT-OUT REQUIRED
                            </p>
                            <p className="font-mono text-xs font-semibold">
                              {product.cut_out}
                            </p>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </TabsContent>

                {/* Applications Tab */}
                <TabsContent value="applications" className="mt-0">
                  <div className="max-w-3xl">
                    <p className="text-sm text-muted-foreground mb-3 leading-relaxed">
                      This product is designed for professional architectural lighting applications in high-end hospitality and luxury residential projects.
                    </p>
                    
                    <div className="flex flex-wrap gap-1.5">
                      {(Array.isArray(product.application) ? product.application : [product.application]).filter(Boolean).map((app, idx) => (
                        <Badge 
                          key={idx}
                          variant="secondary" 
                          className="text-xs px-2.5 py-1"
                          data-testid={`application-badge-${idx}`}
                        >
                          {app.replace(/\b\w/g, l => l.toUpperCase())}
                        </Badge>
                      ))}
                      
                      {/* Default applications */}
                      <Badge variant="secondary" className="text-xs px-2.5 py-1">
                        Hotels & Resorts
                      </Badge>
                      <Badge variant="secondary" className="text-xs px-2.5 py-1">
                        Luxury Residences
                      </Badge>
                      <Badge variant="secondary" className="text-xs px-2.5 py-1">
                        Commercial Spaces
                      </Badge>
                      <Badge variant="secondary" className="text-xs px-2.5 py-1">
                        Architectural Projects
                      </Badge>
                    </div>
                  </div>
                </TabsContent>
              </CardContent>
            </Tabs>
          </Card>
          </div>
          
          {/* Related Products CTA - SMALLER */}
          <div className="text-center py-8 border-t border-border">
            <h3 className="text-xl font-semibold mb-2 tracking-tight">
              Explore More from {product.family || 'This Collection'}
            </h3>
            <p className="text-sm text-muted-foreground mb-4 max-w-2xl mx-auto">
              Discover additional products in the {product.family || product.collection_slug?.replace('lumi-', 'LUMI ')} range
            </p>
            <Button 
              size="default"
              variant="outline"
              onClick={() => {
                if (product.family && product.collection_slug) {
                  navigate(getFamilyUrl(product.collection_slug, product.family));
                } else if (product.collection_slug) {
                  navigate(getCollectionUrl(product.collection_slug));
                } else {
                  navigate('/products/catalog');
                }
              }}
              className="border-[hsl(var(--accent))] text-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/10"
              data-testid="view-collection-button"
            >
              {product.family ? `View ${product.family} Family` : 'View Full Collection'}
              <ChevronRight className="w-4 h-4 ml-1.5" />
            </Button>
          </div>
        </div>
      </div>

      {/* Fullscreen Image Dialog */}
      {fullscreenImage && (
        <Dialog open={!!fullscreenImage} onOpenChange={() => setFullscreenImage(null)}>
          <DialogContent className="max-w-[95vw] max-h-[95vh] p-0">
            <div className="relative flex items-center justify-center bg-white" style={{ minHeight: '90vh', padding: '100px' }}>
              <img 
                src={fullscreenImage}
                alt={product.name}
                className="max-w-full max-h-[80vh] object-contain"
                style={{
                  filter: 'contrast(1.12) saturate(1.10) brightness(1.04) drop-shadow(0 15px 40px rgba(0,0,0,0.2))',
                  imageRendering: '-webkit-optimize-contrast'
                }}
              />
            </div>
          </DialogContent>
        </Dialog>
      )}
    </>
  );
}
