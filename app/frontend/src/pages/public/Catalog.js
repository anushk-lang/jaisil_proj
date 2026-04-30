import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { Card, CardContent } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Skeleton } from '../../components/ui/skeleton';
import { Search, SlidersHorizontal } from 'lucide-react';

export default function Catalog() {
  const [products, setProducts] = useState([]);
  const [filters, setFilters] = useState({});
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedFilters, setSelectedFilters] = useState({
    location: '',
    category: '',
    brand: ''
  });

  useEffect(() => {
    loadProducts();
    loadFilters();
  }, [searchTerm, selectedFilters]);

  const loadProducts = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (searchTerm) params.append('search', searchTerm);
      if (selectedFilters.category) params.append('category', selectedFilters.category);
      if (selectedFilters.brand) params.append('brand', selectedFilters.brand);
      
      const data = await api.get(`/public/catalog?${params}`);
      setProducts(data.items || []);
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadFilters = async () => {
    try {
      const data = await api.get('/public/filters');
      setFilters(data || {});
    } catch (err) {
      console.error('Failed to load filters');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pt-[72px]">
      {/* Hero */}
      <section className="bg-white border-b border-gray-200 py-12">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="max-w-3xl">
            <h1 className="font-display text-4xl sm:text-5xl font-bold mb-4">
              Product Catalogue
            </h1>
            <p className="text-lg text-gray-600">
              Explore our complete range of professional LED lighting solutions
            </p>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Sidebar - DeltaLight Style Filters */}
          <aside className="lg:col-span-1">
            <div className="bg-white rounded-lg p-6 sticky top-24">
              <div className="flex items-center gap-2 mb-6">
                <SlidersHorizontal className="w-5 h-5" />
                <h3 className="font-display text-lg font-bold">Filters</h3>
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
                    className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                  />
                </div>
              </div>

              {/* Location */}
              <div className="mb-6">
                <label className="text-sm font-medium text-gray-700 mb-2 block">Location</label>
                <select
                  value={selectedFilters.location}
                  onChange={(e) => setSelectedFilters({...selectedFilters, location: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                >
                  <option value="">All Locations</option>
                  <option value="indoor">Indoor</option>
                  <option value="outdoor">Outdoor</option>
                  <option value="wet">Wet Locations</option>
                </select>
              </div>

              {/* Category */}
              <div className="mb-6">
                <label className="text-sm font-medium text-gray-700 mb-2 block">Product Family</label>
                <select
                  value={selectedFilters.category}
                  onChange={(e) => setSelectedFilters({...selectedFilters, category: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                >
                  <option value="">All Families</option>
                  {filters.categories?.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>

              {/* Brand */}
              <div className="mb-6">
                <label className="text-sm font-medium text-gray-700 mb-2 block">Brand</label>
                <select
                  value={selectedFilters.brand}
                  onChange={(e) => setSelectedFilters({...selectedFilters, brand: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                >
                  <option value="">All Brands</option>
                  {filters.brands?.map(brand => (
                    <option key={brand} value={brand}>{brand}</option>
                  ))}
                </select>
              </div>

              {/* Reset */}
              <button
                onClick={() => setSelectedFilters({ location: '', category: '', brand: '' })}
                className="w-full py-2 text-sm font-medium text-gray-600 hover:text-black transition-colors"
              >
                Reset filters
              </button>
            </div>
          </aside>

          {/* Products Grid */}
          <main className="lg:col-span-3">
            <div className="mb-6 flex items-center justify-between">
              <p className="text-sm text-gray-600">
                {products.length} products found
              </p>
              <select className="px-4 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-black">
                <option>Newest first</option>
                <option>Name A-Z</option>
                <option>Name Z-A</option>
              </select>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-6">
              {loading ? (
                Array.from({ length: 9 }).map((_, i) => (
                  <Skeleton key={i} className="h-96 rounded-lg" />
                ))
              ) : products.length === 0 ? (
                <div className="col-span-full text-center py-20">
                  <p className="text-gray-500">No products found. Try adjusting your filters.</p>
                </div>
              ) : (
                products.map(product => (
                  <Link key={product.product_id} to={`/product/${product.product_id}`} className="group">
                    <Card className="overflow-hidden hover:shadow-xl transition-shadow">
                      <div className="aspect-square bg-gray-100 overflow-hidden relative">
                        <img
                          src={product.image_url || 'https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=600&q=90'}
                          alt={product.name}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                        />
                        {product.new && (
                          <Badge className="absolute top-4 right-4 bg-black text-white">New</Badge>
                        )}
                      </div>
                      <CardContent className="p-5">
                        <h3 className="font-display text-lg font-semibold mb-2 group-hover:text-gray-600 transition-colors">
                          {product.name}
                        </h3>
                        {product.category && (
                          <p className="text-xs font-mono text-gray-500 mb-2">{product.category} {product.subcategory && `• ${product.subcategory}`}</p>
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
