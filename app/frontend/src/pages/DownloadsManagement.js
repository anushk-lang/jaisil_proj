import React, { useState, useEffect } from 'react';
import api from '../lib/api';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '../components/ui/dialog';
import { Plus, Search, Eye, EyeOff, Edit, Trash2, FileText } from 'lucide-react';
import { toast } from 'sonner';

export default function DownloadsManagement() {
  const [downloads, setDownloads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [publishedFilter, setPublishedFilter] = useState('all');
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingDownload, setEditingDownload] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    slug: '',
    description: '',
    file_url: '',
    file_type: 'pdf',
    category: 'Catalogue',
    tags: '',
    brand: '',
    published: false,
  });

  useEffect(() => {
    loadDownloads();
  }, [search, categoryFilter, publishedFilter]);

  const loadDownloads = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (categoryFilter) params.append('category', categoryFilter);
      if (publishedFilter !== 'all') params.append('published', publishedFilter === 'published');
      
      const data = await api.get(`/downloads?${params}`);
      setDownloads(data.downloads || []);
    } catch (err) {
      toast.error('Failed to load downloads');
    } finally {
      setLoading(false);
    }
  };

  const generateSlug = (title) => {
    return title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
  };

  const handleOpenDialog = (download = null) => {
    if (download) {
      setEditingDownload(download);
      setFormData({
        ...download,
        tags: download.tags?.join(', ') || '',
      });
    } else {
      setEditingDownload(null);
      setFormData({
        title: '',
        slug: '',
        description: '',
        file_url: '',
        file_type: 'pdf',
        category: 'Catalogue',
        tags: '',
        brand: '',
        published: false,
      });
    }
    setDialogOpen(true);
  };

  const handleSave = async () => {
    if (!formData.title || !formData.file_url) {
      toast.error('Title and file URL are required');
      return;
    }

    const payload = {
      ...formData,
      slug: formData.slug || generateSlug(formData.title),
      tags: formData.tags ? formData.tags.split(',').map(t => t.trim()) : [],
    };

    try {
      if (editingDownload) {
        await api.put(`/downloads/${editingDownload.download_id}`, payload);
        toast.success('Download updated');
      } else {
        await api.post('/downloads', payload);
        toast.success('Download created');
      }
      setDialogOpen(false);
      loadDownloads();
    } catch (err) {
      toast.error('Failed to save download');
    }
  };

  const togglePublish = async (downloadId, currentStatus) => {
    try {
      await api.put(`/downloads/${downloadId}`, { published: !currentStatus });
      toast.success(currentStatus ? 'Download unpublished' : 'Download published');
      loadDownloads();
    } catch (err) {
      toast.error('Failed to update download');
    }
  };

  const deleteDownload = async (downloadId) => {
    if (!window.confirm('Are you sure you want to delete this download?')) return;
    try {
      await api.delete(`/downloads/${downloadId}`);
      toast.success('Download deleted');
      loadDownloads();
    } catch (err) {
      toast.error('Failed to delete download');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-semibold tracking-tight">Downloads</h1>
          <p className="text-sm text-muted-foreground mt-1">Manage product catalogues, technical guides, and documents</p>
        </div>
        <Button onClick={() => handleOpenDialog()}>
          <Plus className="w-4 h-4 mr-2" /> New Download
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search downloads..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm"
            >
              <option value="">All Categories</option>
              <option value="Catalogue">Catalogue</option>
              <option value="Planning Aids">Planning Aids</option>
              <option value="Certificates">Certificates</option>
              <option value="Sustainability">Sustainability</option>
              <option value="EPD">EPD</option>
              <option value="Other">Other</option>
            </select>
            <select
              value={publishedFilter}
              onChange={(e) => setPublishedFilter(e.target.value)}
              className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm"
            >
              <option value="all">All Status</option>
              <option value="published">Published</option>
              <option value="draft">Draft</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {/* Downloads Table */}
      <Card>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Title</TableHead>
              <TableHead>Category</TableHead>
              <TableHead>File Type</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="text-right">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-8 text-muted-foreground">
                  Loading downloads...
                </TableCell>
              </TableRow>
            ) : downloads.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-8 text-muted-foreground">
                  No downloads found. Add your first document!
                </TableCell>
              </TableRow>
            ) : (
              downloads.map(download => (
                <TableRow key={download.download_id}>
                  <TableCell>
                    <div className="flex items-center gap-3">
                      <FileText className="w-8 h-8 text-muted-foreground" />
                      <div>
                        <div className="font-medium">{download.title}</div>
                        <div className="text-xs text-muted-foreground">{download.description?.slice(0, 50)}...</div>
                      </div>
                    </div>
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline">{download.category}</Badge>
                  </TableCell>
                  <TableCell className="text-sm uppercase">{download.file_type}</TableCell>
                  <TableCell>
                    <Badge variant={download.published ? 'default' : 'secondary'}>
                      {download.published ? 'Published' : 'Draft'}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-right">
                    <div className="flex items-center justify-end gap-2">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => togglePublish(download.download_id, download.published)}
                      >
                        {download.published ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => handleOpenDialog(download)}>
                        <Edit className="w-4 h-4" />
                      </Button>
                      <Button variant="ghost" size="sm" onClick={() => deleteDownload(download.download_id)}>
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </Card>

      {/* Edit/Create Dialog */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>{editingDownload ? 'Edit Download' : 'New Download'}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 mt-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Title *</label>
                <Input
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  placeholder="Document title"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Slug</label>
                <Input
                  value={formData.slug}
                  onChange={(e) => setFormData({ ...formData, slug: e.target.value })}
                  placeholder="auto-generated"
                />
              </div>
            </div>
            <div>
              <label className="text-sm font-medium mb-1.5 block">Description</label>
              <Textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                rows={2}
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Category *</label>
                <select
                  value={formData.category}
                  onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm"
                >
                  <option value="Catalogue">Catalogue</option>
                  <option value="Planning Aids">Planning Aids</option>
                  <option value="Certificates">Certificates</option>
                  <option value="Sustainability">Sustainability</option>
                  <option value="EPD">EPD</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">File Type</label>
                <Input
                  value={formData.file_type}
                  onChange={(e) => setFormData({ ...formData, file_type: e.target.value })}
                  placeholder="pdf, dwg, ies"
                />
              </div>
            </div>
            <div>
              <label className="text-sm font-medium mb-1.5 block">File URL *</label>
              <Input
                value={formData.file_url}
                onChange={(e) => setFormData({ ...formData, file_url: e.target.value })}
                placeholder="https://example.com/file.pdf"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Tags (comma-separated)</label>
                <Input
                  value={formData.tags}
                  onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                  placeholder="tag1, tag2"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Brand (optional)</label>
                <Input
                  value={formData.brand}
                  onChange={(e) => setFormData({ ...formData, brand: e.target.value })}
                  placeholder="Brand name"
                />
              </div>
            </div>
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="published"
                checked={formData.published}
                onChange={(e) => setFormData({ ...formData, published: e.target.checked })}
                className="rounded"
              />
              <label htmlFor="published" className="text-sm font-medium cursor-pointer">
                Published
              </label>
            </div>
            <div className="flex justify-end gap-2 pt-4">
              <Button variant="outline" onClick={() => setDialogOpen(false)}>Cancel</Button>
              <Button onClick={handleSave}>Save</Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
