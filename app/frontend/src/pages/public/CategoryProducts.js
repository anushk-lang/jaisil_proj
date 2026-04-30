import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../../lib/api';
import { Card, CardContent } from '../../components/ui/card';
import { Sheet, SheetContent, SheetTrigger } from '../../components/ui/sheet';
import { Skeleton } from '../../components/ui/skeleton';
import { Search, SlidersHorizontal, X } from 'lucide-react';

export default function CategoryProducts() {
  const { brandSlug, categorySlug } = useParams();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filters, setFilters] = useState({
    location: '',
    fixation: '',
    installation: '',
    shape: '',
    cct: '',
    ip_rating: ''
  });

  useEffect(() => {
    loadProducts();
  }, [brandSlug, categorySlug, searchTerm, filters]);

  const loadProducts = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (searchTerm) params.append('search', searchTerm);
      Object.entries(filters).forEach(([key, value]) => {
        if (value) params.append(key, value);
      });
      
      const data = await api.get(`/public/brands/${brandSlug}/categories/${categorySlug}?${params}`);
      setProducts(data.items || []);
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setLoading(false);
    }
  };

  const clearFilters = () => {
    setFilters({
      location: '',
      fixation: '',
      installation: '',
      shape: '',
      cct: '',
      ip_rating: ''
    });
  };

  const activeFilterCount = Object.values(filters).filter(v => v).length;

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Breadcrumb & Hero */}
      <section className="border-b border-gray-200 py-8">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
            <Link to="/products" className="hover:text-black">Products</Link>
            <span>/</span>
            <Link to={`/products/${brandSlug}`} className="hover:text-black capitalize">
              {brandSlug.replace(/-/g, ' ')}
            </Link>
            <span>/</span>
            <span className="text-black capitalize">{categorySlug.replace(/-/g, ' ')}</span>
          </div>
          <h1 className="font-display text-4xl font-bold capitalize">
            {categorySlug.replace(/-/g, ' ')}
          </h1>
        </div>
      </section>

      {/* Main Content */}
      <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Desktop Filters Sidebar */}
          <aside className="hidden lg:block lg:col-span-1">
            <div className="bg-white border border-gray-200 p-6 sticky top-24">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-2">
                  <SlidersHorizontal className="w-5 h-5" />
                  <h3 className="font-display text-lg font-bold">Filters</h3>
                </div>
                {activeFilterCount > 0 && (
                  <button
                    onClick={clearFilters}
                    className="text-xs text-gray-500 hover:text-black"
                  >
                    Clear ({activeFilterCount})
                  </button>
                )}
              </div>

              {/* Search */}
              <div className="mb-6">
                <label className="text-sm font-medium text-gray-700 mb-2 block">Search</label>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Search products..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded focus:outline-none focus:ring-2 focus:ring-black text-sm"
                    data-testid="products-search-input"
                  />
                </div>
              </div>

              {/* DeltaLight-style filter options */}
              <div className="space-y-4">
                <div>
                  <label className="text-xs uppercase tracking-wider text-gray-500 mb-2 block">Location</label>
                  <select
                    value={filters.location}
                    onChange={(e) => setFilters({...filters, location: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-black"
                  >
                    <option value="">All</option>
                    <option value="Indoor">Indoor</option>
                    <option value="Outdoor">Outdoor</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs uppercase tracking-wider text-gray-500 mb-2 block">CCT</label>
                  <select
                    value={filters.cct}
                    onChange={(e) => setFilters({...filters, cct: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-black"
                  >
                    <option value="">All</option>
                    <option value="2700K">2700K Warm</option>
                    <option value="3000K">3000K Warm White</option>
                    <option value="4000K">4000K Neutral</option>
                    <option value="6500K">6500K Cool</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs uppercase tracking-wider text-gray-500 mb-2 block">IP Rating</label>
                  <select
                    value={filters.ip_rating}
                    onChange={(e) => setFilters({...filters, ip_rating: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-black"
                  >
                    <option value="">All</option>
                    <option value="IP20">IP20</option>
                    <option value="IP44">IP44</option>
                    <option value="IP65">IP65</option>
                    <option value="IP67">IP67</option>
                  </select>
                </div>
              </div>
            </div>
          </aside>

          {/* Mobile Filter Button */}
          <div className="lg:hidden mb-4">
            <Sheet>
              <SheetTrigger asChild>
                <button className="flex items-center gap-2 px-4 py-2 border border-black rounded hover:bg-black hover:text-white transition-colors">
                  <SlidersHorizontal className="w-4 h-4" />
                  <span>Filters {activeFilterCount > 0 && `(${activeFilterCount})`}</span>
                </button>
              </SheetTrigger>
              <SheetContent side="right" className="w-80">
                <div className="py-4">
                  <h3 className="font-display text-lg font-bold mb-6">Filters</h3>
                  {/* Same filter controls as desktop */}
                  <div className="space-y-4">
                    <div>
                      <label className="text-xs uppercase tracking-wider text-gray-500 mb-2 block">Location</label>
                      <select
                        value={filters.location}
                        onChange={(e) => setFilters({...filters, location: e.target.value})}
                        className="w-full px-3 py-2 border border-gray-200 rounded text-sm"
                      >
                        <option value="">All</option>
                        <option value="Indoor">Indoor</option>
                        <option value="Outdoor">Outdoor</option>
                      </select>
                    </div>
                    <div>
                      <label className="text-xs uppercase tracking-wider text-gray-500 mb-2 block">CCT</label>
                      <select
                        value={filters.cct}
                        onChange={(e) => setFilters({...filters, cct: e.target.value})}
                        className="w-full px-3 py-2 border border-gray-200 rounded text-sm"
                      >
                        <option value="">All</option>
                        <option value="2700K">2700K</option>
                        <option value="3000K">3000K</option>
                        <option value="4000K">4000K</option>
                      </select>
                    </div>
                  </div>
                </div>
              </SheetContent>
            </Sheet>
          </div>

          {/* Products Grid */}
          <main className="lg:col-span-3">
            <div className="mb-6">
              <p className="text-sm text-gray-600">
                {products.length} {products.length === 1 ? 'product' : 'products'} found
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-6">
              {loading ? (
                Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="h-96 rounded" />
                ))
              ) : products.length === 0 ? (
                <div className="col-span-full text-center py-20">
                  <p className="text-gray-500">No products found. Try adjusting your filters.</p>
                </div>
              ) : (
                products.map(product => (
                  <Link
                    key={product.product_id}
                    to={`/products/${brandSlug}/${categorySlug}/${product.slug}`}
                    className="group"
                    data-testid="product-card"
                  >
                    <Card className="overflow-hidden hover:shadow-xl transition-shadow">
                      <div className="aspect-square bg-gray-100 overflow-hidden relative">
                        <img
                          src={product.main_image || 'https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=600&q=90'}
                          alt={product.name}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                        />
                      </div>
                      <CardContent className="p-5">
                        <h3 className="font-display text-lg font-semibold mb-2 group-hover:text-gray-600 transition-colors">
                          {product.name}
                        </h3>
                        {product.specs?.power && (
                          <p className="text-xs font-mono text-gray-500 mb-2">{product.specs.power}</p>
                        )}
                        {product.tagline && (
                          <p className="text-sm text-gray-600 line-clamp-2">{product.tagline}</p>
                        )}
                      </CardContent>
                    </Card>
                  </Link>
                ))
              )}
            </div>
          </main>
        </div>
      </div>
    </div>
  );
}
