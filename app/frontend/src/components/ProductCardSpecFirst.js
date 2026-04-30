import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../components/ui/tooltip';
import { FileText, Download, FileArchive, Box } from 'lucide-react';
import { getFamilyUrl } from '../utils/productUrl';

function ProductCardSpecFirst({ product, currentFilters = {} }) {
  return (
    <Link to={`/product/${product.product_id}`} data-testid="product-card">
      <Card className="group overflow-hidden hover:shadow-lg hover:border-primary/20 transition-all h-full flex flex-col">
        {/* Product Image with Badges */}
        <div className="relative aspect-[4/3] bg-white dark:bg-neutral-50 overflow-hidden">
          {((product.display_image && !product.display_image.includes('placeholder')) || 
            (product.images && product.images[0] && !product.images[0].includes('placeholder'))) ? (
            <div className="w-full h-full p-4 flex items-center justify-center">
              <img
                src={`${product.display_image || product.images[0]}?v2`}
                alt={`${product.name} - ${product.tagline || 'Professional LED lighting fixture'} - View specifications and technical details`}
                className="max-w-full max-h-full w-auto h-auto object-contain"
                loading="lazy"
                decoding="async"
                style={{ 
                  objectPosition: 'center',
                  imageRendering: '-webkit-optimize-contrast'
                }}
              />
            </div>
          ) : (
            <div className="w-full h-full flex items-center justify-center text-muted-foreground text-sm">
              No Image
            </div>
          )}
          
          {/* Mounting Badge (Top Left) */}
          {product.mounting_types && product.mounting_types[0] && (
            <Badge variant="outline" className="absolute top-2 left-2 bg-card/90 backdrop-blur-sm text-[10px]">
              {product.mounting_types[0]}
            </Badge>
          )}
          
          {/* Collection Chip (Top Right) */}
          {product.collection_slug && (
            <Badge variant="secondary" className="absolute top-2 right-2 bg-card/90 backdrop-blur-sm text-[10px]">
              {product.collection_slug.replace('-', ' ').toUpperCase()}
            </Badge>
          )}

          {/* Status Badges (Bottom) */}
          <div className="absolute bottom-2 left-2 flex gap-1">
            {product.ip_rating && /IP[56]\d/i.test(product.ip_rating) && (
              <Badge className="text-[10px] bg-sky-600 text-white border-0 font-semibold">
                {product.ip_rating}
              </Badge>
            )}
            {product.is_new && (
              <Badge className="text-[10px] bg-primary">New</Badge>
            )}
            {product.is_featured && (
              <Badge variant="secondary" className="text-[10px]">Featured</Badge>
            )}
          </div>
        </div>

        {/* Product Info */}
        <div className="p-4 flex-1 flex flex-col">
          {/* Title Row with Family Code */}
          <div className="flex items-start justify-between gap-2 mb-3">
            <h3 
              className="text-base font-display font-medium line-clamp-2 group-hover:text-primary transition-colors flex-1"
              data-testid="product-card-title"
            >
              {product.name}
            </h3>
            {product.family && (
              <Link
                to={getFamilyUrl(product)}
                onClick={(e) => e.stopPropagation()}
                className="text-xs font-mono text-muted-foreground flex-shrink-0 hover:text-primary hover:underline transition-colors"
                data-testid="product-card-family-code"
                title={`View ${product.family} family`}
              >
                {product.family}
              </Link>
            )}
          </div>

          {/* SKU */}
          <p className="text-xs font-mono text-muted-foreground mb-3">SKU: {product.sku}</p>

          {/* Technical Specs Grid */}
          <div className="grid grid-cols-2 gap-x-3 gap-y-2 mb-4 text-xs">
            {/* CCT */}
            {product.cct_options && product.cct_options.length > 0 && (
              <div data-testid="product-card-spec-cct">
                <span className="text-muted-foreground">CCT:</span>
                <p className="font-mono">{product.cct_options.join(' / ')}</p>
              </div>
            )}
            
            {/* CRI */}
            {product.cri && (
              <div data-testid="product-card-spec-cri">
                <span className="text-muted-foreground">CRI:</span>
                <p className="font-mono">{product.cri}</p>
              </div>
            )}
            
            {/* Lumens */}
            {product.lumens && (
              <div data-testid="product-card-spec-lumen">
                <span className="text-muted-foreground">Output:</span>
                <p className="font-mono">{product.lumens} lm</p>
              </div>
            )}
            
            {/* Power */}
            {product.power && (
              <div>
                <span className="text-muted-foreground">Power:</span>
                <p className="font-mono">{product.power}</p>
              </div>
            )}
            
            {/* Beam Angle */}
            {product.beam_angles && product.beam_angles.length > 0 && (
              <div>
                <span className="text-muted-foreground">Beam:</span>
                <p className="font-mono">{product.beam_angles.join('° / ')}°</p>
              </div>
            )}
            
            {/* IP Rating */}
            {product.ip_rating && (
              <div>
                <span className="text-muted-foreground">IP:</span>
                <p className="font-mono">{product.ip_rating}</p>
              </div>
            )}
          </div>

          {/* Application Badges (if any) */}
          {product.applications && product.applications.length > 0 && (
            <div className="flex flex-wrap gap-1 mb-3">
              {product.applications.slice(0, 3).map(app => (
                <Badge key={app} variant="outline" className="text-[10px]">
                  {app}
                </Badge>
              ))}
              {product.applications.length > 3 && (
                <Badge variant="outline" className="text-[10px]">
                  +{product.applications.length - 3}
                </Badge>
              )}
            </div>
          )}

          {/* Downloads Mini Row */}
          {product.downloads && (
            <div className="mt-auto pt-3 border-t border-border">
              <div className="flex items-center justify-between">
                <span className="text-[10px] text-muted-foreground uppercase tracking-wider">Downloads</span>
                <TooltipProvider delayDuration={100}>
                  <div className="flex gap-1">
                    {product.downloads.datasheet_pdf && (
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-6 w-6 p-0"
                            onClick={(e) => {
                              e.preventDefault();
                              window.open(product.downloads.datasheet_pdf, '_blank');
                            }}
                            data-testid="product-card-download-datasheet"
                          >
                            <FileText className="w-3 h-3" />
                          </Button>
                        </TooltipTrigger>
                        <TooltipContent side="top">
                          <p className="text-xs">Datasheet PDF</p>
                        </TooltipContent>
                      </Tooltip>
                    )}

                    {product.downloads.ies_file && (
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-6 w-6 p-0"
                            onClick={(e) => {
                              e.preventDefault();
                              window.open(product.downloads.ies_file, '_blank');
                            }}
                          >
                            <Download className="w-3 h-3" />
                          </Button>
                        </TooltipTrigger>
                        <TooltipContent side="top">
                          <p className="text-xs">IES/LDT File</p>
                        </TooltipContent>
                      </Tooltip>
                    )}

                    {product.downloads.dwg_file && (
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-6 w-6 p-0"
                            onClick={(e) => {
                              e.preventDefault();
                              window.open(product.downloads.dwg_file, '_blank');
                            }}
                          >
                            <FileArchive className="w-3 h-3" />
                          </Button>
                        </TooltipTrigger>
                        <TooltipContent side="top">
                          <p className="text-xs">DWG CAD File</p>
                        </TooltipContent>
                      </Tooltip>
                    )}

                    {product.downloads.revit_file && (
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-6 w-6 p-0"
                            onClick={(e) => {
                              e.preventDefault();
                              window.open(product.downloads.revit_file, '_blank');
                            }}
                          >
                            <Box className="w-3 h-3" />
                          </Button>
                        </TooltipTrigger>
                        <TooltipContent side="top">
                          <p className="text-xs">Revit Family</p>
                        </TooltipContent>
                      </Tooltip>
                    )}
                  </div>
                </TooltipProvider>
              </div>
            </div>
          )}

          {/* View Specs Button */}
          <Button
            variant="ghost"
            size="sm"
            className="w-full mt-2 text-xs"
            data-testid="product-card-open-detail"
            asChild
          >
            <span>View Full Specifications →</span>
          </Button>
        </div>
      </Card>
    </Link>
  );
}

export default React.memo(ProductCardSpecFirst);