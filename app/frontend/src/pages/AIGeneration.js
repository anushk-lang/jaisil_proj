import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Skeleton } from '../components/ui/skeleton';
import { Progress } from '../components/ui/progress';
import { toast } from 'sonner';
import ReactMarkdown from 'react-markdown';
import {
  Sparkles, Search, Loader2, FileText, Download,
  Package, ChevronLeft, ChevronRight, Eye, Wand2
} from 'lucide-react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogClose } from '../components/ui/dialog';

export default function AIGeneration() {
  const [products, setProducts] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [generating, setGenerating] = useState({});
  const [previewContent, setPreviewContent] = useState(null);
  const [previewTitle, setPreviewTitle] = useState('');

  const fetchProducts = async () => {
    setLoading(true);
    try {
      let url = `/products?page=${page}&limit=15&has_detail=true`;
      if (search) url += `&search=${encodeURIComponent(search)}`;
      const data = await api.get(url);
      setProducts(data.items || []);
      setTotal(data.total || 0);
      setPages(data.pages || 0);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchProducts(); }, [page, search]);

  const handleGenerate = async (productId, type) => {
    const key = `${productId}-${type}`;
    setGenerating(g => ({ ...g, [key]: true }));
    try {
      const result = await api.post('/ai/generate', {
        product_id: productId,
        generation_type: type,
      });
      toast.success(`${type} generated successfully!`);
      fetchProducts();
    } catch (err) {
      toast.error(`Generation failed: ${err.message}`);
    } finally {
      setGenerating(g => ({ ...g, [key]: false }));
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="admin-gradient-header -mx-4 md:-mx-6 -mt-4 md:-mt-6 px-4 md:px-6 pt-6 pb-8 mb-2">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-display font-bold tracking-tight">AI Generation</h1>
            <p className="text-muted-foreground mt-1">Generate descriptions, datasheets, and structured specs</p>
          </div>
        </div>
      </div>

      {/* Search */}
      <Card className="border-border">
        <CardContent className="p-4">
          <div className="flex items-center gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search products with details..."
                value={search}
                onChange={e => { setSearch(e.target.value); setPage(1); }}
                className="pl-9"
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Products Grid */}
      <div className="space-y-3">
        {loading ? (
          Array.from({ length: 5 }).map((_, i) => (
            <Card key={i} className="border-border"><CardContent className="p-4"><Skeleton className="h-16 w-full" /></CardContent></Card>
          ))
        ) : products.length > 0 ? (
          products.map(p => (
            <Card key={p.product_id} className="border-border hover:shadow-sm transition-shadow">
              <CardContent className="p-4">
                <div className="flex items-start gap-4">
                  {/* Image */}
                  <div className="w-16 h-16 rounded-lg border border-border overflow-hidden bg-muted flex-shrink-0">
                    {p.image_url ? (
                      <img src={p.image_url} alt="" className="w-full h-full object-cover" />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <Package className="w-6 h-6 text-muted-foreground" />
                      </div>
                    )}
                  </div>
                  {/* Info */}
                  <div className="flex-1 min-w-0">
                    <Link to={`/products/${p.product_id}`} className="text-sm font-medium hover:text-[hsl(var(--primary))] transition-colors">
                      {p.name?.substring(0, 80)}
                    </Link>
                    <div className="flex items-center gap-3 mt-1">
                      <span className="text-xs font-mono text-muted-foreground">{p.sku || 'No SKU'}</span>
                      <span className="text-xs text-muted-foreground">{p.category}</span>
                    </div>
                  </div>
                  {/* Actions */}
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleGenerate(p.product_id, 'description')}
                      disabled={generating[`${p.product_id}-description`]}
                      data-testid="ai-generate-button"
                    >
                      {generating[`${p.product_id}-description`] ? (
                        <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                      ) : (
                        <Sparkles className="w-3 h-3 mr-1" />
                      )}
                      {p.ai_description ? 'Re-gen' : 'Description'}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleGenerate(p.product_id, 'datasheet')}
                      disabled={generating[`${p.product_id}-datasheet`]}
                    >
                      {generating[`${p.product_id}-datasheet`] ? (
                        <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                      ) : (
                        <FileText className="w-3 h-3 mr-1" />
                      )}
                      {p.ai_datasheet ? 'Re-gen' : 'Datasheet'}
                    </Button>
                    {(p.ai_description || p.ai_datasheet) && (
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => {
                              setPreviewContent(p.ai_datasheet || p.ai_description);
                              setPreviewTitle(p.name);
                            }}
                          >
                            <Eye className="w-3 h-3" />
                          </Button>
                        </DialogTrigger>
                        <DialogContent className="max-w-3xl max-h-[80vh] overflow-auto">
                          <DialogHeader>
                            <DialogTitle className="text-lg">{previewTitle}</DialogTitle>
                          </DialogHeader>
                          <div className="ai-preview-content prose prose-sm max-w-none mt-4" data-testid="ai-preview-panel">
                            <ReactMarkdown>{previewContent || ''}</ReactMarkdown>
                          </div>
                        </DialogContent>
                      </Dialog>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        ) : (
          <Card className="border-border">
            <CardContent className="p-12 text-center">
              <Sparkles className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-medium mb-2">No detailed products available</h3>
              <p className="text-sm text-muted-foreground">Import products with detail fetching enabled first.</p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Pagination */}
      {pages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">Page {page} of {pages}</p>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
              <ChevronLeft className="w-4 h-4" />
            </Button>
            <Button variant="outline" size="sm" disabled={page >= pages} onClick={() => setPage(p => p + 1)}>
              <ChevronRight className="w-4 h-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
