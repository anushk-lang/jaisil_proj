import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { Card } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { Checkbox } from '../../components/ui/checkbox';
import { X, ChevronDown, ChevronUp } from 'lucide-react';
import api from '../../lib/api';
import MultiTaxonomyFilterPanel from '../../components/MultiTaxonomyFilterPanel';
import ProductCardSpecFirst from '../../components/ProductCardSpecFirst';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function ProductsCatalog() {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  // State
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [perPage] = useState(24);

  // Filters state (updated for multi-taxonomy)
  const [availableFilters, setAvailableFilters] = useState({
    families: [],
    mounting_types: [],
    applications: [],
    colors: [],
    cct_options: [],
    ip_ratings: [],
  });
  const [selectedFilters, setSelectedFilters] = useState(() => ({
    collection: searchParams.get('collection') || '',
    category: searchParams.get('category') || '',
    mounting_type: searchParams.get('mounting_type') || '',  
    tronix_category: searchParams.get('tronix_category') || '',  
    flex_category: searchParams.get('flex_category') || '',  // NEW for LUMI FLEX
    application: searchParams.getAll('application') || [],  
    family: searchParams.getAll('family') || [],
    color: searchParams.getAll('color') || [],
    cct: searchParams.getAll('cct') || [],
    ip_rating: searchParams.getAll('ip_rating') || [],
    search: searchParams.get('search') || '',
  }));

  // Sidebar filter sections expanded state
  const [expandedSections, setExpandedSections] = useState({
    family: true,
    mounting: true,
    color: true,
    cct: true,
    ip_rating: true,
  });

  // Fetch available filters (context-aware)
  useEffect(() => {
    const fetchFilters = async () => {
      try {
        const params = new URLSearchParams();
        
        // Get current filters from URL search params
        const collection = searchParams.get('collection');
        const category = searchParams.get('category');
        const mounting_type = searchParams.get('mounting_type');
        const tronix_category = searchParams.get('tronix_category');
        const application = searchParams.get('application');
        const family = searchParams.get('family');
        
        if (collection) params.append('collection', collection);
        if (category) params.append('category', category);
        if (mounting_type) params.append('mounting_type', mounting_type);
        if (tronix_category) params.append('tronix_category_slug', tronix_category);
        if (application) params.append('application', application);
        if (family) params.append('family', family);
        
        const data = await api.get(`/product-filters?${params.toString()}`);
        setAvailableFilters(data);
      } catch (error) {
        console.error('Failed to fetch filters:', error);
      }
    };
    fetchFilters();
  }, [searchParams]); // Re-fetch whenever URL params change

  // Fetch products
  useEffect(() => {
    const fetchProducts = async () => {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        params.append('page', page);
        params.append('limit', perPage);

        if (selectedFilters.collection) params.append('collection', selectedFilters.collection);
        if (selectedFilters.category) params.append('category', selectedFilters.category);
        if (selectedFilters.mounting_type) params.append('mounting_type', selectedFilters.mounting_type);  
        if (selectedFilters.tronix_category) params.append('tronix_category_slug', selectedFilters.tronix_category);  
        if (selectedFilters.flex_category) params.append('flex_category_slug', selectedFilters.flex_category);  // NEW for FLEX
        if (selectedFilters.search) params.append('search', selectedFilters.search);

        selectedFilters.application.forEach(a => params.append('application', a));  // NEW
        selectedFilters.family.forEach(f => params.append('family', f));
        selectedFilters.color.forEach(c => params.append('color', c));
        selectedFilters.cct.forEach(c => params.append('cct', c));
        selectedFilters.ip_rating.forEach(ip => params.append('ip_rating', ip));

        const data = await api.get(`/product-catalog?${params.toString()}`);
        setProducts(data.products || []);
        setTotal(data.total || 0);
      } catch (error) {
        console.error('Failed to fetch products:', error);
        setProducts([]);
      } finally {
        setLoading(false);
      }
    };
    fetchProducts();
  }, [selectedFilters, page, perPage]);

  // Sync URL with filters
  useEffect(() => {
    const params = new URLSearchParams();
    if (selectedFilters.collection) params.set('collection', selectedFilters.collection);
    if (selectedFilters.category) params.set('category', selectedFilters.category);
    if (selectedFilters.mounting_type) params.set('mounting_type', selectedFilters.mounting_type);  
    if (selectedFilters.tronix_category) params.set('tronix_category', selectedFilters.tronix_category);  
    if (selectedFilters.flex_category) params.set('flex_category', selectedFilters.flex_category);  // NEW for FLEX
    if (selectedFilters.search) params.set('search', selectedFilters.search);
    
    selectedFilters.application.forEach(a => params.append('application', a));  // NEW
    selectedFilters.family.forEach(f => params.append('family', f));
    selectedFilters.color.forEach(c => params.append('color', c));
    selectedFilters.cct.forEach(c => params.append('cct', c));
    selectedFilters.ip_rating.forEach(ip => params.append('ip_rating', ip));
    if (page > 1) params.set('page', page);

    setSearchParams(params, { replace: true });
  }, [selectedFilters, page, setSearchParams]);

  // Handle filter changes from MultiTaxonomyFilterPanel
  const handleTaxonomyFilterChange = (filterType, value) => {
    if (filterType === 'clear_all') {
      setSelectedFilters({
        collection: '',
        category: '',
        mounting_type: '',
        tronix_category: '',
        flex_category: '',
        application: [],
        family: [],
        color: [],
        cct: [],
        ip_rating: [],
        search: '',
      });
    } else if (filterType === 'mounting_type') {
      // Single select - toggle off if clicking same
      setSelectedFilters(prev => ({
        ...prev,
        mounting_type: prev.mounting_type === value ? '' : value
      }));
    } else if (filterType === 'collection') {
      // Single select - toggle off if clicking same
      setSelectedFilters(prev => ({
        ...prev,
        collection: prev.collection === value ? '' : value
      }));
    } else if (filterType === 'application') {
      // Multi-select array
      setSelectedFilters(prev => ({
        ...prev,
        application: value
      }));
    }
    setPage(1);
  };

  // Handle filter toggle
  const toggleFilter = (filterType, value) => {
    setSelectedFilters(prev => {
      const current = prev[filterType];
      const updated = current.includes(value)
        ? current.filter(v => v !== value)
        : [...current, value];
      return { ...prev, [filterType]: updated };
    });
    setPage(1);
  };

  // Clear all filters
  const clearFilters = () => {
    setSelectedFilters({
      collection: '',
      category: '',
      family: [],
      mounting: [],
      color: [],
      cct: [],
      ip_rating: [],
      search: '',
    });
    setPage(1);
  };

  // Toggle section
  const toggleSection = (section) => {
    setExpandedSections(prev => ({ ...prev, [section]: !prev[section] }));
  };

  // Count active filters (excluding mounting_type and collection as they're primary)
  const activeFilterCount = 
    (selectedFilters.application?.length || 0) +
    (selectedFilters.family?.length || 0) +
    (selectedFilters.color?.length || 0) +
    (selectedFilters.cct?.length || 0) +
    (selectedFilters.ip_rating?.length || 0);

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Products', url: 'https://flipbook-gallery-1.preview.emergentagent.com/products/catalog' }
  ]);

  return (
    <>
      <SEO 
        title="Professional LED Lighting Catalog | 150+ Products"
        description="Browse LUMIBRIGHT's complete LED lighting catalog. Filter by mounting type, collection, application. Technical specifications, IES files, instant quotes. Track lights, downlights, outdoor fixtures."
        keywords="LED lighting catalog, professional lighting products, track lights, downlights, architectural lighting, commercial fixtures, technical specs"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-background pt-[72px]" data-testid="products-listing-page">
      <div className="max-w-[1600px] mx-auto px-4 md:px-6 lg:px-12">
        {/* Page Header */}
        <div className="mb-8">
          <p className="text-xs uppercase tracking-wider text-muted-foreground mb-2">Technical Lighting Catalogue</p>
          <h1 className="text-4xl md:text-5xl font-display mb-3" data-testid="page-title">
            <span style={{fontWeight: 300}}>All </span><span style={{fontWeight: 700}}>Products</span>
          </h1>
          <p className="text-muted-foreground">
            Find luminaires by mounting, collection, application, or family — all paths lead to the same spec sheets
          </p>
        </div>

        {/* Multi-Taxonomy Filter Panel */}
        <MultiTaxonomyFilterPanel 
          onFilterChange={handleTaxonomyFilterChange}
          activeFilters={selectedFilters}
        />

        <div className="flex gap-8">
          {/* Sidebar Advanced Filters */}
          <aside className="hidden md:block w-64 flex-shrink-0" data-testid="filters-sidebar">
            <div className="sticky top-24">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-semibold uppercase tracking-wider">Advanced Filters</h3>
                {activeFilterCount > 0 && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={clearFilters}
                    className="text-xs h-7"
                    data-testid="clear-filters-button"
                  >
                    Clear ({activeFilterCount})
                  </Button>
                )}
              </div>

              <div className="space-y-6">
                {/* Family Filter */}
                {availableFilters.families && availableFilters.families.length > 0 && (
                  <div>
                    <button
                      onClick={() => toggleSection('family')}
                      className="flex items-center justify-between w-full text-sm font-medium mb-3"
                      data-testid="family-filter-toggle"
                    >
                      Family
                      {expandedSections.family ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                    {expandedSections.family && (
                      <div className="space-y-2 pl-1">
                        {availableFilters.families.map(family => (
                          <label key={family} className="flex items-center gap-2 cursor-pointer">
                            <Checkbox
                              checked={selectedFilters.family.includes(family)}
                              onCheckedChange={() => toggleFilter('family', family)}
                              data-testid={`family-checkbox-${family}`}
                            />
                            <span className="text-sm text-muted-foreground">{family}</span>
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                <Separator />

                {/* Mounting Filter - Removed (now in taxonomy panel above) */}

                {/* Color Filter */}
                {availableFilters.colors && availableFilters.colors.length > 0 && (
                  <div>
                    <button
                      onClick={() => toggleSection('color')}
                      className="flex items-center justify-between w-full text-sm font-medium mb-3"
                      data-testid="color-filter-toggle"
                    >
                      Color
                      {expandedSections.color ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                    {expandedSections.color && (
                      <div className="space-y-2 pl-1">
                        {availableFilters.colors.map(color => (
                          <label key={color} className="flex items-center gap-2 cursor-pointer">
                            <Checkbox
                              checked={selectedFilters.color.includes(color)}
                              onCheckedChange={() => toggleFilter('color', color)}
                              data-testid={`color-checkbox-${color}`}
                            />
                            <span className="text-sm text-muted-foreground">{color}</span>
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                <Separator />

                {/* CCT Filter */}
                {availableFilters.cct_options && availableFilters.cct_options.length > 0 && (
                  <div>
                    <button
                      onClick={() => toggleSection('cct')}
                      className="flex items-center justify-between w-full text-sm font-medium mb-3"
                      data-testid="cct-filter-toggle"
                    >
                      CCT
                      {expandedSections.cct ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                    {expandedSections.cct && (
                      <div className="space-y-2 pl-1">
                        {availableFilters.cct_options.map(cct => (
                          <label key={cct} className="flex items-center gap-2 cursor-pointer">
                            <Checkbox
                              checked={selectedFilters.cct.includes(cct)}
                              onCheckedChange={() => toggleFilter('cct', cct)}
                              data-testid={`cct-checkbox-${cct}`}
                            />
                            <span className="text-sm text-muted-foreground">{cct}</span>
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                <Separator />

                {/* IP Rating Filter */}
                {availableFilters.ip_ratings && availableFilters.ip_ratings.length > 0 && (
                  <div>
                    <button
                      onClick={() => toggleSection('ip_rating')}
                      className="flex items-center justify-between w-full text-sm font-medium mb-3"
                      data-testid="ip-rating-filter-toggle"
                    >
                      IP Rating
                      {expandedSections.ip_rating ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                    {expandedSections.ip_rating && (
                      <div className="space-y-2 pl-1">
                        {availableFilters.ip_ratings.map(ip => (
                          <label key={ip} className="flex items-center gap-2 cursor-pointer">
                            <Checkbox
                              checked={selectedFilters.ip_rating.includes(ip)}
                              onCheckedChange={() => toggleFilter('ip_rating', ip)}
                              data-testid={`ip-rating-checkbox-${ip}`}
                            />
                            <span className="text-sm text-muted-foreground">{ip}</span>
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </aside>

          {/* Products Grid */}
          <div className="flex-1">
            {/* Active Filters */}
            {activeFilterCount > 0 && (
              <div className="mb-6 flex flex-wrap gap-2" data-testid="active-filters">
                {(selectedFilters.application || []).map(a => (
                  <Badge key={a} variant="secondary" className="gap-1">
                    Application: {a}
                    <button onClick={() => handleTaxonomyFilterChange('application', (selectedFilters.application || []).filter(app => app !== a))} className="ml-1">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
                {(selectedFilters.family || []).map(f => (
                  <Badge key={f} variant="secondary" className="gap-1">
                    Family: {f}
                    <button onClick={() => toggleFilter('family', f)} className="ml-1">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
                {(selectedFilters.color || []).map(c => (
                  <Badge key={c} variant="secondary" className="gap-1">
                    Color: {c}
                    <button onClick={() => toggleFilter('color', c)} className="ml-1">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
                {(selectedFilters.cct || []).map(c => (
                  <Badge key={c} variant="secondary" className="gap-1">
                    CCT: {c}
                    <button onClick={() => toggleFilter('cct', c)} className="ml-1">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
                {(selectedFilters.ip_rating || []).map(ip => (
                  <Badge key={ip} variant="secondary" className="gap-1">
                    IP: {ip}
                    <button onClick={() => toggleFilter('ip_rating', ip)} className="ml-1">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
              </div>
            )}

            {/* Loading State */}
            {loading ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                {[...Array(6)].map((_, i) => (
                  <Card key={i} className="p-6 h-80 animate-pulse bg-muted" />
                ))}
              </div>
            ) : products.length === 0 ? (
              /* Empty State */
              <div className="text-center py-20" data-testid="no-products-message">
                <p className="text-xl text-muted-foreground mb-2">No products found</p>
                <p className="text-sm text-muted-foreground mb-6">Try adjusting your filters</p>
                {activeFilterCount > 0 && (
                  <Button onClick={clearFilters} variant="outline">
                    Clear All Filters
                  </Button>
                )}
              </div>
            ) : (
              /* Products Grid */
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8" data-testid="products-grid">
                  {products.map(product => (
                    <ProductCardSpecFirst key={product.product_id} product={product} />
                  ))}
                </div>

                {/* Pagination */}
                {total > perPage && (
                  <div className="flex items-center justify-center gap-2 mt-8" data-testid="pagination">
                    <Button
                      variant="outline"
                      onClick={() => setPage(p => Math.max(1, p - 1))}
                      disabled={page === 1}
                    >
                      Previous
                    </Button>
                    <span className="text-sm text-muted-foreground px-4">
                      Page {page} of {Math.ceil(total / perPage)}
                    </span>
                    <Button
                      variant="outline"
                      onClick={() => setPage(p => p + 1)}
                      disabled={page >= Math.ceil(total / perPage)}
                    >
                      Next
                    </Button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
    </>
  );
}
