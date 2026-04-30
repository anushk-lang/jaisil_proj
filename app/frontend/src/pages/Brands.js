import React, { useState, useEffect } from 'react';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogClose } from '../components/ui/dialog';
import { Skeleton } from '../components/ui/skeleton';
import { toast } from 'sonner';
import { Tags, Plus, Trash2, Loader2, FolderOpen, ChevronRight, Image as ImageIcon } from 'lucide-react';

export default function Brands() {
  const [brands, setBrands] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedBrand, setSelectedBrand] = useState(null);
  const [newBrand, setNewBrand] = useState({ name: '', slug: '', description: '' });
  const [newCat, setNewCat] = useState({ name: '', slug: '', brand_slug: '' });

  const fetchData = async () => {
    try {
      const [b, c] = await Promise.all([api.get('/brands'), api.get('/categories')]);
      setBrands(b);
      setCategories(c);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);

  const handleAddBrand = async () => {
    if (!newBrand.name || !newBrand.slug) { toast.error('Name and slug required'); return; }
    try {
      await api.post('/brands', newBrand);
      toast.success('Brand created');
      setNewBrand({ name: '', slug: '', description: '' });
      fetchData();
    } catch (err) { toast.error(err.message); }
  };

  const handleDeleteBrand = async (slug) => {
    if (!window.confirm('Delete this brand?')) return;
    try {
      await api.delete(`/brands/${slug}`);
      toast.success('Brand deleted');
      if (selectedBrand === slug) setSelectedBrand(null);
      fetchData();
    } catch (err) { toast.error(err.message); }
  };

  const handleAddCategory = async () => {
    if (!newCat.name || !newCat.slug || !newCat.brand_slug) { toast.error('All fields required'); return; }
    try {
      await api.post('/categories', newCat);
      toast.success('Category created');
      setNewCat({ name: '', slug: '', brand_slug: newCat.brand_slug });
      fetchData();
    } catch (err) { toast.error(err.message); }
  };

  const handleDeleteCategory = async (slug, brandSlug) => {
    if (!window.confirm('Delete this category?')) return;
    try {
      await api.delete(`/categories/${slug}?brand_slug=${brandSlug}`);
      toast.success('Category deleted');
      fetchData();
    } catch (err) { toast.error(err.message); }
  };

  const filteredCategories = selectedBrand
    ? categories.filter(c => c.brand_slug === selectedBrand)
    : categories;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="admin-gradient-header -mx-4 md:-mx-6 -mt-4 md:-mt-6 px-4 md:px-6 pt-6 pb-8 mb-2">
        <h1 className="text-3xl font-display font-bold tracking-tight">Brands & Categories</h1>
        <p className="text-muted-foreground mt-1">Manage your product taxonomy</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Brands Panel */}
        <Card className="border-border">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg font-display">Brands ({brands.length})</CardTitle>
              <Dialog>
                <DialogTrigger asChild>
                  <Button size="sm" variant="outline" data-testid="category-create-button">
                    <Plus className="w-4 h-4 mr-1" /> Add Brand
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader><DialogTitle>Add Brand</DialogTitle></DialogHeader>
                  <div className="space-y-3 py-4">
                    <div className="space-y-2">
                      <Label>Name</Label>
                      <Input value={newBrand.name} onChange={e => setNewBrand(b => ({ ...b, name: e.target.value }))} placeholder="e.g. LUMI INDOOR" />
                    </div>
                    <div className="space-y-2">
                      <Label>Slug</Label>
                      <Input value={newBrand.slug} onChange={e => setNewBrand(b => ({ ...b, slug: e.target.value }))} placeholder="e.g. lumi-indoor" className="font-mono text-sm" />
                    </div>
                    <DialogClose asChild>
                      <Button onClick={handleAddBrand} className="w-full">Create Brand</Button>
                    </DialogClose>
                  </div>
                </DialogContent>
              </Dialog>
            </div>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-2">{Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-12 w-full" />)}</div>
            ) : brands.length > 0 ? (
              <div className="space-y-1" data-testid="taxonomy-tree">
                {brands.map(b => (
                  <div
                    key={b.slug}
                    className={`flex items-center gap-3 p-3 rounded-lg cursor-pointer transition-colors ${
                      selectedBrand === b.slug ? 'bg-[hsl(var(--accent))] border border-[hsl(var(--primary))]/20' : 'hover:bg-muted/50'
                    }`}
                    onClick={() => setSelectedBrand(selectedBrand === b.slug ? null : b.slug)}
                  >
                    <Tags className="w-5 h-5 text-[hsl(var(--primary))] flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{b.name}</p>
                      <p className="text-xs font-mono text-muted-foreground">{b.slug}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground">
                        {categories.filter(c => c.brand_slug === b.slug).length} cats
                      </span>
                      <Button
                        variant="ghost"
                        size="sm"
                        className="h-7 w-7 p-0 text-destructive"
                        onClick={(e) => { e.stopPropagation(); handleDeleteBrand(b.slug); }}
                        data-testid="category-delete-confirm-button"
                      >
                        <Trash2 className="w-3 h-3" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground text-center py-8">No brands yet. Import products or add manually.</p>
            )}
          </CardContent>
        </Card>

        {/* Categories Panel */}
        <Card className="border-border">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg font-display">
                Categories {selectedBrand ? `for ${selectedBrand}` : ''} ({filteredCategories.length})
              </CardTitle>
              {selectedBrand && (
                <Dialog>
                  <DialogTrigger asChild>
                    <Button size="sm" variant="outline">
                      <Plus className="w-4 h-4 mr-1" /> Add Category
                    </Button>
                  </DialogTrigger>
                  <DialogContent>
                    <DialogHeader><DialogTitle>Add Category</DialogTitle></DialogHeader>
                    <div className="space-y-3 py-4">
                      <div className="space-y-2">
                        <Label>Name</Label>
                        <Input value={newCat.name} onChange={e => setNewCat(c => ({ ...c, name: e.target.value }))} placeholder="e.g. TRACK LIGHT" />
                      </div>
                      <div className="space-y-2">
                        <Label>Slug</Label>
                        <Input value={newCat.slug} onChange={e => setNewCat(c => ({ ...c, slug: e.target.value }))} placeholder="e.g. track-light" className="font-mono text-sm" />
                      </div>
                      <DialogClose asChild>
                        <Button onClick={() => { setNewCat(c => ({ ...c, brand_slug: selectedBrand })); handleAddCategory(); }} className="w-full">Create Category</Button>
                      </DialogClose>
                    </div>
                  </DialogContent>
                </Dialog>
              )}
            </div>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-2">{Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-10 w-full" />)}</div>
            ) : filteredCategories.length > 0 ? (
              <div className="space-y-1">
                {filteredCategories.map(c => (
                  <div key={`${c.brand_slug}-${c.slug}`} className="flex items-center gap-3 p-2.5 rounded-lg hover:bg-muted/50 transition-colors">
                    <FolderOpen className="w-4 h-4 text-muted-foreground flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm truncate">{c.name}</p>
                      <p className="text-[10px] font-mono text-muted-foreground">{c.brand_slug}/{c.slug}</p>
                    </div>
                    {c.image_url && (
                      <div className="w-8 h-8 rounded border border-border overflow-hidden bg-muted flex-shrink-0">
                        <img src={c.image_url} alt="" className="w-full h-full object-cover" />
                      </div>
                    )}
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-7 w-7 p-0 text-destructive"
                      onClick={() => handleDeleteCategory(c.slug, c.brand_slug)}
                    >
                      <Trash2 className="w-3 h-3" />
                    </Button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <FolderOpen className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-sm text-muted-foreground">
                  {selectedBrand ? 'No categories for this brand' : 'Select a brand to view categories'}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
