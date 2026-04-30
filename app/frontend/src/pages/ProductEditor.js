import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Separator } from '../components/ui/separator';
import { Skeleton } from '../components/ui/skeleton';
import StatusPill from '../components/StatusPill';
import ReactMarkdown from 'react-markdown';
import { toast } from 'sonner';
import {
  ArrowLeft, Save, Sparkles, FileText, Settings2,
  Image as ImageIcon, Download, Loader2, RefreshCw, ExternalLink
} from 'lucide-react';

export default function ProductEditor() {
  const { productId } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [generating, setGenerating] = useState({});
  const [editForm, setEditForm] = useState({});

  useEffect(() => {
    api.get(`/products/${productId}`)
      .then(p => {
        setProduct(p);
        setEditForm({
          name: p.name || '',
          sku: p.sku || '',
          description: p.description || '',
          category: p.category || '',
          subcategory: p.subcategory || '',
          price: p.price || '',
        });
      })
      .catch(err => toast.error('Failed to load product'))
      .finally(() => setLoading(false));
  }, [productId]);

  const handleSave = async () => {
    setSaving(true);
    try {
      const updated = await api.put(`/products/${productId}`, editForm);
      setProduct(updated);
      toast.success('Product saved successfully');
    } catch (err) {
      toast.error('Failed to save: ' + err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleGenerate = async (type) => {
    setGenerating(g => ({ ...g, [type]: true }));
    try {
      const result = await api.post('/ai/generate', {
        product_id: productId,
        generation_type: type,
      });
      // Refresh product
      const updated = await api.get(`/products/${productId}`);
      setProduct(updated);
      toast.success(`${type} generated successfully!`);
    } catch (err) {
      toast.error(`Generation failed: ${err.message}`);
    } finally {
      setGenerating(g => ({ ...g, [type]: false }));
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-[400px] w-full" />
      </div>
    );
  }

  if (!product) {
    return (
      <div className="text-center py-20">
        <p className="text-muted-foreground">Product not found</p>
        <Button variant="outline" onClick={() => navigate('/products')} className="mt-4">Back to Products</Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start gap-4">
        <Button variant="ghost" size="sm" onClick={() => navigate('/products')} className="mt-1">
          <ArrowLeft className="w-4 h-4 mr-1" /> Back
        </Button>
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-display font-bold truncate">{product.name}</h1>
          <div className="flex items-center gap-3 mt-1">
            {product.sku && <span className="text-xs font-mono text-muted-foreground">SKU: {product.sku}</span>}
            {product.has_detail ? <StatusPill status="completed" /> : <StatusPill status="pending" />}
            {product.url && (
              <a href={product.url} target="_blank" rel="noreferrer" className="text-xs text-[hsl(var(--primary))] flex items-center gap-1 hover:underline">
                <ExternalLink className="w-3 h-3" /> View Original
              </a>
            )}
          </div>
        </div>
        <Button onClick={handleSave} disabled={saving} data-testid="product-save-button">
          {saving ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Save className="w-4 h-4 mr-2" />}
          Save Changes
        </Button>
      </div>

      <Tabs defaultValue="overview" data-testid="product-editor-tabs">
        <TabsList className="bg-muted/50">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="specs">Specifications</TabsTrigger>
          <TabsTrigger value="media">Media</TabsTrigger>
          <TabsTrigger value="ai">AI Outputs</TabsTrigger>
          <TabsTrigger value="downloads">Downloads</TabsTrigger>
        </TabsList>

        {/* OVERVIEW TAB */}
        <TabsContent value="overview" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <Card className="border-border">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Basic Information</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Product Name</Label>
                  <Input
                    value={editForm.name}
                    onChange={e => setEditForm(f => ({ ...f, name: e.target.value }))}
                    data-testid="product-name-input"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-2">
                    <Label>SKU</Label>
                    <Input
                      value={editForm.sku}
                      onChange={e => setEditForm(f => ({ ...f, sku: e.target.value }))}
                      className="font-mono text-sm"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Price</Label>
                    <Input
                      value={editForm.price}
                      onChange={e => setEditForm(f => ({ ...f, price: e.target.value }))}
                    />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-2">
                    <Label>Category</Label>
                    <Input
                      value={editForm.category}
                      onChange={e => setEditForm(f => ({ ...f, category: e.target.value }))}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Subcategory</Label>
                    <Input
                      value={editForm.subcategory}
                      onChange={e => setEditForm(f => ({ ...f, subcategory: e.target.value }))}
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="border-border">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Description</CardTitle>
              </CardHeader>
              <CardContent>
                <Textarea
                  value={editForm.description}
                  onChange={e => setEditForm(f => ({ ...f, description: e.target.value }))}
                  rows={12}
                  placeholder="Product description..."
                  className="resize-none"
                />
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* SPECS TAB */}
        <TabsContent value="specs" className="space-y-4 mt-4">
          <Card className="border-border">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-sm font-medium">Raw Specifications</CardTitle>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleGenerate('structured_specs')}
                  disabled={generating.structured_specs}
                >
                  {generating.structured_specs ? <Loader2 className="w-3 h-3 mr-1 animate-spin" /> : <Sparkles className="w-3 h-3 mr-1" />}
                  AI Normalize
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              {product.specs && Object.keys(product.specs).length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {Object.entries(product.specs).map(([key, value]) => (
                    <div key={key} className="flex items-center gap-2 p-2 rounded-lg bg-muted/30">
                      <span className="text-xs font-medium text-muted-foreground w-32 flex-shrink-0 truncate">{key}</span>
                      <span className="text-sm">{String(value)}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground text-center py-8">No specifications available. Run import with detail fetching.</p>
              )}
            </CardContent>
          </Card>

          {product.ai_structured_specs && (
            <Card className="border-border">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">AI-Normalized Specifications</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="text-xs font-mono bg-muted/50 p-4 rounded-lg overflow-auto max-h-96">
                  {JSON.stringify(product.ai_structured_specs, null, 2)}
                </pre>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* MEDIA TAB */}
        <TabsContent value="media" className="space-y-4 mt-4">
          <Card className="border-border">
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium">Product Images</CardTitle>
            </CardHeader>
            <CardContent>
              {product.images && product.images.length > 0 ? (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {product.images.map((img, i) => (
                    <div key={i} className="aspect-square rounded-lg border border-border overflow-hidden bg-muted">
                      <img src={img} alt={`Product ${i + 1}`} className="w-full h-full object-cover" />
                    </div>
                  ))}
                </div>
              ) : product.image_url ? (
                <div className="w-48 aspect-square rounded-lg border border-border overflow-hidden bg-muted">
                  <img src={product.image_url} alt="Product" className="w-full h-full object-cover" />
                </div>
              ) : (
                <div className="text-center py-12">
                  <ImageIcon className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-sm text-muted-foreground">No images available</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* AI OUTPUTS TAB */}
        <TabsContent value="ai" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
            {/* Description */}
            <Card className="border-border">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-medium">AI Description</CardTitle>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleGenerate('description')}
                    disabled={generating.description}
                    data-testid="ai-generate-description-button"
                  >
                    {generating.description ? <Loader2 className="w-3 h-3 mr-1 animate-spin" /> : <Sparkles className="w-3 h-3 mr-1" />}
                    {product.ai_description ? 'Regenerate' : 'Generate'}
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                {generating.description ? (
                  <div className="space-y-3">
                    <Skeleton className="h-6 w-3/4" />
                    <Skeleton className="h-4 w-full" />
                    <Skeleton className="h-4 w-full" />
                    <Skeleton className="h-4 w-2/3" />
                  </div>
                ) : product.ai_description ? (
                  <div className="ai-preview-content prose prose-sm max-w-none">
                    <ReactMarkdown>{product.ai_description}</ReactMarkdown>
                  </div>
                ) : (
                  <p className="text-sm text-muted-foreground text-center py-8">Click Generate to create an AI description</p>
                )}
              </CardContent>
            </Card>

            {/* Datasheet */}
            <Card className="border-border">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-sm font-medium">AI Datasheet</CardTitle>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleGenerate('datasheet')}
                    disabled={generating.datasheet}
                    data-testid="ai-generate-datasheet-button"
                  >
                    {generating.datasheet ? <Loader2 className="w-3 h-3 mr-1 animate-spin" /> : <FileText className="w-3 h-3 mr-1" />}
                    {product.ai_datasheet ? 'Regenerate' : 'Generate'}
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                {generating.datasheet ? (
                  <div className="space-y-3">
                    <Skeleton className="h-6 w-3/4" />
                    <Skeleton className="h-4 w-full" />
                    <Skeleton className="h-4 w-full" />
                    <Skeleton className="h-4 w-2/3" />
                    <Skeleton className="h-20 w-full" />
                  </div>
                ) : product.ai_datasheet ? (
                  <div className="ai-preview-content prose prose-sm max-w-none max-h-[500px] overflow-auto" data-testid="ai-preview-panel">
                    <ReactMarkdown>{product.ai_datasheet}</ReactMarkdown>
                  </div>
                ) : (
                  <p className="text-sm text-muted-foreground text-center py-8">Click Generate to create an AI datasheet</p>
                )}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* DOWNLOADS TAB */}
        <TabsContent value="downloads" className="space-y-4 mt-4">
          <Card className="border-border">
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium">Generated Documents</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {product.ai_datasheet && (
                  <div className="flex items-center gap-3 p-3 rounded-lg border border-border">
                    <FileText className="w-8 h-8 text-[hsl(var(--primary))]" />
                    <div className="flex-1">
                      <p className="text-sm font-medium">Technical Datasheet</p>
                      <p className="text-xs text-muted-foreground">AI-generated markdown document</p>
                    </div>
                    <Button variant="outline" size="sm" onClick={() => {
                      const blob = new Blob([product.ai_datasheet], { type: 'text/markdown' });
                      const url = URL.createObjectURL(blob);
                      const a = document.createElement('a');
                      a.href = url;
                      a.download = `${product.sku || product.product_id}_datasheet.md`;
                      a.click();
                      URL.revokeObjectURL(url);
                    }}>
                      <Download className="w-4 h-4 mr-1" /> Download
                    </Button>
                  </div>
                )}
                {product.ai_description && (
                  <div className="flex items-center gap-3 p-3 rounded-lg border border-border">
                    <FileText className="w-8 h-8 text-purple-500" />
                    <div className="flex-1">
                      <p className="text-sm font-medium">Product Description</p>
                      <p className="text-xs text-muted-foreground">AI-generated marketing copy</p>
                    </div>
                    <Button variant="outline" size="sm" onClick={() => {
                      const blob = new Blob([product.ai_description], { type: 'text/markdown' });
                      const url = URL.createObjectURL(blob);
                      const a = document.createElement('a');
                      a.href = url;
                      a.download = `${product.sku || product.product_id}_description.md`;
                      a.click();
                      URL.revokeObjectURL(url);
                    }}>
                      <Download className="w-4 h-4 mr-1" /> Download
                    </Button>
                  </div>
                )}
                {!product.ai_datasheet && !product.ai_description && (
                  <div className="text-center py-12">
                    <Download className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                    <p className="text-sm text-muted-foreground">No downloads yet. Generate AI content first.</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
