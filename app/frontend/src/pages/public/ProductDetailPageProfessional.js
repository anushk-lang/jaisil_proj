import React, { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { 
  ArrowLeft, Download, Copy, Check, Share2, ZoomIn, ChevronRight,
  FileText, Zap, Lightbulb, Shield, Ruler, Weight, Thermometer,
  Activity, Info, ExternalLink, Plus, Package, Search, Filter,
  ChevronDown, Grid3x3, Eye, Settings
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Skeleton } from '@/components/ui/skeleton';
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from '@/components/ui/breadcrumb';
import { toast } from 'sonner';
import SEO, { generateProductSchema, generateBreadcrumbSchema } from '../../components/SEO';
import ProductConfigurator from '../../components/ProductConfigurator';
import ProductSKUList from '../../components/ProductSKUList';
import CompatibleAccessories from '../../components/CompatibleAccessories';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || import.meta.env.REACT_APP_BACKEND_URL;

function ProductDetailPageProfessional({ productIdOverride, pimContext }) {
  const params = useParams();
  const productId = productIdOverride || params.productId;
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
  const [skuSearch, setSkuSearch] = useState('');
  const [skuFilter, setSkuFilter] = useState('all');

  // Normalize images: handle both string URLs and {url:'...'} objects, deduplicate
  // Order: 1) Product-specific image, 2) Catalogue hero, 3) Application images
  const galleryImages = useMemo(() => {
    if (!product) return [];
    const rawImgs = product.images || [];
    const seen = new Set();
    const productImages = [];   // Product-specific images (e.g. /product-images/L01123.jpg)
    const catalogueHero = [];   // PDF catalogue hero (e.g. /pdf-extracted/AIKEN_hero.jpeg)
    const appImages = [];       // Application/in-use images
    const otherImages = [];     // Everything else

    const baseCode = (product.base_code || '').toLowerCase();

    const classify = (url) => {
      if (!url || seen.has(url) || url.includes('placeholder') || url.includes('[object')) return;
      seen.add(url);
      const lower = url.toLowerCase();
      if (lower.includes('_scene.') || lower.includes('_app_') || (lower.includes('_p') && lower.includes('_img'))) {
        appImages.push(url);
      } else if (lower.includes('_hero.') && lower.includes('pdf-extracted')) {
        catalogueHero.push(url);
      } else if (lower.includes('/product-images/') || lower.includes('_product.')) {
        productImages.push(url);
      } else {
        otherImages.push(url);
      }
    };

    // Process hero_image
    const hero = product.hero_image || product.primary_image || '';
    if (hero && typeof hero === 'string') classify(hero);

    // Process all images
    for (const img of rawImgs) {
      const url = typeof img === 'object' && img !== null
        ? (img.url || img.src || '')
        : String(img || '');
      classify(url);
    }

    return [...productImages, ...catalogueHero, ...otherImages, ...appImages];
  }, [product]);  
  // Fetch product data
  useEffect(() => {
    const fetchProduct = async () => {
      try {
        setLoading(true);
        const response = await fetch(`${BACKEND_URL}/api/product-catalog/${productId}`);
        if (!response.ok) {
          throw new Error('Product not found');
        }
        const data = await response.json();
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
  }, [productId]);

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
      <div className="min-h-screen bg-background pt-20">
        <div className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Skeleton className="h-8 w-64 mb-6" />
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            <div className="lg:col-span-7">
              <Skeleton className="h-[520px] w-full" />
            </div>
            <div className="lg:col-span-5">
              <Skeleton className="h-64 w-full" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="min-h-screen bg-background pt-20 flex items-center justify-center">
        <Card className="max-w-md">
          <CardContent className="pt-6 text-center">
            <Package className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
            <h2 className="text-xl font-semibold mb-2">Product Not Found</h2>
            <p className="text-muted-foreground mb-4">The product you're looking for doesn't exist or has been removed.</p>
            <Button onClick={() => navigate('/products/catalog')}>
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back to Catalog
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const productSchema = generateProductSchema(product);
  const siteBase = window.location.origin;
  const collectionSlug = pimContext?.collection || product.collection_slug || 'lumi-indoor';
  const familySlug = product.family ? product.family.toLowerCase().replace(/\s+/g, '-') : '';
  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: `${siteBase}/` },
    { name: 'Products', url: `${siteBase}/products/catalog` },
    ...(product.family ? [{ name: product.family, url: `${siteBase}/${collectionSlug}/${familySlug}` }] : []),
    { name: product.base_code || product.name, url: window.location.href }
  ]);

  // Extract key specs — merge configurator options with top-level enriched fields
  const configurator = product.configurator || {};
  const rawOpts = configurator.options || {};
  const baseSpecs = product.base_specifications || {};

  // Enriched catalogue data — prefer enriched fields when they have MORE data
  const enrichedCCT = product.cct_options || [];
  const rawCCT = rawOpts.color_temperature || [];
  const enrichedCRI = product.cri_values || [];
  const rawCRI = rawOpts.cri || [];
  const enrichedFinishes = product.colors || [];
  const rawFinishes = rawOpts.body_finish || [];

  const options = {
    ...rawOpts,
    color_temperature: enrichedCCT.length >= rawCCT.length ? enrichedCCT : rawCCT,
    cri: enrichedCRI.length >= rawCRI.length ? enrichedCRI : (rawCRI.length ? rawCRI.map(v => String(v).startsWith('CRI') ? v : `CRI ${v}`) : []),
    beam_angle: rawOpts.beam_angle?.length ? rawOpts.beam_angle : (product.beam_angle ? [product.beam_angle] : []),
    body_finish: enrichedFinishes.length >= rawFinishes.length ? enrichedFinishes : rawFinishes,
    dimension: rawOpts.dimension?.length ? rawOpts.dimension : (product.dimension ? [product.dimension] : []),
  };
  const enrichedIpRating = product.ip_rating || baseSpecs.ip_rating;
  const enrichedPower = product.power;
  const enrichedLumen = product.lumen_output;
  const enrichedInput = product.input_voltage;
  const enrichedDimming = product.dimming_options || [];
  const enrichedOptics = product.optics;
  
  // Get first SKU for default specs
  const firstSKU = product.available_skus?.[0] || '';
  const skuParts = firstSKU.split('.');
  
  return (
    <>
      <SEO 
        title={`${product.name} | ${product.family || 'LUMIBRIGHT'} Professional Lighting`}
        description={product.description || `${product.name} - Professional architectural lighting solution from LUMIBRIGHT.`}
        keywords={`${product.name}, ${product.family}, ${product.category_slug}, professional lighting, architectural lighting, LED lighting`}
        image={product.primary_image}
        schema={[productSchema, breadcrumbSchema]}
      />

      <div className="min-h-screen bg-background pt-20">
        {/* Container */}
        <div className="max-w-[1200px] 2xl:max-w-[1320px] mx-auto px-4 sm:px-6 lg:px-8 py-6 lg:py-8">
          
          {/* Breadcrumb */}
          <Breadcrumb className="mb-6" data-testid="product-breadcrumb">
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink href="/">Home</BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbLink href="/products/catalog">Products</BreadcrumbLink>
              </BreadcrumbItem>
              {(pimContext?.collection || product.collection_slug) && (
                <>
                  <BreadcrumbSeparator />
                  <BreadcrumbItem>
                    <BreadcrumbLink href={`/${pimContext?.collection || product.collection_slug}`}>
                      {(pimContext?.collection || product.collection_slug || '').replace(/-/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                    </BreadcrumbLink>
                  </BreadcrumbItem>
                </>
              )}
              {product.family && (
                <>
                  <BreadcrumbSeparator />
                  <BreadcrumbItem>
                    <BreadcrumbLink href={`/${pimContext?.collection || product.collection_slug || 'lumi-indoor'}/${product.family.toLowerCase().replace(/\s+/g, '-')}`}>
                      {product.family}
                    </BreadcrumbLink>
                  </BreadcrumbItem>
                </>
              )}
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbPage data-testid="breadcrumb-product-name">{product.base_code || product.name}</BreadcrumbPage>
              </BreadcrumbItem>
            </BreadcrumbList>
          </Breadcrumb>

          {/* Product Header */}
          <div className="mb-4">
            {/* Family Kicker + Badges */}
            <div className="flex flex-wrap items-center gap-2 mb-2">
              {product.family && (
                <span className="text-xs uppercase tracking-wider text-muted-foreground font-medium">
                  {product.family}
                </span>
              )}
              {(pimContext?.collection || product.collection_slug) && (
                <Link to={`/${pimContext?.collection || product.collection_slug}`}>
                  <Badge variant="secondary" className="text-xs cursor-pointer hover:bg-secondary/80" data-testid="collection-badge-link">
                    {(pimContext?.collection || product.collection_slug || '').replace(/-/g, ' ').toUpperCase()}
                  </Badge>
                </Link>
              )}
              {product.mounting_types && product.mounting_types.length > 0 && (
                <Badge variant="outline" className="text-xs">
                  {product.mounting_types[0]}
                </Badge>
              )}
              {baseSpecs.ip_rating && (
                <Badge variant="outline" className="text-xs">
                  {baseSpecs.ip_rating}
                </Badge>
              )}
            </div>

            {/* Product Title + SKU */}
            <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 mb-4">
              <div className="flex-1">
                <h1 
                  className="font-display tracking-[-0.015em] leading-[1.08] text-xl sm:text-2xl lg:text-3xl mb-2"
                  data-testid="product-name"
                >
                  {product.name.split(' ').length > 1 ? (
                    <>
                      <span style={{fontWeight: 300}}>{product.name.split(' ')[0]} </span>
                      <span style={{fontWeight: 700}}>{product.name.split(' ').slice(1).join(' ')}</span>
                    </>
                  ) : (
                    <span style={{fontWeight: 700}}>{product.name}</span>
                  )}
                </h1>
                <div className="flex items-center gap-2">
                  <code 
                    className="font-mono text-xs sm:text-sm bg-muted px-3 py-1.5 rounded-md border border-border"
                    data-testid="product-base-code"
                  >
                    BASE: {product.base_code}
                  </code>
                  <TooltipProvider>
                    <Tooltip>
                      <TooltipTrigger asChild>
                        <Button 
                          variant="ghost" 
                          size="sm" 
                          onClick={() => handleCopySKU(product.base_code)}
                          data-testid="copy-base-code-button"
                        >
                          {codeCopied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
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
                  <Share2 className="w-4 h-4 sm:mr-2" />
                  <span className="hidden sm:inline">Share</span>
                </Button>
                <Button 
                  variant="outline" 
                  size="sm"
                  data-testid="add-to-project-button"
                >
                  <Plus className="w-4 h-4 sm:mr-2" />
                  <span className="hidden sm:inline">Add to Project</span>
                </Button>
              </div>
            </div>

            {/* Description */}
            {product.description && (
              <p className="text-sm text-muted-foreground max-w-3xl">
                {product.description}
              </p>
            )}
          </div>

          {/* Main Grid Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 mb-10">
            
            {/* Left Column: Image Gallery */}
            <div className="lg:col-span-7">
              <Card className="border-border overflow-hidden">
                <div className="bg-[#f8f8f8] flex items-center justify-center relative" style={{ aspectRatio: '4/3' }}>
                  {galleryImages.length > 0 ? (
                    <>
                      <img 
                        src={galleryImages[selectedImage] || galleryImages[0]}
                        alt={product.name}
                        className="w-full h-full object-contain cursor-zoom-in p-4"
                        data-testid="product-main-image"
                        onClick={() => setFullscreenImage(galleryImages[selectedImage] || galleryImages[0])}
                      />
                      <Button
                        variant="secondary"
                        size="sm"
                        className="absolute top-4 right-4"
                        onClick={() => setFullscreenImage(galleryImages[selectedImage] || galleryImages[0])}
                        data-testid="zoom-image-button"
                      >
                        <ZoomIn className="w-4 h-4" />
                      </Button>
                    </>
                  ) : (
                    <div className="flex flex-col items-center justify-center text-muted-foreground">
                      <Lightbulb className="w-16 h-16 mb-3 opacity-20" />
                      <p className="text-sm">Product image not available</p>
                    </div>
                  )}
                </div>
                
                {/* Thumbnails */}
                {galleryImages.length > 1 && (
                  <div className="p-4 border-t border-border">
                    <ScrollArea className="w-full">
                      <div className="flex gap-2">
                        {galleryImages.map((imgUrl, idx) => (
                          <button
                            key={idx}
                            onClick={() => setSelectedImage(idx)}
                            className={`flex-shrink-0 w-16 h-16 sm:w-20 sm:h-20 rounded-md border-2 overflow-hidden transition-all ${
                              selectedImage === idx 
                                ? 'border-accent' 
                                : 'border-border hover:border-accent/50'
                            }`}
                            data-testid={`product-thumbnail-${idx}`}
                          >
                            <img 
                              src={imgUrl} 
                              alt={`${product.name} view ${idx + 1}`}
                              className="w-full h-full object-contain p-1"
                            />
                          </button>
                        ))}
                      </div>
                    </ScrollArea>
                  </div>
                )}
              </Card>
            </div>

            {/* Right Column: Quick Specs + Actions (Sticky) */}
            <div className="lg:col-span-5">
              <div className="lg:sticky lg:top-24 space-y-6">
                
                {/* Quick Specs "At a Glance" - Bento Grid */}
                <Card data-testid="quick-specs-section">
                  <CardHeader>
                    <CardTitle className="text-base sm:text-lg font-display tracking-[-0.01em]">
                      Specifications at a Glance
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-3">
                      
                      {/* Power */}
                      {enrichedPower && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-power">
                          <Zap className="w-4 h-4 text-amber-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {enrichedPower}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Power
                          </div>
                        </div>
                      )}

                      {/* Lumen Output */}
                      {enrichedLumen && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-lumen">
                          <Lightbulb className="w-4 h-4 text-yellow-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {enrichedLumen}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Lumen Output
                          </div>
                        </div>
                      )}

                      {/* CCT - show ALL values */}
                      {options.color_temperature && options.color_temperature.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3 col-span-2" data-testid="spec-tile-cct">
                          <Thermometer className="w-4 h-4 text-orange-400 mb-1.5" />
                          <div className="flex flex-wrap gap-1.5 mb-1">
                            {options.color_temperature.map((cct, i) => (
                              <span key={i} className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                                {cct}
                              </span>
                            ))}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Available Colour Temperatures
                          </div>
                        </div>
                      )}

                      {/* CRI - show ALL values */}
                      {options.cri && options.cri.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-cri">
                          <Eye className="w-4 h-4 text-purple-500 mb-1.5" />
                          <div className="flex flex-wrap gap-1 mb-1">
                            {options.cri.map((c, i) => (
                              <span key={i} className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-purple-50 text-purple-700 border border-purple-200">
                                {String(c).startsWith('CRI') ? c : `CRI ${c}`}
                              </span>
                            ))}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Colour Rendering Index
                          </div>
                        </div>
                      )}

                      {/* IP Rating */}
                      {enrichedIpRating && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-ip">
                          <Shield className="w-4 h-4 text-blue-500 mb-1.5" />
                          <div className="font-display text-base sm:text-lg font-semibold">
                            {enrichedIpRating}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Protection Rating
                          </div>
                        </div>
                      )}

                      {/* Beam Angle */}
                      {options.beam_angle && options.beam_angle.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-beam">
                          <Activity className="w-4 h-4 text-green-500 mb-1.5" />
                          <div className="font-display text-base sm:text-lg font-semibold">
                            {options.beam_angle.join(' / ')}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Beam Angle
                          </div>
                        </div>
                      )}

                      {/* UGR / Optics */}
                      {(product.ugr_rating || enrichedOptics) && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-ugr">
                          <Eye className="w-4 h-4 text-indigo-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {product.ugr_rating || enrichedOptics}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            UGR / Optics
                          </div>
                        </div>
                      )}

                      {/* Input Voltage */}
                      {enrichedInput && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-input">
                          <Zap className="w-4 h-4 text-cyan-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {enrichedInput}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Input
                          </div>
                        </div>
                      )}

                      {/* Cutout Size */}
                      {product.cutout_size && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-cutout">
                          <Ruler className="w-4 h-4 text-rose-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {product.cutout_size}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Cutout Size
                          </div>
                        </div>
                      )}

                      {/* Physical / Body Dimensions */}
                      {product.body_dimensions && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3" data-testid="spec-tile-body-dim">
                          <Ruler className="w-4 h-4 text-teal-500 mb-1.5" />
                          <div className="font-display text-sm sm:text-base font-semibold">
                            {product.body_dimensions}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Body Dimensions
                          </div>
                        </div>
                      )}

                      {/* Body Finish - show ALL */}
                      {options.body_finish && options.body_finish.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3 col-span-2" data-testid="spec-tile-finish">
                          <Package className="w-4 h-4 text-stone-500 mb-1.5" />
                          <div className="flex flex-wrap gap-2 mb-1">
                            {options.body_finish.map((f, i) => (
                              <span key={i} className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border"
                                style={{
                                  backgroundColor: f.toLowerCase().includes('black') ? '#1a1a1a' : f.toLowerCase().includes('white') ? '#fafafa' : '#f5f5f5',
                                  color: f.toLowerCase().includes('black') ? '#fff' : '#333',
                                  borderColor: f.toLowerCase().includes('black') ? '#333' : '#ddd',
                                }}>
                                <span className="w-2.5 h-2.5 rounded-full border" style={{
                                  backgroundColor: f.toLowerCase().includes('black') ? '#000' : f.toLowerCase().includes('white') ? '#fff' : '#888',
                                  borderColor: '#999',
                                }} />
                                {f}
                              </span>
                            ))}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Available Finishes
                          </div>
                        </div>
                      )}

                      {/* Dimming Options - show ALL */}
                      {enrichedDimming.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-2.5 sm:p-3 col-span-2" data-testid="spec-tile-dimming">
                          <Settings className="w-4 h-4 text-slate-500 mb-1.5" />
                          <div className="flex flex-wrap gap-1.5 mb-1">
                            {enrichedDimming.map((d, i) => (
                              <span key={i} className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200">
                                {d}
                              </span>
                            ))}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Dimming Options
                          </div>
                        </div>
                      )}

                      {/* Mounting */}
                      {product.mounting_types && product.mounting_types.length > 0 && (
                        <div className="rounded-md border border-border bg-card p-3.5 col-span-2" data-testid="spec-tile-mounting">
                          <Grid3x3 className="w-4 h-4 text-muted-foreground mb-1.5" />
                          <div className="font-display text-base sm:text-lg font-semibold">
                            {product.mounting_types.join(', ')}
                          </div>
                          <div className="text-[10px] sm:text-xs text-muted-foreground uppercase tracking-wide">
                            Mounting Type
                          </div>
                        </div>
                      )}

                    </div>
                  </CardContent>
                </Card>

                {/* Primary Actions */}
                <Card data-testid="primary-actions-section">
                  <CardContent className="pt-6 space-y-3">
                    <Button 
                      className="w-full h-12 bg-foreground text-background hover:bg-foreground/90"
                      size="lg"
                      data-testid="request-quote-button"
                    >
                      <FileText className="w-5 h-5 mr-2" />
                      Request Quote
                    </Button>
                    <Button 
                      className="w-full h-12"
                      variant="secondary"
                      size="lg"
                      data-testid="find-distributor-button"
                    >
                      <Search className="w-5 h-5 mr-2" />
                      Find a Distributor
                    </Button>
                    <div className="grid grid-cols-2 gap-2">
                      <Button 
                        variant="outline"
                        data-testid="download-catalog-button"
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Catalog
                      </Button>
                      <Button 
                        variant="outline"
                        data-testid="contact-sales-button"
                      >
                        <ExternalLink className="w-4 h-4 mr-2" />
                        Contact
                      </Button>
                    </div>
                  </CardContent>
                </Card>

                {/* Certifications */}
                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-2 mb-3">
                      <Shield className="w-5 h-5 text-muted-foreground" />
                      <span className="text-sm font-medium">Certifications & Compliance</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <Badge variant="outline" className="text-xs">CE</Badge>
                      <Badge variant="outline" className="text-xs">RoHS</Badge>
                      <Badge variant="outline" className="text-xs">{(enrichedIpRating || 'IP20').replace(/^(IP)+/i, 'IP')}</Badge>
                      <Badge variant="outline" className="text-xs">5 Year Warranty</Badge>
                    </div>
                  </CardContent>
                </Card>

                {/* Compatible Lamps */}
                {product.compatible_lamps && product.compatible_lamps.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <div className="flex items-center gap-2 mb-3">
                        <Zap className="w-5 h-5 text-amber-500" />
                        <span className="text-sm font-medium">Compatible Lamps ({product.lamp_type || 'LED'})</span>
                      </div>
                      <div className="space-y-2">
                        {product.compatible_lamps.slice(0, 4).map((lamp, idx) => (
                          <div key={idx} className="flex items-center justify-between text-xs border rounded-md p-2 bg-muted/30">
                            <div>
                              <span className="font-semibold">{lamp.code}</span>
                              <span className="text-muted-foreground ml-1">{lamp.name}</span>
                            </div>
                            <div className="flex gap-2 text-muted-foreground">
                              <span>{lamp.power}</span>
                              <span>{lamp.lumen}</span>
                            </div>
                          </div>
                        ))}
                        {product.compatible_lamps.length > 4 && (
                          <p className="text-xs text-muted-foreground text-center">+{product.compatible_lamps.length - 4} more options</p>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                )}

              </div>
            </div>
          </div>

          {/* Product Configurator — configure first, then browse all order codes */}
          {(Object.keys(configurator.options || {}).length > 0 || 
            (product.cct_options && product.cct_options.length > 0) ||
            (product.cri_values && product.cri_values.length > 0) ||
            (product.colors && product.colors.length > 0) ||
            (product.dimming_options && product.dimming_options.length > 0)) && (
            <div className="mb-10">
              <ProductConfigurator product={product} />
            </div>
          )}

          {/* SKU List Section */}
          <div className="mb-10">
            <ProductSKUList product={product} />
          </div>

          {/* Compatible Accessories Section */}
          <div className="mb-10">
            <CompatibleAccessories productId={product.product_id} />
          </div>

          {/* Technical Details Tabs */}
          <div className="mb-10">
            <Tabs defaultValue="specs" className="w-full">
              <TabsList className="w-full justify-start border-b rounded-none h-auto p-0 bg-transparent">
                <TabsTrigger value="specs" className="rounded-none border-b-2 border-transparent data-[state=active]:border-foreground">
                  Technical Specifications
                </TabsTrigger>
                <TabsTrigger value="downloads" className="rounded-none border-b-2 border-transparent data-[state=active]:border-foreground">
                  Downloads
                </TabsTrigger>
                <TabsTrigger value="installation" className="rounded-none border-b-2 border-transparent data-[state=active]:border-foreground">
                  Installation
                </TabsTrigger>
              </TabsList>

              <TabsContent value="specs" className="mt-6">
                <Card>
                  <CardContent className="pt-6">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-4">
                      <div>
                        <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground mb-3">Product Information</h3>
                        <dl className="space-y-2 text-sm">
                          {baseSpecs.category && (
                            <div className="flex justify-between">
                              <dt className="text-muted-foreground">Category:</dt>
                              <dd className="font-medium">{baseSpecs.category}</dd>
                            </div>
                          )}
                          {baseSpecs.series && (
                            <div className="flex justify-between">
                              <dt className="text-muted-foreground">Series:</dt>
                              <dd className="font-medium">{baseSpecs.series}</dd>
                            </div>
                          )}
                          {baseSpecs.art_no && (
                            <div className="flex justify-between">
                              <dt className="text-muted-foreground">Article No:</dt>
                              <dd className="font-medium font-mono text-xs">{baseSpecs.art_no}</dd>
                            </div>
                          )}
                          {product.family && (
                            <div className="flex justify-between">
                              <dt className="text-muted-foreground">Family:</dt>
                              <dd className="font-medium">{product.family}</dd>
                            </div>
                          )}
                        </dl>
                      </div>

                      <div>
                        <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground mb-3">Applications</h3>
                        <div className="flex flex-wrap gap-2">
                          {product.application_slugs && product.application_slugs.map((app, idx) => (
                            <Badge key={idx} variant="secondary">
                              {app.replace('-', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="downloads" className="mt-6">
                <Card>
                  <CardContent className="pt-6">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <Button variant="outline" className="justify-start h-auto py-4">
                        <FileText className="w-5 h-5 mr-3" />
                        <div className="text-left">
                          <div className="font-semibold">Product Datasheet</div>
                          <div className="text-xs text-muted-foreground">Technical specifications PDF</div>
                        </div>
                      </Button>
                      <Button variant="outline" className="justify-start h-auto py-4">
                        <Download className="w-5 h-5 mr-3" />
                        <div className="text-left">
                          <div className="font-semibold">IES/LDT Files</div>
                          <div className="text-xs text-muted-foreground">Photometric data</div>
                        </div>
                      </Button>
                      <Button variant="outline" className="justify-start h-auto py-4">
                        <FileText className="w-5 h-5 mr-3" />
                        <div className="text-left">
                          <div className="font-semibold">Installation Manual</div>
                          <div className="text-xs text-muted-foreground">Step-by-step guide</div>
                        </div>
                      </Button>
                      <Button variant="outline" className="justify-start h-auto py-4">
                        <Package className="w-5 h-5 mr-3" />
                        <div className="text-left">
                          <div className="font-semibold">BIM/Revit Objects</div>
                          <div className="text-xs text-muted-foreground">For architects</div>
                        </div>
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="installation" className="mt-6">
                <Card>
                  <CardContent className="pt-6">
                    <div className="prose prose-sm max-w-none">
                      <h3 className="text-lg font-semibold mb-4">Installation Information</h3>
                      <p className="text-muted-foreground mb-4">
                        Please refer to the installation manual for detailed mounting instructions. 
                        For professional installation, consult with a licensed electrician.
                      </p>
                      {product.mounting_types && product.mounting_types.length > 0 && (
                        <div>
                          <h4 className="text-base font-semibold mb-2">Mounting Type</h4>
                          <p className="text-muted-foreground">{product.mounting_types.join(', ')}</p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>

        </div>

        {/* Fullscreen Image Dialog */}
        <Dialog open={fullscreenImage !== null} onOpenChange={() => setFullscreenImage(null)}>
          <DialogContent className="max-w-[90vw] max-h-[90vh] p-0">
            <img 
              src={fullscreenImage} 
              alt={product.name}
              className="w-full h-full object-contain"
            />
          </DialogContent>
        </Dialog>
      </div>
    </>
  );
}

export default ProductDetailPageProfessional;
