import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Card, CardContent } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger, SheetClose } from '../../components/ui/sheet';
import { Skeleton } from '../../components/ui/skeleton';
import { Separator } from '../../components/ui/separator';
import { toast } from 'sonner';
import { Search, ArrowUpDown, Filter, Package, ChevronLeft, ChevronRight, Lightbulb, ArrowRight } from 'lucide-react';
import InlineSearchAutocomplete from '../../components/InlineSearchAutocomplete';
import { getProductUrl, getCollectionRoute, getCollectionSlug } from '../../utils/productUrl';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

// Import catalog components
import { QuickSpecsBar } from '../../components/catalog/QuickSpecsBar';
import { ActiveChipsBar } from '../../components/catalog/ActiveChipsBar';
import { FacetSidebar } from '../../components/catalog/FacetSidebar';
import { ScopeHeader } from '../../components/catalog/ScopeHeader';

// Import hook
import useCatalogFilters from '../../hooks/useCatalogFilters';

/**
 * Unified Product Listing Shell
 * Handles ALL catalog entry points: collection, category, mounting, application, global
 * Uses consistent filtering engine with scope-aware facets
 */
export default function ProductListingShell({ initialScope = null, defaultCollection = null }) {
  const filters = useCatalogFilters();
  const navigate = useNavigate();
  const { collection: collectionParam } = useParams(); // Extract collection from URL params
  
  // Products state
  const [products, setProducts] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  
  // Track if collection has been initialized from route param
  const [collectionInitialized, setCollectionInitialized] = useState(false);
  
  // Filter options (scoped based on current filters)
  const [facetOptions, setFacetOptions] = useState({
    mountingTypes: [],
    collections: [],
    categories: [],
    applications: [],
    families: [],
    wattageRanges: [],
    cctOptions: [],
    ipRatings: []
  });
  
  // UI state
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  // Initialize filters based on URL hierarchy and props
  useEffect(() => {
    // Set collection from URL param first, then fallback to prop
    if (collectionParam) {
      const dbSlug = getCollectionSlug(collectionParam);
      filters.setCollection(dbSlug);
      setCollectionInitialized(true);
    } else if (defaultCollection) {
      filters.setCollection(defaultCollection);
      setCollectionInitialized(true);
    } else {
      // No collection param - mark as initialized immediately
      setCollectionInitialized(true);
    }
  }, [collectionParam, defaultCollection]);

  // Apply initial scope if provided (for collection pages)
  useEffect(() => {
    if (initialScope?.collection) {
      filters.setCollection(initialScope.collection);
      setCollectionInitialized(true);
    }
  }, [initialScope]);

  // Fetch facet options from search index
  useEffect(() => {
    if (!collectionInitialized) return;
    
    const fetchFacets = async () => {
      try {
        const backendUrl = process.env.REACT_APP_BACKEND_URL;
        const params = new URLSearchParams();
        if (filters.collection) params.append('collection', filters.collection);
        if (filters.qsCategory || filters.category) params.append('category', filters.qsCategory || filters.category);
        params.append('object_class', 'luminaire');
        
        const response = await fetch(`${backendUrl}/api/search/facets?${params.toString()}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        const facets = data.facets || {};
        
        // Transform search facets to sidebar format
        setFacetOptions({
          mountingTypes: (facets.mounting_types || []).map(f => ({ slug: f.value, name: f.value.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase()), product_count: f.count })),
          collections: (facets.collections || []).map(f => ({ slug: f.value, name: f.value.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase()), product_count: f.count })),
          categories: (facets.categories || []).map(f => ({ slug: f.value, name: f.value.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase()), product_count: f.count })),
          applications: [],
          families: [],
          wattageRanges: facets.power_range ? [{ label: `${facets.power_range.min}-${facets.power_range.max}W`, min: facets.power_range.min, max: facets.power_range.max }] : [],
          cctOptions: (facets.cct_values || []).map(f => ({ value: String(f.value), label: `${f.value}K`, count: f.count })),
          ipRatings: (facets.ip_ratings || []).map(f => ({ value: f.value, label: f.value, count: f.count })),
        });
      } catch (error) {
        console.error('Failed to fetch facets:', error);
      }
    };
    
    fetchFacets();
  }, [collectionInitialized, filters.collection, filters.category, filters.qsCategory]);

  // Fetch products from search index
  useEffect(() => {
    if (!collectionInitialized) return;
    
    const fetchProducts = async () => {
      setLoading(true);
      try {
        const backendUrl = process.env.REACT_APP_BACKEND_URL;
        const params = new URLSearchParams();
        
        // Map hook state to search API params
        if (filters.collection) params.append('collection', filters.collection);
        if (filters.qsCategory || filters.category) params.append('category', filters.qsCategory || filters.category);
        if (filters.mounting) params.append('mounting_type', filters.mounting);
        if (filters.application) params.append('application', filters.application);
        if (filters.tronixCategory) params.append('tronix_category_slug', filters.tronixCategory);
        if (filters.flexCategory) params.append('flex_category_slug', filters.flexCategory);
        if (filters.debouncedSearch) params.append('q', filters.debouncedSearch);
        
        // Filter specs
        if (filters.qsIPRatings.length > 0) params.append('ip_rating', filters.qsIPRatings[0]);
        if (filters.colors.length > 0) params.append('body_finish', filters.colors[0]);
        if (filters.qsCCTs.length > 0) params.append('cct', filters.qsCCTs[0]);
        if (filters.cri) params.append('min_cri', filters.cri);
        if (filters.families.length > 0) params.append('family', filters.families[0]);
        
        // Backend handles accessory exclusion automatically via _apply_collection_exclusions
        // No need to hardcode object_class=luminaire here
        
        // Sorting — when text search is active, default to relevance
        const sortMap = { 'name': 'name', 'name-desc': 'name', 'relevance': 'name', 'variants': 'variants' };
        if (filters.debouncedSearch && filters.sort === 'relevance') {
          // Text search already sorts by text score in backend
          params.append('sort_by', 'name');
          params.append('sort_dir', 'asc');
        } else {
          params.append('sort_by', sortMap[filters.sort] || 'name');
          params.append('sort_dir', filters.sort === 'name-desc' || filters.sort === 'variants' ? 'desc' : 'asc');
        }
        
        // Pagination
        params.append('page', filters.page.toString());
        params.append('page_size', filters.perPage.toString());
        
        // Group by family — one card per family in listing
        params.append('group_by', 'family');
        
        const response = await fetch(`${backendUrl}/api/search/products?${params.toString()}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        setProducts(data.results || []);
        setTotal(data.total || 0);
      } catch (error) {
        console.error('Failed to fetch products:', error);
        toast.error('Failed to load products');
        setProducts([]);
        setTotal(0);
      } finally {
        setLoading(false);
      }
    };
    
    fetchProducts();
  }, [collectionInitialized, filters.collection, filters.category, filters.qsCategory, filters.mounting, filters.application, filters.tronixCategory, filters.flexCategory, filters.debouncedSearch, filters.qsIPRatings, filters.qsCCTs, filters.colors, filters.cri, filters.families, filters.sort, filters.page, filters.perPage]);

  // Get scope label for header
  const getScopeLabel = () => {
    if (filters.scopeType === 'collection') {
      const coll = facetOptions.collections.find(c => c.slug === filters.collection);
      return coll?.name || filters.collection.toUpperCase();
    }
    if (filters.scopeType === 'category') {
      return filters.category.replace('-', ' ').toUpperCase();
    }
    if (filters.scopeType === 'mounting') {
      const mt = facetOptions.mountingTypes.find(m => m.slug === filters.mounting);
      return mt?.name || filters.mounting.replace('-', ' ').toUpperCase();
    }
    if (filters.scopeType === 'application') {
      return filters.application.replace('-', ' ').toUpperCase();
    }
    return 'All Products';
  };

  // Handler wrappers
  const handleCategoryChange = (slug) => {
    filters.setQsCategory(slug);
    filters.setPage(1);
  };

  const handleWattageRangeToggle = (rangeLabel) => {
    const current = filters.qsWattageRanges;
    if (current.includes(rangeLabel)) {
      filters.setQsWattageRanges(current.filter(r => r !== rangeLabel));
    } else {
      filters.setQsWattageRanges([...current, rangeLabel]);
    }
    filters.setPage(1);
  };

  const handleCCTToggle = (cct) => {
    const current = filters.qsCCTs;
    if (current.includes(cct)) {
      filters.setQsCCTs(current.filter(c => c !== cct));
    } else {
      filters.setQsCCTs([...current, cct]);
    }
    filters.setPage(1);
  };

  const handleIPToggle = (ip) => {
    const current = filters.qsIPRatings;
    if (current.includes(ip)) {
      filters.setQsIPRatings(current.filter(i => i !== ip));
    } else {
      filters.setQsIPRatings([...current, ip]);
    }
    filters.setPage(1);
  };

  const handleDimmingChange = (value) => {
    filters.setQsDimming(value);
    filters.setPage(1);
  };

  const handleMountingChange = (slug) => {
    filters.setMounting(slug);
    filters.setPage(1);
  };

  const handleCollectionToggle = (slug, checked) => {
    // Note: This is for sidebar multi-select, not scope
    // In collection scope, this is hidden
    filters.setPage(1);
  };

  const handleApplicationToggle = (slug, checked) => {
    filters.setPage(1);
  };

  const handleFamilyToggle = (family, checked) => {
    const current = filters.families;
    if (checked) {
      filters.setFamilies([...current, family]);
    } else {
      filters.setFamilies(current.filter(f => f !== family));
    }
    filters.setPage(1);
  };

  const totalPages = Math.ceil(total / filters.perPage);

  const collectionLabel = filters.collection 
    ? filters.collection.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
    : 'All Products';

  return (
    <div className="min-h-screen bg-background" data-testid="product-listing-shell">
      <SEO
        title={`${collectionLabel} - LED Lighting Products`}
        description={`Browse ${total} ${collectionLabel.toLowerCase()} LED lighting products. Filter by power, CCT, IP rating, mounting type and more.`}
        keywords={`${collectionLabel}, LED lighting, architectural lighting, ${filters.collection || 'products'}`}
        type="product.group"
        schema={generateBreadcrumbSchema([
          { name: 'Home', url: `${window.location.origin}/` },
          { name: 'Products', url: `${window.location.origin}/products` },
          ...(filters.collection ? [{ name: collectionLabel, url: window.location.href }] : []),
        ])}
      />
      {/* HERO SECTION - Minimal and clean */}
      <div className="relative h-[240px] overflow-hidden" style={{ marginTop: '72px' }}>
        {/* Hero background image */}
        <div 
          className="absolute inset-0 bg-cover bg-center"
          style={{
            backgroundImage: 'url(/images/catalog/hero-bg.png)',
            filter: 'brightness(0.35)'
          }}
        />
        
        {/* Gradient overlay for depth */}
        <div className="absolute inset-0 bg-gradient-to-b from-black/70 via-black/50 to-background" />
        
        {/* Hero content - Dynamic based on collection */}
        <div className="relative h-full max-w-[1320px] mx-auto px-4 sm:px-6 flex flex-col justify-center items-center text-center">
          <h1 className="heading-mixed text-5xl md:text-6xl text-white mb-4">
            {collectionParam === 'lumiarc' ? (
              <>
                <span className="thin">LUMI</span><span className="bold">ARC</span> <span className="thin">COLLECTION</span>
              </>
            ) : collectionParam === 'lumi-flex' ? (
              <>
                <span className="thin">LUMI</span><span className="bold">FLEX</span> <span className="thin">COLLECTION</span>
              </>
            ) : collectionParam === 'lumi-pro' ? (
              <>
                <span className="thin">LUMI</span><span className="bold">PRO</span> <span className="thin">COLLECTION</span>
              </>
            ) : (
              <>
                <span className="thin">PRODUCT</span> <span className="bold">CATALOG</span>
              </>
            )}
          </h1>
          <p className="text-white/70 text-sm tracking-wider uppercase">
            {collectionParam === 'lumiarc'
              ? 'Premium architectural lighting solutions'
              : collectionParam === 'lumi-flex'
              ? 'Flexible lighting solutions'
              : collectionParam === 'lumi-pro'
              ? 'Professional lighting systems'
              : `Explore ${total.toLocaleString()} architectural lighting solutions`
            }
          </p>
        </div>
      </div>

      {/* COLLECTION NAVIGATION - Below hero, 2 symmetrical lines */}
      <div className="border-b bg-background/95 backdrop-blur-sm sticky top-[72px] z-40">
        <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-3">
          {/* First Row - 6 main collections */}
          <div className="flex items-center justify-center gap-3 mb-2">
            <button
              onClick={() => navigate('/lumi-indoor')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-indoor' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-indoor"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">INDOOR</span>
              </span>
            </button>
            
            <button
              onClick={() => navigate('/lumi-outdoor')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-outdoor' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-outdoor"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">OUTDOOR</span>
              </span>
            </button>
            
            <button
              onClick={() => navigate('/lumi-pro')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-pro' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-pro"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">PRO</span>
              </span>
            </button>
            
            <button
              onClick={() => navigate('/lumiarc')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-arc' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-arc"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">ARC</span>
              </span>
            </button>
            
            <button
              onClick={() => navigate('/lumi-flex')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-flex' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-flex"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">FLEX</span>
              </span>
            </button>
            
            <button
              onClick={() => navigate('/lumi-ville')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-ville' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-ville"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">VILLE</span>
              </span>
            </button>
          </div>

          {/* Second Row - 5 additional collections */}
          <div className="flex items-center justify-center gap-3">
            <button
              onClick={() => navigate('/lumi-deco')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-deco' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-deco"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">DECO</span>
              </span>
            </button>

            <button
              onClick={() => navigate('/lumi-brick')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-brick' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-brick"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">BRICK</span>
              </span>
            </button>

            <button
              onClick={() => navigate('/lumi-tronix')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-tronix' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-tronix"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">TRONIX</span>
              </span>
            </button>

            <button
              onClick={() => navigate('/lumi-sys')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-sys' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-sys"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">SYS</span>
              </span>
            </button>

            <button
              onClick={() => filters.setCollection('lumi-acoustic')}
              className={`px-4 py-2 border rounded-md transition-all duration-200 cursor-pointer ${
                filters.collection === 'lumi-acoustic' 
                  ? 'bg-[hsl(var(--accent))] border-[hsl(var(--accent))] text-white' 
                  : 'border-border hover:border-[hsl(var(--accent))]'
              }`}
              data-testid="quick-nav-acoustic"
            >
              <span className="heading-mixed text-xs pointer-events-none">
                <span className="thin">LUMI</span> <span className="bold">ACOUSTIC</span>
              </span>
            </button>
          </div>
        </div>
        
        {/* Location Helper Banner - Show for categories spanning indoor/outdoor */}
        {filters.category && !filters.collection && ['wall-light', 'ceiling-light', 'floor-light', 'down-light', 'spot-light', 'track-light', 'ceiling-recessed-light', 'bollard-light'].includes(filters.category) && (
          <div className="border-t bg-accent/5">
            <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-3">
              <div className="flex items-center justify-center gap-2 text-sm">
                <span className="text-muted-foreground">💡 Narrow by location:</span>
                <span className="text-foreground/90">Click</span>
                <span className="inline-flex items-center px-2 py-1 bg-[hsl(var(--accent))]/10 border border-[hsl(var(--accent))]/30 rounded text-[hsl(var(--accent))] font-semibold text-xs">
                  LUMI INDOOR
                </span>
                <span className="text-foreground/90">or</span>
                <span className="inline-flex items-center px-2 py-1 bg-[hsl(var(--accent))]/10 border border-[hsl(var(--accent))]/30 rounded text-[hsl(var(--accent))] font-semibold text-xs">
                  LUMI OUTDOOR
                </span>
                <span className="text-foreground/90">above to filter by application area</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Scope Header - Only show when filtered (not on main catalog) */}
      {filters.scopeType !== 'global' && (
        <ScopeHeader
          scopeType={filters.scopeType}
          scopeValue={filters.collection || filters.category || filters.mounting || filters.application}
          scopeLabel={getScopeLabel()}
          onExpandScope={filters.expandScope}
          resultCount={total}
          loading={loading}
        />
      )}

      {/* Quick Specs Bar */}
      <QuickSpecsBar
        categories={facetOptions.categories}
        wattageRanges={facetOptions.wattageRanges}
        cctOptions={facetOptions.cctOptions}
        ipRatings={facetOptions.ipRatings}
        selectedCategory={filters.qsCategory}
        selectedWattageRanges={filters.qsWattageRanges}
        selectedCCTs={filters.qsCCTs}
        selectedIPRatings={filters.qsIPRatings}
        selectedDimming={filters.qsDimming}
        onCategoryChange={handleCategoryChange}
        onWattageRangeToggle={handleWattageRangeToggle}
        onCCTToggle={handleCCTToggle}
        onIPToggle={handleIPToggle}
        onDimmingChange={handleDimmingChange}
        disabled={loading}
      />

      {/* Active Filters Chips */}
      <ActiveChipsBar
        chips={filters.activeChips}
        onRemoveChip={filters.removeChip}
        onClearAll={filters.clearFilters}
      />

      {/* Utility Bar */}
      <div className="border-b bg-background sticky top-[192px] z-20">
        <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-3">
          <div className="flex flex-col sm:flex-row gap-3 sm:items-center sm:justify-between">
            {/* Search */}
            <InlineSearchAutocomplete
              value={filters.search}
              onChange={(val) => filters.setSearch(val)}
              onPageReset={() => filters.setPage(1)}
              className="flex-1 max-w-md"
            />

            {/* Sort, View, and Mobile Filter Button */}
            <div className="flex gap-2">
              <Select 
                value={filters.sort} 
                onValueChange={(val) => {
                  filters.setSort(val);
                  filters.setPage(1);
                }}
              >
                <SelectTrigger className="w-[140px] h-9" data-testid="catalog-sort-select">
                  <ArrowUpDown className="w-4 h-4 mr-2" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="relevance">Relevance</SelectItem>
                  <SelectItem value="name">Name (A-Z)</SelectItem>
                  <SelectItem value="name-desc">Name (Z-A)</SelectItem>
                  <SelectItem value="variants">Most Variants</SelectItem>
                </SelectContent>
              </Select>
              
              {/* Items per page selector */}
              <Select 
                value={filters.perPage.toString()}
                onValueChange={(val) => {
                  filters.setPerPage(parseInt(val));
                  filters.setPage(1);
                }}
              >
                <SelectTrigger className="w-[100px] h-9" data-testid="catalog-perpage-select">
                  <Package className="w-4 h-4 mr-2" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="30">30 items</SelectItem>
                  <SelectItem value="60">60 items</SelectItem>
                  <SelectItem value="100">100 items</SelectItem>
                </SelectContent>
              </Select>

              {/* Mobile Filter Sheet */}
              <Sheet open={mobileFiltersOpen} onOpenChange={setMobileFiltersOpen}>
                <SheetTrigger asChild>
                  <Button 
                    variant="outline" 
                    size="sm"
                    className="lg:hidden h-9" 
                    data-testid="catalog-filters-open-button"
                  >
                    <Filter className="w-4 h-4 mr-2" />
                    Filters
                    {filters.activeFiltersCount > 0 && ` (${filters.activeFiltersCount})`}
                  </Button>
                </SheetTrigger>
                <SheetContent side="left" className="w-[300px] sm:w-[360px]">
                  <SheetHeader>
                    <SheetTitle>Filters</SheetTitle>
                  </SheetHeader>
                  <div className="mt-6">
                    <FacetSidebar
                      mountingTypes={facetOptions.mountingTypes}
                      categories={facetOptions.categories}
                      families={facetOptions.families}
                      selectedMounting={filters.mounting}
                      selectedCategory={filters.qsCategory}
                      selectedFamilies={filters.families}
                      onMountingChange={handleMountingChange}
                      onCategoryChange={handleCategoryChange}
                      onFamilyToggle={handleFamilyToggle}
                      scopeType={filters.scopeType}
                      currentCollection={filters.collection}
                      disabled={loading}
                    />
                  </div>
                  <SheetClose asChild>
                    <Button className="w-full mt-6">Show {total} results</Button>
                  </SheetClose>
                </SheetContent>
              </Sheet>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-8">
        <div className="grid grid-cols-12 gap-6">
          {/* Desktop Sidebar */}
          <div className="hidden lg:block col-span-3">
            <div className="sticky top-[280px]">
              <FacetSidebar
                mountingTypes={facetOptions.mountingTypes}
                categories={facetOptions.categories}
                families={facetOptions.families}
                selectedMounting={filters.mounting}
                selectedCategory={filters.qsCategory}
                selectedFamilies={filters.families}
                onMountingChange={handleMountingChange}
                onCategoryChange={handleCategoryChange}
                onFamilyToggle={handleFamilyToggle}
                scopeType={filters.scopeType}
                currentCollection={filters.collection}
                disabled={loading}
              />
            </div>
          </div>

          {/* Product Grid */}
          <div className="col-span-12 lg:col-span-9">
            {/* Collection Showcase - Show when in global view with no active filters AND no search */}
            {!loading && filters.scopeType === 'global' && filters.activeFiltersCount === 0 && !filters.debouncedSearch && (
              <div className="mb-12" data-testid="collection-showcase">
                <div className="mb-6">
                  <h2 className="text-2xl font-bold tracking-tight mb-2">Explore by Collection</h2>
                  <p className="text-sm text-muted-foreground">
                    Browse our specialized lighting collections, each designed for specific applications
                  </p>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                  {/* LUMI INDOOR - Priority Collection */}
                  <Link
                    to="/lumi-indoor"
                    className="group relative h-[280px] rounded-lg overflow-hidden border border-border hover:border-[hsl(var(--accent))] transition-all duration-300 hover:shadow-lg"
                    data-testid="collection-card-indoor"
                  >
                    <div 
                      className="absolute inset-0 bg-cover bg-center transition-transform duration-500 group-hover:scale-105"
                      style={{
                        backgroundImage: 'url(https://images.unsplash.com/photo-1773565199252-2a4614f9a403?w=800)',
                        filter: 'brightness(0.4)'
                      }}
                    />
                    <div className="absolute inset-0 bg-gradient-to-br from-black/60 to-black/30" />
                    <div className="relative h-full p-6 flex flex-col justify-end">
                      <h3 className="heading-mixed text-3xl text-white mb-2">
                        <span className="thin">LUMI</span> <span className="bold">INDOOR</span>
                      </h3>
                      <p className="text-white/80 text-sm mb-3">Premium indoor architectural lighting</p>
                      <div className="flex items-center text-white/90 text-xs font-medium">
                        <span>Explore Collection</span>
                        <ArrowRight className="w-4 h-4 ml-2 transition-transform group-hover:translate-x-1" />
                      </div>
                    </div>
                  </Link>
                  
                  {/* LUMI OUTDOOR - Priority Collection */}
                  <Link
                    to="/lumi-outdoor"
                    className="group relative h-[280px] rounded-lg overflow-hidden border border-border hover:border-[hsl(var(--accent))] transition-all duration-300 hover:shadow-lg"
                    data-testid="collection-card-outdoor"
                  >
                    <div 
                      className="absolute inset-0 bg-cover bg-center transition-transform duration-500 group-hover:scale-105"
                      style={{
                        backgroundImage: 'url(https://images.unsplash.com/photo-1773539040820-d2d0531b3fb8?w=800)',
                        filter: 'brightness(0.4)'
                      }}
                    />
                    <div className="absolute inset-0 bg-gradient-to-br from-black/60 to-black/30" />
                    <div className="relative h-full p-6 flex flex-col justify-end">
                      <h3 className="heading-mixed text-3xl text-white mb-2">
                        <span className="thin">LUMI</span> <span className="bold">OUTDOOR</span>
                      </h3>
                      <p className="text-white/80 text-sm mb-3">Weather-resistant outdoor solutions</p>
                      <div className="flex items-center text-white/90 text-xs font-medium">
                        <span>Explore Collection</span>
                        <ArrowRight className="w-4 h-4 ml-2 transition-transform group-hover:translate-x-1" />
                      </div>
                    </div>
                  </Link>
                  
                  {/* LUMI DECO */}
                  <Link
                    to="/lumi-deco"
                    className="group relative h-[220px] rounded-lg overflow-hidden border border-border hover:border-[hsl(var(--accent))] transition-all duration-300 hover:shadow-lg"
                    data-testid="collection-card-deco"
                  >
                    <div 
                      className="absolute inset-0 bg-cover bg-center transition-transform duration-500 group-hover:scale-105"
                      style={{
                        backgroundImage: 'url(https://images.unsplash.com/photo-1761157993834-13ad2799f662?w=600)',
                        filter: 'brightness(0.4)'
                      }}
                    />
                    <div className="absolute inset-0 bg-gradient-to-br from-black/60 to-black/30" />
                    <div className="relative h-full p-5 flex flex-col justify-end">
                      <h3 className="heading-mixed text-2xl text-white mb-2">
                        <span className="thin">LUMI</span> <span className="bold">DECO</span>
                      </h3>
                      <p className="text-white/80 text-xs mb-2">Decorative lighting fixtures</p>
                      <div className="flex items-center text-white/90 text-xs font-medium">
                        <span>Explore</span>
                        <ArrowRight className="w-3 h-3 ml-2 transition-transform group-hover:translate-x-1" />
                      </div>
                    </div>
                  </Link>
                  
                  {/* LUMI FLEX */}
                  <Link
                    to="/lumi-flex"
                    className="group relative h-[220px] rounded-lg overflow-hidden border border-border hover:border-[hsl(var(--accent))] transition-all duration-300 hover:shadow-lg"
                    data-testid="collection-card-flex"
                  >
                    <div 
                      className="absolute inset-0 bg-cover bg-center transition-transform duration-500 group-hover:scale-105"
                      style={{
                        backgroundImage: 'url(https://images.unsplash.com/photo-1570402290298-143753dadf0e?w=600)',
                        filter: 'brightness(0.4)'
                      }}
                    />
                    <div className="absolute inset-0 bg-gradient-to-br from-blue-900/60 to-black/40" />
                    <div className="relative h-full p-5 flex flex-col justify-end">
                      <h3 className="heading-mixed text-2xl text-white mb-2">
                        <span className="thin">LUMI</span> <span className="bold">FLEX</span>
                      </h3>
                      <p className="text-white/80 text-xs mb-2">Flexible strip & neon lighting</p>
                      <div className="flex items-center text-white/90 text-xs font-medium">
                        <span>Explore</span>
                        <ArrowRight className="w-3 h-3 ml-2 transition-transform group-hover:translate-x-1" />
                      </div>
                    </div>
                  </Link>
                </div>
                
                <Separator className="my-8" />
                
                <div className="text-center mb-6">
                  <h3 className="text-lg font-semibold mb-2">Or browse all products below</h3>
                  <p className="text-sm text-muted-foreground">
                    {total.toLocaleString()} architectural lighting solutions available
                  </p>
                </div>
              </div>
            )}
            
            {/* Loading State */}
            {loading && (
              <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4" data-testid="product-grid-loading">
                {[...Array(12)].map((_, i) => (
                  <Card key={i} className="overflow-hidden">
                    <Skeleton className="h-48 w-full" />
                    <CardContent className="p-4">
                      <Skeleton className="h-4 w-3/4 mb-2" />
                      <Skeleton className="h-3 w-1/2" />
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {/* Empty State */}
            {!loading && products.length === 0 && (
              <Card className="p-12 text-center" data-testid="catalog-zero-results">
                <Package className="w-16 h-16 mx-auto mb-4 text-muted-foreground opacity-50" />
                <h3 className="text-lg font-semibold mb-2">No products found</h3>
                <p className="text-sm text-muted-foreground mb-6">
                  {filters.activeFiltersCount > 0
                    ? "Try adjusting your filters to see more results"
                    : "No products available at the moment"}
                </p>
                {filters.activeFiltersCount > 0 && (
                  <div className="flex gap-2 justify-center">
                    <Button onClick={filters.clearFilters} variant="outline" data-testid="catalog-clear-filters-button">
                      Clear all filters
                    </Button>
                    {filters.scopeType !== 'global' && (
                      <Button onClick={filters.expandScope} variant="outline" data-testid="catalog-expand-scope-button">
                        Expand to all products
                      </Button>
                    )}
                  </div>
                )}
              </Card>
            )}

            {/* Product Grid */}
            {!loading && products.length > 0 && (
              <>
                <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-5" data-testid="product-grid">
                  {products.map((product) => {
                    // For grouped families: use family_slug for multi-article, canonical_slug for single
                    const slug = product.product_count > 1
                      ? (product.family_slug || product.family?.toLowerCase().replace(/\s+/g, '-'))
                      : (product.canonical_slug || product.family_slug);
                    const familyUrl = slug && product.primary_collection
                      ? `/${product.primary_collection}/${slug}`
                      : '/products/catalog';

                    return (
                      <Card 
                        key={product.product_id || product.canonical_slug}
                        className="overflow-hidden h-full bg-card border-border hover:border-[hsl(var(--accent))]/50 transition-all duration-200"
                        data-testid={`product-card-${product.product_id || product.canonical_slug}`}
                      >
                        {/* Product Image - Clickable to family page */}
                        <Link to={familyUrl}>
                          <div className="aspect-[4/3] bg-[#F5F5F5] relative overflow-hidden flex items-center justify-center p-4">
                            {product.primary_image ? (
                              <img
                                src={product.primary_image}
                                alt={product.family || product.name}
                                className="max-w-full max-h-full object-contain transition-transform duration-300 hover:scale-105"
                                loading="lazy"
                              />
                            ) : (
                              <div className="w-full h-full flex items-center justify-center">
                                <Lightbulb className="w-12 h-12 text-muted-foreground" />
                              </div>
                            )}
                            {/* Product count badge for multi-article families */}
                            {product.product_count > 1 ? (
                              <div className="absolute top-2 right-2 bg-black/70 text-white text-[10px] font-bold px-2 py-0.5 rounded-full backdrop-blur-sm">
                                {product.product_count} products · {product.variant_count} variants
                              </div>
                            ) : product.variant_count > 1 ? (
                              <div className="absolute top-2 right-2 bg-black/70 text-white text-[10px] font-bold px-2 py-0.5 rounded-full backdrop-blur-sm">
                                {product.variant_count} variants
                              </div>
                            ) : null}
                          </div>
                        </Link>
                        
                        <CardContent className="p-4">
                          {/* Collection label */}
                          {product.primary_collection && (
                            <div className="text-[10px] font-bold uppercase tracking-wider text-[hsl(var(--accent))] mb-1.5">
                              {product.primary_collection.replace('lumi-', '')}
                            </div>
                          )}
                          
                          {/* Family name - Primary title */}
                          <Link to={familyUrl}>
                            <h3 className="font-semibold text-sm mb-1 line-clamp-1 hover:text-[hsl(var(--accent))] transition-colors leading-snug" data-testid="product-card-title">
                              {product.family || product.name}
                            </h3>
                          </Link>
                          
                          {/* Category + base code */}
                          <p className="text-xs text-muted-foreground mb-3">
                            {product.primary_category_name || product.primary_category?.replace(/-/g, ' ')} {product.base_code && `· ${product.base_code}`}
                          </p>
                          
                          {/* Quick specs badges */}
                          <div className="flex gap-1 flex-wrap" data-testid="product-card-specs">
                            {product.power_numeric && (
                              <Badge variant="outline" className="text-[10px] font-mono border-[hsl(var(--accent))]/30 text-[hsl(var(--accent))]">
                                {product.power_range && product.power_range.length > 1 
                                  ? `${Math.min(...product.power_range)}-${Math.max(...product.power_range)}W`
                                  : `${product.power_numeric}W`}
                              </Badge>
                            )}
                            {product.ip_rating_normalized && (
                              <Badge variant="outline" className="text-[10px]">
                                {product.ip_rating_normalized}
                              </Badge>
                            )}
                            {product.cct_values && product.cct_values.length > 0 && (
                              <Badge variant="outline" className="text-[10px]">
                                {product.cct_values.length > 2
                                  ? `${product.cct_values[0]}-${product.cct_values[product.cct_values.length - 1]}K`
                                  : product.cct_values.map(c => `${c}K`).join(', ')}
                              </Badge>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>

                {/* Pagination */}
                {totalPages > 1 && (
                  <div className="flex items-center justify-center gap-2 mt-8">
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => filters.setPage(Math.max(1, filters.page - 1))}
                      disabled={filters.page === 1}
                      data-testid="catalog-pagination-prev"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </Button>
                    
                    <div className="flex items-center gap-1">
                      {[...Array(Math.min(5, totalPages))].map((_, i) => {
                        const pageNum = i + 1;
                        return (
                          <Button
                            key={pageNum}
                            variant={filters.page === pageNum ? "default" : "outline"}
                            size="sm"
                            onClick={() => filters.setPage(pageNum)}
                            data-testid={`catalog-pagination-${pageNum}`}
                          >
                            {pageNum}
                          </Button>
                        );
                      })}
                      {totalPages > 5 && <span className="px-2 text-sm text-muted-foreground">...</span>}
                      {totalPages > 5 && (
                        <Button
                          variant={filters.page === totalPages ? "default" : "outline"}
                          size="sm"
                          onClick={() => filters.setPage(totalPages)}
                        >
                          {totalPages}
                        </Button>
                      )}
                    </div>

                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => filters.setPage(Math.min(totalPages, filters.page + 1))}
                      disabled={filters.page === totalPages}
                      data-testid="catalog-pagination-next"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </Button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
