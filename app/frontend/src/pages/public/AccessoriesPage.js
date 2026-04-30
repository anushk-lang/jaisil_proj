import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Card } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Badge } from '../../components/ui/badge';
import { Skeleton } from '../../components/ui/skeleton';
import { Search, ArrowRight, X, Box } from 'lucide-react';
import SEO, { generateWebPageSchema } from '../../components/SEO';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export default function AccessoriesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [accessories, setAccessories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('');
  const [categories, setCategories] = useState([]);

  const limit = 24;

  useEffect(() => {
    const fetchAccessories = async () => {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        params.append('page', page);
        params.append('page_size', limit);
        if (category) params.append('category', category);
        
        const response = await fetch(`${BACKEND_URL}/api/search/accessories?${params.toString()}`);
        const data = await response.json();
        setAccessories(data.results || []);
        setTotal(data.total || 0);
        setCategories(data.categories || []);
      } catch (error) {
        console.error('Failed to fetch accessories:', error);
        setAccessories([]);
        setTotal(0);
      } finally {
        setLoading(false);
      }
    };

    fetchAccessories();
  }, [page, category]);

  const handleClearFilters = () => {
    setCategory('');
    setPage(1);
    setSearchParams({});
  };

  const filteredAccessories = accessories.filter(acc =>
    search === '' || 
    acc.name?.toLowerCase().includes(search.toLowerCase()) ||
    acc.base_code?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-background" data-testid="accessories-page">
      <SEO
        title="Accessories & Components"
        description="Browse LUMIBRIGHT lighting accessories and components. Drivers, connectors, mounting hardware, diffusers and replacement parts for professional LED systems."
        type="website"
        schema={generateWebPageSchema('Accessories & Components', 'Lighting accessories by LUMIBRIGHT', BACKEND_URL, '/accessories')}
      />
      {/* Hero Section */}
      <div className="relative bg-gradient-to-r from-muted/30 to-muted/10 border-b border-border py-16 mt-[72px]">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12">
          <div className="max-w-3xl">
            <p className="text-xs uppercase tracking-[0.2em] text-[hsl(var(--accent))] mb-4 font-medium">
              ACCESSORIES & COMPONENTS
            </p>
            <h1 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-4 leading-tight">
              <span className="thin">LIGHTING</span> <span className="bold">ACCESSORIES</span>
            </h1>
            <p className="text-sm text-muted-foreground max-w-2xl">
              Enhance your lighting installations with our comprehensive range of accessories, mounting hardware, drivers, controllers, and components
            </p>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-12">
        {/* Filters & Search Bar */}
        <div className="mb-8">
          <div className="flex flex-col md:flex-row gap-4 items-start md:items-center justify-between mb-6">
            {/* Search */}
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                type="text"
                placeholder="Search accessories..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-10"
                data-testid="accessories-search-input"
              />
            </div>

            {/* Filters */}
            <div className="flex gap-3 flex-wrap">
              <div className="flex gap-2 flex-wrap">
                <Button
                  variant={!category ? "default" : "outline"}
                  size="sm"
                  onClick={() => { setCategory(''); setPage(1); }}
                  data-testid="filter-all"
                >
                  All ({total})
                </Button>
                {categories.map(cat => (
                  <Button
                    key={cat.value}
                    variant={category === cat.value ? "default" : "outline"}
                    size="sm"
                    onClick={() => { setCategory(cat.value); setPage(1); }}
                    data-testid={`filter-${cat.value}`}
                  >
                    {cat.value.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase())} ({cat.count})
                  </Button>
                ))}
              </div>

              {category && (
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={handleClearFilters}
                  data-testid="accessories-clear-filters"
                >
                  Clear Filters
                  <X className="w-3 h-3 ml-2" />
                </Button>
              )}
            </div>
          </div>

          {/* Active Filters */}
          {category && (
            <div className="flex gap-2 flex-wrap">
              <Badge variant="secondary" className="gap-2">
                Category: {category.replace(/-/g, ' ')}
                <button onClick={() => setCategory('')} className="hover:bg-muted rounded-full p-0.5"><X className="w-3 h-3" /></button>
              </Badge>
            </div>
          )}
        </div>

        {/* Results Count */}
        <div className="mb-6">
          <p className="text-sm text-muted-foreground" data-testid="accessories-count">
            {loading ? 'Loading...' : `${filteredAccessories.length} accessories found`}
          </p>
        </div>

        {/* Accessories Grid */}
        {loading ? (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-4">
            {[...Array(12)].map((_, i) => (
              <Card key={i} className="overflow-hidden">
                <Skeleton className="w-full h-40" />
                <div className="p-4 space-y-2">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-3 w-1/2" />
                </div>
              </Card>
            ))}
          </div>
        ) : filteredAccessories.length === 0 ? (
          <Card className="p-12 text-center">
            <Box className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg heading-mixed mb-2">
              <span className="thin">NO</span> <span className="bold">ACCESSORIES</span>
            </h3>
            <p className="text-sm text-muted-foreground mb-6">
              No accessories found matching your criteria
            </p>
            {(category || search) && (
              <Button 
                variant="outline"
                onClick={() => {
                  handleClearFilters();
                  setSearch('');
                }}
              >
                Clear All Filters
              </Button>
            )}
          </Card>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-4">
            {filteredAccessories.map((accessory) => (
              <div
                key={accessory.product_id}
                className="group"
                data-testid="accessory-card"
              >
                <Card className="overflow-hidden h-full transition-all hover:shadow-lg hover:border-[hsl(var(--accent))]">
                  <div className="relative aspect-square bg-muted overflow-hidden">
                    {accessory.primary_image ? (
                      <img
                        src={accessory.primary_image}
                        alt={accessory.name}
                        className="w-full h-full object-cover transition-transform group-hover:scale-105"
                        loading="lazy"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <Box className="w-12 h-12 text-muted-foreground" />
                      </div>
                    )}
                    {accessory.object_class !== 'accessory' && (
                      <Badge className="absolute top-2 left-2 text-[9px] bg-black/60 text-white backdrop-blur-sm">{accessory.object_class}</Badge>
                    )}
                  </div>
                  <div className="p-3 space-y-2">
                    <h3 className="text-sm font-medium line-clamp-2 group-hover:text-[hsl(var(--accent))] transition-colors">
                      {accessory.family || accessory.name}
                    </h3>
                    {accessory.base_code && (
                      <p className="text-xs text-muted-foreground font-mono">{accessory.base_code}</p>
                    )}
                    <p className="text-xs text-muted-foreground">{accessory.primary_category_name || accessory.primary_category}</p>
                  </div>
                </Card>
              </div>
            ))}
          </div>
        )}

        {/* Pagination */}
        {!loading && total > limit && (
          <div className="mt-12 flex justify-center gap-2">
            <Button
              variant="outline"
              disabled={page === 1}
              onClick={() => setPage(p => p - 1)}
            >
              Previous
            </Button>
            <div className="flex items-center gap-2 px-4">
              <span className="text-sm text-muted-foreground">
                Page {page} of {Math.ceil(total / limit)}
              </span>
            </div>
            <Button
              variant="outline"
              disabled={page >= Math.ceil(total / limit)}
              onClick={() => setPage(p => p + 1)}
            >
              Next
            </Button>
          </div>
        )}

        {/* Call to Action */}
        <div className="mt-16 text-center">
          <Card className="inline-block p-8 border-[hsl(var(--accent))]">
            <h3 className="text-xl heading-mixed mb-3">
              <span className="thin">NEED</span> <span className="bold">HELP?</span>
            </h3>
            <p className="text-sm text-muted-foreground mb-4 max-w-md">
              Can't find the right accessory? Our technical team can help you find the perfect components for your project.
            </p>
            <Link to="/contact">
              <Button className="bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90 text-foreground">
                Contact Technical Support
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </Card>
        </div>
      </div>
    </div>
  );
}
