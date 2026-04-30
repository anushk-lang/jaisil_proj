import React, { useState, useEffect } from 'react';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { Separator } from '../components/ui/separator';
import { ScrollArea } from '../components/ui/scroll-area';
import { Lightbulb, Building2, Users, Layers } from 'lucide-react';
import api from '../lib/api';
import BrandName from './BrandName';

export default function MultiTaxonomyFilterPanel({ onFilterChange, activeFilters }) {
  const [mountingTypes, setMountingTypes] = useState([]);
  const [applications, setApplications] = useState([]);
  const [collections, setCollections] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTaxonomies = async () => {
      try {
        // Build context-aware query params
        const params = new URLSearchParams();
        if (activeFilters.collection) params.append('collection', activeFilters.collection);
        if (activeFilters.category) params.append('category', activeFilters.category);
        if (activeFilters.mounting_type) params.append('mounting_type', activeFilters.mounting_type);
        if (activeFilters.tronix_category) params.append('tronix_category_slug', activeFilters.tronix_category);
        if (activeFilters.flex_category) params.append('flex_category_slug', activeFilters.flex_category);
        if (activeFilters.family && activeFilters.family.length > 0) {
          params.append('family', activeFilters.family.join(','));
        }
        if (activeFilters.application && activeFilters.application.length > 0) {
          params.append('application', activeFilters.application.join(','));
        }
        
        // Fetch context-aware filters
        const filtersData = await api.get(`/product-filters?${params.toString()}`);
        
        // Extract mounting types, applications, and collections from the response
        setMountingTypes(filtersData.mounting_types || []);
        setApplications(filtersData.applications || []);
        setCollections(filtersData.collections || []);
        
        console.log('[MultiTaxonomyFilterPanel] Context-aware filters loaded:', {
          mounting_types: filtersData.mounting_types?.length || 0,
          applications: filtersData.applications?.length || 0,
          collections: filtersData.collections?.length || 0
        });
      } catch (error) {
        console.error('Failed to fetch taxonomies:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchTaxonomies();
  }, [activeFilters]); // Re-fetch when activeFilters change

  const handleMountingClick = (slug) => {
    onFilterChange('mounting_type', slug);
  };

  const handleApplicationClick = (slug) => {
    const currentApps = activeFilters.application || [];
    const newApps = currentApps.includes(slug)
      ? currentApps.filter(a => a !== slug)
      : [...currentApps, slug];
    onFilterChange('application', newApps);
  };

  const handleCollectionClick = (slug) => {
    onFilterChange('collection', slug);
  };

  const clearAllFilters = () => {
    onFilterChange('clear_all', null);
  };

  const activeFilterCount = 
    (activeFilters.mounting_type ? 1 : 0) +
    (activeFilters.collection ? 1 : 0) +
    (activeFilters.application?.length || 0);

  if (loading) {
    return (
      <Card className="p-8 mb-8 bg-muted/30" data-testid="products-taxonomy-panel">
        <div className="text-center text-muted-foreground">Loading navigation...</div>
      </Card>
    );
  }

  // Group mounting types by category for display
  // Since product-filters doesn't include category/description, we'll show all mounting types
  // that have products in a simple grid (no indoor/outdoor grouping)
  const mountingWithProducts = mountingTypes.filter(m => (m.product_count || 0) > 0);
  
  // Take first 7 for primary display
  const primaryMounting = mountingWithProducts.slice(0, 7);
  const additionalMounting = mountingWithProducts.slice(7);

  return (
    <Card className="p-6 sm:p-8 mb-8 bg-muted/30 border-border" data-testid="products-taxonomy-panel">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-sm font-semibold uppercase tracking-wider text-foreground mb-1">
            Browse Products By:
          </h3>
          <p className="text-xs text-muted-foreground">
            These are independent paths — combine them for precise results
          </p>
        </div>
        {activeFilterCount > 0 && (
          <Button
            variant="outline"
            size="sm"
            onClick={clearAllFilters}
            data-testid="taxonomy-clear-all-button"
            className="text-xs"
          >
            Clear All ({activeFilterCount})
          </Button>
        )}
      </div>

      {/* PRIMARY: Mounting Types (Large Tiles) */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-4">
          <Lightbulb className="w-4 h-4 text-primary" />
          <h4 className="text-xs font-semibold uppercase tracking-wider text-foreground">
            1. Mounting Type (Primary)
          </h4>
        </div>
        
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3" data-testid="taxonomy-mounting-toggle-group">
          {primaryMounting.map(mounting => {
            const isActive = activeFilters.mounting_type === mounting.slug;
            return (
              <button
                key={mounting.slug}
                onClick={() => handleMountingClick(mounting.slug)}
                className={`
                  p-4 rounded-lg border-2 transition-all text-left
                  ${isActive 
                    ? 'bg-[hsl(var(--lb-accent-soft))] border-[hsl(var(--lb-accent))] text-foreground' 
                    : 'bg-card border-border hover:bg-muted hover:border-muted-foreground'
                  }
                `}
                data-testid={`mounting-tile-${mounting.slug}`}
              >
                <div className="text-xs font-semibold mb-1 line-clamp-2">{mounting.name}</div>
                <div className="text-[10px] text-muted-foreground">
                  {mounting.product_count} {mounting.product_count === 1 ? 'product' : 'products'}
                </div>
              </button>
            );
          })}
        </div>

        {/* Show additional mounting types if any exist */}
        {additionalMounting.length > 0 && (
          <details className="mt-4">
            <summary className="text-xs text-muted-foreground cursor-pointer hover:text-foreground">
              + Show {additionalMounting.length} More Mounting Types
            </summary>
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3 mt-3">
              {additionalMounting.map(mounting => {
                const isActive = activeFilters.mounting_type === mounting.slug;
                return (
                  <button
                    key={mounting.slug}
                    onClick={() => handleMountingClick(mounting.slug)}
                    className={`
                      p-4 rounded-lg border-2 transition-all text-left
                      ${isActive 
                        ? 'bg-[hsl(var(--lb-accent-soft))] border-[hsl(var(--lb-accent))] text-foreground' 
                        : 'bg-card border-border hover:bg-muted hover:border-muted-foreground'
                      }
                    `}
                    data-testid={`mounting-tile-${mounting.slug}`}
                  >
                    <div className="text-xs font-semibold mb-1 line-clamp-2">{mounting.name}</div>
                    <div className="text-[10px] text-muted-foreground">
                      {mounting.product_count} {mounting.product_count === 1 ? 'product' : 'products'}
                    </div>
                  </button>
                );
              })}
            </div>
          </details>
        )}
      </div>

      <Separator className="mb-8" />

      {/* SECONDARY TAXONOMIES: Collections, Applications, Families (Pill Grid) */}
      <div className="grid md:grid-cols-3 gap-6">
        {/* Collections */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Layers className="w-4 h-4 text-primary" />
            <h4 className="text-xs font-semibold uppercase tracking-wider text-foreground">
              2. Collection
            </h4>
          </div>
          <ScrollArea className="h-32">
            <div className="flex flex-wrap gap-2" data-testid="taxonomy-collections-list">
              {collections.map(collection => {
                const isActive = activeFilters.collection === collection.slug;
                return (
                  <Badge
                    key={collection.slug}
                    variant={isActive ? "default" : "outline"}
                    className={`cursor-pointer transition-all ${isActive ? 'bg-primary text-primary-foreground' : 'hover:bg-muted'}`}
                    onClick={() => handleCollectionClick(collection.slug)}
                    data-testid={`collection-badge-${collection.slug}`}
                  >
                    <BrandName name={collection.name} /> ({collection.product_count})
                  </Badge>
                );
              })}
            </div>
          </ScrollArea>
        </div>

        {/* Applications */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Building2 className="w-4 h-4 text-primary" />
            <h4 className="text-xs font-semibold uppercase tracking-wider text-foreground">
              3. Application
            </h4>
          </div>
          <ScrollArea className="h-32">
            <div className="flex flex-wrap gap-2" data-testid="taxonomy-applications-list">
              {applications.map(app => {
                const isActive = activeFilters.application?.includes(app.slug);
                return (
                  <Badge
                    key={app.slug}
                    variant={isActive ? "default" : "outline"}
                    className={`cursor-pointer transition-all ${isActive ? 'bg-primary text-primary-foreground' : 'hover:bg-muted'}`}
                    onClick={() => handleApplicationClick(app.slug)}
                    data-testid={`application-badge-${app.slug}`}
                  >
                    {app.name} ({app.product_count})
                  </Badge>
                );
              })}
            </div>
          </ScrollArea>
        </div>

        {/* Product Families */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Users className="w-4 h-4 text-primary" />
            <h4 className="text-xs font-semibold uppercase tracking-wider text-foreground">
              4. Family
            </h4>
          </div>
          <ScrollArea className="h-32">
            <div className="flex flex-wrap gap-2" data-testid="taxonomy-families-list">
              <Badge variant="outline" className="cursor-pointer hover:bg-muted">
                GRAIN (12)
              </Badge>
              <Badge variant="outline" className="cursor-pointer hover:bg-muted">
                TUBE (8)
              </Badge>
              <Badge variant="outline" className="cursor-pointer hover:bg-muted">
                CRANE (15)
              </Badge>
              <Badge variant="outline" className="cursor-pointer hover:bg-muted">
                BENEATH (6)
              </Badge>
              <p className="text-xs text-muted-foreground w-full mt-2">
                Coming soon: Full family filtering
              </p>
            </div>
          </ScrollArea>
        </div>
      </div>
    </Card>
  );
}
