import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { Skeleton } from '../../components/ui/skeleton';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Dialog, DialogContent, DialogTrigger } from '../../components/ui/dialog';
import { Card } from '../../components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Label } from '../../components/ui/label';
import ReactMarkdown from 'react-markdown';
import {
  ArrowLeft, Download, FileText, Box, ChevronRight,
  Image as ImageIcon, ExternalLink, Maximize2, ZoomIn, Copy, Check
} from 'lucide-react';

export default function ProductDetail() {
  const { productId } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedImage, setSelectedImage] = useState(0);
  
  // Configurator state
  const [selectedVariant, setSelectedVariant] = useState(null);
  const [selectedCCT, setSelectedCCT] = useState('');
  const [selectedFinish, setSelectedFinish] = useState('');
  const [selectedBeamAngle, setSelectedBeamAngle] = useState('');
  const [selectedDimming, setSelectedDimming] = useState('');
  const [selectedOptics, setSelectedOptics] = useState('');
  const [generatedOrderCode, setGeneratedOrderCode] = useState('');
  const [codeCopied, setCodeCopied] = useState(false);

  useEffect(() => {
    setLoading(true);
    api.get(`/product-catalog/${productId}`)
      .then(data => {
        setProduct(data);
        
        // Initialize with first variant if available
        if (data.variants && data.variants.length > 0) {
          setSelectedVariant(data.variants[0]);
        }
        
        // Initialize configuration options with defaults
        if (data.configuration_options) {
          setSelectedCCT(data.configuration_options.cct?.[0] || '');
          setSelectedFinish(data.configuration_options.finish?.[0] || '');
          setSelectedBeamAngle(data.configuration_options.beam_angle?.[0] || '');
          setSelectedDimming(data.configuration_options.dimming?.[0] || '');
          setSelectedOptics(data.configuration_options.optics?.[0] || '');
        }
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [productId]);
  
  // Generate order code when selections change
  useEffect(() => {
    if (selectedVariant && selectedCCT && selectedFinish && selectedDimming) {
      const code = generateOrderCode();
      setGeneratedOrderCode(code);
    }
  }, [selectedVariant, selectedCCT, selectedFinish, selectedBeamAngle, selectedDimming, selectedOptics]);
  
  const generateOrderCode = () => {
    if (!selectedVariant) return '';
    
    // Abbreviate finish
    const finishAbbr = {
      "White": "WH",
      "Black": "BK",
      "Chrome": "CH",
      "Gold": "GD",
      "Silver": "SL",
      "Matt White": "MW",
      "Matt Black": "MB",
      "Stainless Steel": "SS",
      "Anthracite": "AN",
      "Gray": "GR"
    }[selectedFinish] || selectedFinish.substring(0, 2).toUpperCase();
    
    // Abbreviate dimming
    const dimmingAbbr = {
      "Non-Dimmable": "ND",
      "DALI": "DALI",
      "Triac": "TRIAC",
      "0-10V": "0-10V"
    }[selectedDimming] || "ND";
    
    // Extract beam angle number
    const beam = selectedBeamAngle.replace("°", "").trim() || "STD";
    
    // Build order code
    return `${selectedVariant.item_code}-${selectedCCT}-${finishAbbr}-${beam}-${dimmingAbbr}`;
  };
  
  const copyOrderCode = () => {
    navigator.clipboard.writeText(generatedOrderCode);
    setCodeCopied(true);
    setTimeout(() => setCodeCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="pt-[72px]">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-10">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            <div className="lg:col-span-7"><Skeleton className="aspect-square rounded-xl" /></div>
            <div className="lg:col-span-5 space-y-4">
              <Skeleton className="h-8 w-3/4" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-32 w-full" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="pt-[72px]">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-20 text-center">
          <Box className="w-16 h-16 text-muted-foreground/30 mx-auto mb-6" />
          <h2 className="font-display text-2xl mb-4">Product not found</h2>
          <Link to="/catalog"><Button variant="outline">Back to Catalog</Button></Link>
        </div>
      </div>
    );
  }

  const allImages = product.images?.length > 0 ? product.images : (product.image_url ? [product.image_url] : []);
  const specs = product.specs || {};
  const aiSpecs = product.ai_structured_specs || {};

  // Organize specs into groups
  const specGroups = {
    'Electrical': {},
    'Optical': {},
    'Physical': {},
    'Other': {},
  };

  const electricalKeys = ['wattage', 'voltage', 'power', 'dimmable', 'dimming', 'driver', 'class'];
  const opticalKeys = ['cri', 'cct', 'beam', 'lumen', 'lux', 'efficacy', 'color', 'kelvin'];
  const physicalKeys = ['ip', 'ik', 'material', 'finish', 'weight', 'dimension', 'size', 'length', 'diameter', 'mounting'];

  Object.entries(specs).forEach(([key, value]) => {
    const kl = key.toLowerCase();
    if (electricalKeys.some(e => kl.includes(e))) {
      specGroups['Electrical'][key] = value;
    } else if (opticalKeys.some(o => kl.includes(o))) {
      specGroups['Optical'][key] = value;
    } else if (physicalKeys.some(p => kl.includes(p))) {
      specGroups['Physical'][key] = value;
    } else {
      specGroups['Other'][key] = value;
    }
  });

  return (
    <div className="pt-[72px]">
      {/* Breadcrumb */}
      <div className="border-b border-border bg-card">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-3">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Link to="/" className="hover:text-foreground">Home</Link>
            <ChevronRight className="w-3 h-3" />
            <Link to="/catalog" className="hover:text-foreground">Catalog</Link>
            {product.category && (
              <>
                <ChevronRight className="w-3 h-3" />
                <Link to={`/catalog?brand=${encodeURIComponent(product.category)}`} className="hover:text-foreground">
                  {product.category}
                </Link>
              </>
            )}
            <ChevronRight className="w-3 h-3" />
            <span className="text-foreground truncate max-w-[200px]">{product.name?.substring(0, 40)}</span>
          </div>
        </div>
      </div>

      <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-8 md:py-12">
        {/* Product Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12">
          {/* Gallery */}
          <div className="lg:col-span-7" data-testid="product-gallery">
            {/* Main Image */}
            <Dialog>
              <DialogTrigger asChild>
                <div className="aspect-square rounded-xl border border-border bg-muted overflow-hidden cursor-zoom-in relative group" data-testid="product-gallery-lightbox">
                  {allImages.length > 0 ? (
                    <img
                      src={allImages[selectedImage]}
                      alt={product.name}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center">
                      <ImageIcon className="w-20 h-20 text-muted-foreground/20" />
                    </div>
                  )}
                  <div className="absolute inset-0 bg-black/0 group-hover:bg-black/5 transition-colors flex items-center justify-center">
                    <ZoomIn className="w-8 h-8 text-white/0 group-hover:text-white/80 transition-colors drop-shadow-lg" />
                  </div>
                </div>
              </DialogTrigger>
              <DialogContent className="max-w-4xl p-0 overflow-hidden">
                {allImages.length > 0 && (
                  <img src={allImages[selectedImage]} alt={product.name} className="w-full h-auto" />
                )}
              </DialogContent>
            </Dialog>

            {/* Thumbnails */}
            {allImages.length > 1 && (
              <div className="flex gap-2 mt-3 overflow-x-auto pb-2">
                {allImages.map((img, i) => (
                  <button
                    key={i}
                    onClick={() => setSelectedImage(i)}
                    className={`w-16 h-16 rounded-lg border overflow-hidden flex-shrink-0 transition-all ${
                      i === selectedImage ? 'border-[hsl(var(--primary))] ring-2 ring-[hsl(var(--primary))]/20' : 'border-border'
                    }`}
                    data-testid="product-gallery-thumbnail"
                  >
                    <img src={img} alt={`${product.name} - Additional product image ${index + 1}`} className="w-full h-full object-cover" />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Product Info */}
          <div className="lg:col-span-5">
            <div className="lg:sticky lg:top-[90px]">
              {/* Category badge */}
              <div className="flex items-center gap-2 mb-3">
                {product.category && (
                  <Badge variant="secondary" className="text-xs">{product.category}</Badge>
                )}
                {product.subcategory && (
                  <Badge variant="outline" className="text-xs">{product.subcategory}</Badge>
                )}
              </div>

              {/* Product name */}
              <h1 className="font-display text-2xl sm:text-3xl font-semibold tracking-tight mb-2">
                {product.name}
              </h1>

              {/* SKU/Family */}
              <div className="flex items-center gap-4 mb-4">
                {product.family && (
                  <p className="font-mono text-sm text-muted-foreground">
                    Family: <span className="font-semibold text-foreground">{product.family}</span>
                  </p>
                )}
                {product.sku && (
                  <p className="font-mono text-sm text-muted-foreground">
                    Base SKU: <span className="font-semibold text-foreground">{product.sku}</span>
                  </p>
                )}
              </div>

              {/* Description */}
              {product.description && (
                <p className="text-sm text-muted-foreground leading-[1.7] mb-6">
                  {product.description}
                </p>
              )}

              <Separator className="my-6" />
              
              {/* PRODUCT CONFIGURATOR - Lumibright Order Code Builder */}
              {product.variants && product.variants.length > 0 && product.configuration_options && (
                <Card className="p-6 mb-6 bg-muted/30" data-testid="product-configurator">
                  <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                    <Box className="w-5 h-5" />
                    Configure Your Specification
                  </h3>
                  <p className="text-xs text-muted-foreground mb-6">
                    Select options below to generate your final order code
                  </p>
                  
                  {/* Variant Selector - Base Item Code */}
                  <div className="space-y-4 mb-6">
                    <div>
                      <Label className="text-xs font-semibold uppercase tracking-wider mb-2 block">
                        1. Select Base Model (Power & Size)
                      </Label>
                      <Select 
                        value={selectedVariant?.item_code || ''} 
                        onValueChange={(code) => {
                          const variant = product.variants.find(v => v.item_code === code);
                          setSelectedVariant(variant);
                        }}
                      >
                        <SelectTrigger className="w-full" data-testid="variant-selector">
                          <SelectValue placeholder="Choose power and size..." />
                        </SelectTrigger>
                        <SelectContent>
                          {product.variants.map((variant) => (
                            <SelectItem key={variant.item_code} value={variant.item_code}>
                              <div className="flex flex-col items-start">
                                <span className="font-mono text-sm">{variant.item_code}</span>
                                <span className="text-xs text-muted-foreground">
                                  {variant.power} • {variant.lumens}LM • {variant.dimensions?.cutout || variant.dimensions?.diameter || 'Standard'}
                                </span>
                              </div>
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    
                    {selectedVariant && (
                      <div className="grid grid-cols-2 gap-3 p-3 bg-background rounded-lg border text-xs">
                        <div>
                          <span className="text-muted-foreground">Power:</span>
                          <span className="ml-2 font-semibold">{selectedVariant.power}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Lumens:</span>
                          <span className="ml-2 font-semibold">{selectedVariant.lumens}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">IP Rating:</span>
                          <span className="ml-2 font-semibold">{selectedVariant.ip_rating}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Input:</span>
                          <span className="ml-2 font-semibold">{selectedVariant.input}</span>
                        </div>
                      </div>
                    )}
                  </div>
                  
                  <Separator className="my-6" />
                  
                  {/* Configuration Options */}
                  <div className="space-y-4">
                    <Label className="text-xs font-semibold uppercase tracking-wider mb-2 block">
                      2. Select Specification Options
                    </Label>
                    
                    {/* CCT Selection */}
                    {product.configuration_options.cct && product.configuration_options.cct.length > 0 && (
                      <div>
                        <Label className="text-xs mb-2 block">Color Temperature (CCT)</Label>
                        <Select value={selectedCCT} onValueChange={setSelectedCCT}>
                          <SelectTrigger data-testid="cct-selector">
                            <SelectValue placeholder="Select CCT..." />
                          </SelectTrigger>
                          <SelectContent>
                            {product.configuration_options.cct.map((cct) => (
                              <SelectItem key={cct} value={cct}>{cct}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    )}
                    
                    {/* Finish Selection */}
                    {product.configuration_options.finish && product.configuration_options.finish.length > 0 && (
                      <div>
                        <Label className="text-xs mb-2 block">Body Finish / Color</Label>
                        <Select value={selectedFinish} onValueChange={setSelectedFinish}>
                          <SelectTrigger data-testid="finish-selector">
                            <SelectValue placeholder="Select finish..." />
                          </SelectTrigger>
                          <SelectContent>
                            {product.configuration_options.finish.map((finish) => (
                              <SelectItem key={finish} value={finish}>{finish}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    )}
                    
                    {/* Beam Angle Selection */}
                    {product.configuration_options.beam_angle && product.configuration_options.beam_angle.length > 0 && (
                      <div>
                        <Label className="text-xs mb-2 block">Beam Angle</Label>
                        <Select value={selectedBeamAngle} onValueChange={setSelectedBeamAngle}>
                          <SelectTrigger data-testid="beam-angle-selector">
                            <SelectValue placeholder="Select beam angle..." />
                          </SelectTrigger>
                          <SelectContent>
                            {product.configuration_options.beam_angle.map((angle) => (
                              <SelectItem key={angle} value={angle}>{angle}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    )}
                    
                    {/* Optics Selection (if available) */}
                    {product.configuration_options.optics && product.configuration_options.optics.length > 0 && (
                      <div>
                        <Label className="text-xs mb-2 block">Optics Type</Label>
                        <Select value={selectedOptics} onValueChange={setSelectedOptics}>
                          <SelectTrigger data-testid="optics-selector">
                            <SelectValue placeholder="Select optics..." />
                          </SelectTrigger>
                          <SelectContent>
                            {product.configuration_options.optics.map((optic) => (
                              <SelectItem key={optic} value={optic}>{optic}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    )}
                    
                    {/* Dimming Selection */}
                    {product.configuration_options.dimming && product.configuration_options.dimming.length > 0 && (
                      <div>
                        <Label className="text-xs mb-2 block">Dimming Control</Label>
                        <Select value={selectedDimming} onValueChange={setSelectedDimming}>
                          <SelectTrigger data-testid="dimming-selector">
                            <SelectValue placeholder="Select dimming..." />
                          </SelectTrigger>
                          <SelectContent>
                            {product.configuration_options.dimming.map((dimming) => (
                              <SelectItem key={dimming} value={dimming}>{dimming}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    )}
                  </div>
                  
                  <Separator className="my-6" />
                  
                  {/* Generated Order Code */}
                  {generatedOrderCode && (
                    <div className="bg-background border-2 border-[hsl(var(--lb-accent))] rounded-lg p-4">
                      <Label className="text-xs font-semibold uppercase tracking-wider mb-2 block text-[hsl(var(--lb-accent))]">
                        Your Order Code
                      </Label>
                      <div className="flex items-center gap-3">
                        <code className="flex-1 font-mono text-lg font-bold bg-muted px-4 py-3 rounded">
                          {generatedOrderCode}
                        </code>
                        <Button 
                          size="sm" 
                          variant="outline" 
                          onClick={copyOrderCode}
                          data-testid="copy-order-code-button"
                        >
                          {codeCopied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                        </Button>
                      </div>
                      <p className="text-xs text-muted-foreground mt-2">
                        Use this code when requesting quotes or placing orders
                      </p>
                    </div>
                  )}
                  
                  <div className="mt-6">
                    <Button className="w-full" size="lg" data-testid="request-quote-button">
                      Request Technical Quote
                    </Button>
                  </div>
                </Card>
              )}

              <Separator className="my-6" />

              {/* Quick Specs */}
              {Object.keys(specs).length > 0 && (
                <div className="mb-6">
                  <h3 className="text-sm font-semibold mb-3">Key Specifications</h3>
                  <div className="grid grid-cols-2 gap-2">
                    {Object.entries(specs).slice(0, 8).map(([key, value]) => (
                      <div key={key} className="p-2.5 rounded-lg bg-muted/50" data-testid="product-spec-block">
                        <p className="text-[10px] font-mono uppercase text-muted-foreground tracking-wider">{key}</p>
                        <p className="text-sm font-medium mt-0.5">{String(value)}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Downloads */}
              {(product.ai_datasheet || product.ai_description) && (
                <div data-testid="product-download-panel">
                  <h3 className="text-sm font-semibold mb-3">Downloads</h3>
                  <div className="space-y-2">
                    {product.ai_datasheet && (
                      <button
                        onClick={() => {
                          const blob = new Blob([product.ai_datasheet], { type: 'text/markdown' });
                          const url = URL.createObjectURL(blob);
                          const a = document.createElement('a');
                          a.href = url;
                          a.download = `${product.sku || product.product_id}_datasheet.md`;
                          a.click();
                          URL.revokeObjectURL(url);
                        }}
                        className="flex items-center gap-3 p-3 rounded-lg border border-border hover:border-[hsl(var(--primary))]/30 hover:bg-accent/30 transition-all w-full text-left"
                        data-testid="product-download-link"
                      >
                        <FileText className="w-5 h-5 text-[hsl(var(--primary))]" />
                        <div className="flex-1">
                          <p className="text-sm font-medium">Technical Datasheet</p>
                          <p className="text-[10px] text-muted-foreground">Markdown format</p>
                        </div>
                        <Download className="w-4 h-4 text-muted-foreground" />
                      </button>
                    )}
                  </div>
                </div>
              )}

              {/* Link to original */}
              {product.url && (
                <a
                  href={product.url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs text-[hsl(var(--primary))] hover:underline mt-6"
                >
                  <ExternalLink className="w-3 h-3" /> View on lumibright.co.uk
                </a>
              )}
            </div>
          </div>
        </div>

        {/* Full Specs Section */}
        {Object.keys(specs).length > 0 && (
          <div className="mt-16">
            <h2 className="font-display text-xl font-semibold tracking-tight mb-6">Full Specifications</h2>
            <Tabs defaultValue="all">
              <TabsList className="bg-muted/50">
                <TabsTrigger value="all">All</TabsTrigger>
                {Object.entries(specGroups).filter(([_, v]) => Object.keys(v).length > 0).map(([group]) => (
                  <TabsTrigger key={group} value={group}>{group}</TabsTrigger>
                ))}
              </TabsList>
              <TabsContent value="all" className="mt-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8">
                  {Object.entries(specs).map(([key, value]) => (
                    <div key={key} className="flex items-center justify-between py-2.5 border-b border-border/50">
                      <span className="text-sm text-muted-foreground">{key}</span>
                      <span className="text-sm font-medium font-mono text-right">{String(value)}</span>
                    </div>
                  ))}
                </div>
              </TabsContent>
              {Object.entries(specGroups).filter(([_, v]) => Object.keys(v).length > 0).map(([group, groupSpecs]) => (
                <TabsContent key={group} value={group} className="mt-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8">
                    {Object.entries(groupSpecs).map(([key, value]) => (
                      <div key={key} className="flex items-center justify-between py-2.5 border-b border-border/50">
                        <span className="text-sm text-muted-foreground">{key}</span>
                        <span className="text-sm font-medium font-mono text-right">{String(value)}</span>
                      </div>
                    ))}
                  </div>
                </TabsContent>
              ))}
            </Tabs>
          </div>
        )}

        {/* AI Datasheet Preview */}
        {product.ai_datasheet && (
          <div className="mt-16">
            <h2 className="font-display text-xl font-semibold tracking-tight mb-6">Technical Datasheet</h2>
            <div className="p-6 md:p-8 rounded-xl border border-border bg-card ai-preview-content prose prose-sm max-w-none">
              <ReactMarkdown>{product.ai_datasheet}</ReactMarkdown>
            </div>
          </div>
        )}

        {/* Related Products */}
        {product.related_products?.length > 0 && (
          <div className="mt-16">
            <div className="flex items-end justify-between mb-6">
              <h2 className="font-display text-xl font-semibold tracking-tight">Related Products</h2>
              <Link to={`/catalog?subcategory=${encodeURIComponent(product.subcategory || '')}`} className="text-sm text-[hsl(var(--primary))] hover:underline flex items-center gap-1">
                View all <ChevronRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 md:gap-5">
              {product.related_products.map(rp => (
                <Link
                  key={rp.product_id}
                  to={`/product/${rp.product_id}`}
                  className="group product-card-hover rounded-xl border border-border bg-card overflow-hidden"
                >
                  <div className="aspect-square bg-muted overflow-hidden">
                    {rp.image_url ? (
                      <img src={rp.image_url} alt={rp.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" loading="lazy" />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center"><Box className="w-8 h-8 text-muted-foreground/40" /></div>
                    )}
                  </div>
                  <div className="p-3">
                    <h3 className="text-xs font-semibold truncate group-hover:text-[hsl(var(--primary))] transition-colors">{rp.name?.substring(0, 50)}</h3>
                    <p className="text-[10px] text-muted-foreground mt-0.5 font-mono">{rp.subcategory}</p>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
