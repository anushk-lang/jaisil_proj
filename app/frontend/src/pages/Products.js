import React, { useState, useEffect, useCallback } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import api from '../lib/api';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Skeleton } from '../components/ui/skeleton';
import StatusPill from '../components/StatusPill';
import { Search, Package, ChevronLeft, ChevronRight, ExternalLink, Sparkles, Image as ImageIcon } from 'lucide-react';

export default function Products() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(0);
  const [loading, setLoading] = useState(true);
  const [brands, setBrands] = useState([]);
  const [categories, setCategories] = useState([]);
  
  const page = parseInt(searchParams.get('page') || '1');
  const search = searchParams.get('search') || '';
  const brandFilter = searchParams.get('brand') || '';
  const subcategoryFilter = searchParams.get('subcategory') || '';

  const fetchProducts = useCallback(async () => {
    setLoading(true);
    try {
      let url = `/products?page=${page}&limit=20`;
      if (search) url += `&search=${encodeURIComponent(search)}`;
      if (brandFilter) url += `&category=${encodeURIComponent(brandFilter)}`;
      if (subcategoryFilter) url += `&subcategory=${encodeURIComponent(subcategoryFilter)}`;
      const data = await api.get(url);
      setProducts(data.items || []);
      setTotal(data.total || 0);
      setPages(data.pages || 0);
    } catch (err) {
      console.error('Failed to fetch products:', err);
    } finally {
      setLoading(false);
    }
  }, [page, search, brandFilter, subcategoryFilter]);

  useEffect(() => {
    fetchProducts();
  }, [fetchProducts]);

  useEffect(() => {
    api.get('/brands').then(setBrands).catch(() => {});
  }, []);

  const updateParam = (key, value) => {
    const params = new URLSearchParams(searchParams);
    if (value) {
      params.set(key, value);
    } else {
      params.delete(key);
    }
    if (key !== 'page') params.set('page', '1');
    setSearchParams(params);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="admin-gradient-header -mx-4 md:-mx-6 -mt-4 md:-mt-6 px-4 md:px-6 pt-6 pb-8 mb-2">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-display font-bold tracking-tight">Products</h1>
            <p className="text-muted-foreground mt-1">{total.toLocaleString()} products in catalog</p>
          </div>
        </div>
      </div>

      {/* Filters */}
      <Card className="border-border">
        <CardContent className="p-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search products..."
                value={search}
                onChange={(e) => updateParam('search', e.target.value)}
                className="pl-9"
                data-testid="products-search-input"
              />
            </div>
            <Select value={brandFilter} onValueChange={(v) => updateParam('brand', v === 'all' ? '' : v)}>
              <SelectTrigger className="w-[180px]" data-testid="products-brand-filter">
                <SelectValue placeholder="All Brands" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Brands</SelectItem>
                {brands.map(b => (
                  <SelectItem key={b.slug} value={b.name}>{b.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Products Table */}
      <Card className="border-border shadow-sm">
        <div className="overflow-auto">
          <Table data-testid="products-table">
            <TableHeader>
              <TableRow className="bg-card">
                <TableHead className="w-12">#</TableHead>
                <TableHead className="w-16">Image</TableHead>
                <TableHead>Product Name</TableHead>
                <TableHead>SKU</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Subcategory</TableHead>
                <TableHead>Detail</TableHead>
                <TableHead>AI</TableHead>
                <TableHead className="w-16">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                Array.from({ length: 10 }).map((_, i) => (
                  <TableRow key={i}>
                    {Array.from({ length: 9 }).map((_, j) => (
                      <TableCell key={j}><Skeleton className="h-5 w-full" /></TableCell>
                    ))}
                  </TableRow>
                ))
              ) : products.length > 0 ? (
                products.map((p, i) => (
                  <TableRow key={p.product_id} className="data-table-row">
                    <TableCell className="text-xs text-muted-foreground font-mono">
                      {(page - 1) * 20 + i + 1}
                    </TableCell>
                    <TableCell>
                      {p.image_url ? (
                        <div className="w-10 h-10 rounded border border-border overflow-hidden bg-muted">
                          <img src={p.image_url} alt="" className="w-full h-full object-cover" />
                        </div>
                      ) : (
                        <div className="w-10 h-10 rounded border border-border bg-muted flex items-center justify-center">
                          <ImageIcon className="w-4 h-4 text-muted-foreground" />
                        </div>
                      )}
                    </TableCell>
                    <TableCell>
                      <Link to={`/products/${p.product_id}`} className="text-sm font-medium hover:text-[hsl(var(--primary))] transition-colors">
                        {p.name?.substring(0, 60)}{p.name?.length > 60 ? '...' : ''}
                      </Link>
                    </TableCell>
                    <TableCell className="font-mono text-xs text-muted-foreground">{p.sku || '-'}</TableCell>
                    <TableCell className="text-sm">{p.category || '-'}</TableCell>
                    <TableCell className="text-sm">{p.subcategory || '-'}</TableCell>
                    <TableCell>
                      {p.has_detail ? (
                        <StatusPill status="completed" />
                      ) : (
                        <StatusPill status="pending" />
                      )}
                    </TableCell>
                    <TableCell>
                      {p.ai_description ? (
                        <Sparkles className="w-4 h-4 text-purple-500" />
                      ) : (
                        <span className="text-xs text-muted-foreground">-</span>
                      )}
                    </TableCell>
                    <TableCell>
                      <Link to={`/products/${p.product_id}`}>
                        <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                          <ExternalLink className="w-4 h-4" />
                        </Button>
                      </Link>
                    </TableCell>
                  </TableRow>
                ))
              ) : (
                <TableRow>
                  <TableCell colSpan={9} className="text-center py-12">
                    <Package className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                    <p className="text-muted-foreground">No products found. Run an import to get started.</p>
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </div>

        {/* Pagination */}
        {pages > 1 && (
          <div className="flex items-center justify-between p-4 border-t border-border">
            <p className="text-sm text-muted-foreground">
              Page {page} of {pages} ({total.toLocaleString()} products)
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => updateParam('page', String(page - 1))}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= pages}
                onClick={() => updateParam('page', String(page + 1))}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
}
