import React, { useState, useEffect } from 'react';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogClose } from '../components/ui/dialog';
import { Skeleton } from '../components/ui/skeleton';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import { Building2, Plus, Trash2, Edit, Image as ImageIcon } from 'lucide-react';

export default function ApplicationsManagement() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingApp, setEditingApp] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    slug: '',
    tagline: '',
    description: '',
    hero_image: '',
    display_order: 1,
    key_benefits: [],
    typical_requirements: []
  });

  const fetchApplications = async () => {
    try {
      const response = await api.get('/applications');
      setApplications(response.applications || []);
    } catch (err) {
      console.error('Failed to fetch applications:', err);
      toast.error('Failed to load applications');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
  }, []);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    
    // Auto-generate slug from name
    if (field === 'name' && !editingApp) {
      const slug = value.toLowerCase().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, '');
      setFormData(prev => ({ ...prev, slug }));
    }
  };

  const handleArrayInput = (field, value) => {
    // Convert comma-separated string to array
    const arrayValue = value.split(',').map(item => item.trim()).filter(item => item);
    setFormData(prev => ({ ...prev, [field]: arrayValue }));
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.slug) {
      toast.error('Name and slug are required');
      return;
    }

    try {
      if (editingApp) {
        await api.put(`/applications/${editingApp.slug}`, formData);
        toast.success('Application updated successfully');
      } else {
        await api.post('/applications', formData);
        toast.success('Application created successfully');
      }
      
      setIsDialogOpen(false);
      resetForm();
      fetchApplications();
    } catch (err) {
      toast.error(err.message || 'Failed to save application');
    }
  };

  const handleEdit = (app) => {
    setEditingApp(app);
    setFormData({
      name: app.name,
      slug: app.slug,
      tagline: app.tagline || '',
      description: app.description || '',
      hero_image: app.hero_image || '',
      display_order: app.display_order || 1,
      key_benefits: app.key_benefits || [],
      typical_requirements: app.typical_requirements || []
    });
    setIsDialogOpen(true);
  };

  const handleDelete = async (slug) => {
    if (!window.confirm('Are you sure you want to delete this application?')) return;
    
    try {
      await api.delete(`/applications/${slug}`);
      toast.success('Application deleted successfully');
      fetchApplications();
    } catch (err) {
      toast.error(err.message || 'Failed to delete application');
    }
  };

  const resetForm = () => {
    setEditingApp(null);
    setFormData({
      name: '',
      slug: '',
      tagline: '',
      description: '',
      hero_image: '',
      display_order: 1,
      key_benefits: [],
      typical_requirements: []
    });
  };

  if (loading) {
    return (
      <div className="p-8">
        <Skeleton className="h-12 w-64 mb-8" />
        <Skeleton className="h-[400px] w-full" />
      </div>
    );
  }

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold mb-2" data-testid="applications-title">Applications & Sectors</h1>
          <p className="text-gray-600">Manage application categories and use cases for your products</p>
        </div>
        <Dialog open={isDialogOpen} onOpenChange={(open) => {
          setIsDialogOpen(open);
          if (!open) resetForm();
        }}>
          <DialogTrigger asChild>
            <Button data-testid="add-application-btn">
              <Plus className="w-4 h-4 mr-2" />
              Add Application
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-3xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>{editingApp ? 'Edit Application' : 'Add New Application'}</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="name">Name *</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="e.g., OFFICE"
                    data-testid="application-name-input"
                  />
                </div>
                <div>
                  <Label htmlFor="slug">Slug *</Label>
                  <Input
                    id="slug"
                    value={formData.slug}
                    onChange={(e) => handleInputChange('slug', e.target.value)}
                    placeholder="e.g., office"
                    disabled={!!editingApp}
                    data-testid="application-slug-input"
                  />
                </div>
              </div>

              <div>
                <Label htmlFor="tagline">Tagline</Label>
                <Input
                  id="tagline"
                  value={formData.tagline}
                  onChange={(e) => handleInputChange('tagline', e.target.value)}
                  placeholder="Short, catchy description"
                />
              </div>

              <div>
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  value={formData.description}
                  onChange={(e) => handleInputChange('description', e.target.value)}
                  placeholder="Detailed description of this application..."
                  rows={4}
                />
              </div>

              <div>
                <Label htmlFor="hero_image">Hero Image URL</Label>
                <div className="flex gap-2">
                  <Input
                    id="hero_image"
                    value={formData.hero_image}
                    onChange={(e) => handleInputChange('hero_image', e.target.value)}
                    placeholder="https://images.unsplash.com/..."
                  />
                  {formData.hero_image && (
                    <div className="w-16 h-16 border rounded overflow-hidden flex-shrink-0">
                      <img 
                        src={formData.hero_image} 
                        alt="Preview" 
                        className="w-full h-full object-cover"
                        onError={(e) => e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="64" height="64"%3E%3Crect fill="%23ddd" width="64" height="64"/%3E%3C/svg%3E'}
                      />
                    </div>
                  )}
                </div>
              </div>

              <div>
                <Label htmlFor="display_order">Display Order</Label>
                <Input
                  id="display_order"
                  type="number"
                  value={formData.display_order}
                  onChange={(e) => handleInputChange('display_order', parseInt(e.target.value))}
                />
              </div>

              <div>
                <Label htmlFor="key_benefits">Key Benefits (comma-separated)</Label>
                <Textarea
                  id="key_benefits"
                  value={formData.key_benefits.join(', ')}
                  onChange={(e) => handleArrayInput('key_benefits', e.target.value)}
                  placeholder="e.g., Energy efficiency, Glare-free, Smart controls"
                  rows={2}
                />
              </div>

              <div>
                <Label htmlFor="typical_requirements">Typical Requirements (comma-separated)</Label>
                <Textarea
                  id="typical_requirements"
                  value={formData.typical_requirements.join(', ')}
                  onChange={(e) => handleArrayInput('typical_requirements', e.target.value)}
                  placeholder="e.g., High CRI, Uniform illumination, Dimming support"
                  rows={2}
                />
              </div>

              <div className="flex gap-2 pt-4">
                <Button onClick={handleSubmit} data-testid="save-application-btn">
                  {editingApp ? 'Update' : 'Create'} Application
                </Button>
                <DialogClose asChild>
                  <Button variant="outline">Cancel</Button>
                </DialogClose>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Building2 className="w-5 h-5" />
            All Applications ({applications.length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {applications.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <Building2 className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>No applications yet. Create your first one!</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Order</TableHead>
                  <TableHead>Name</TableHead>
                  <TableHead>Slug</TableHead>
                  <TableHead>Tagline</TableHead>
                  <TableHead>Products</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {applications.map((app) => (
                  <TableRow key={app.slug} data-testid={`application-row-${app.slug}`}>
                    <TableCell className="font-medium">{app.display_order}</TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        {app.hero_image && (
                          <div className="w-10 h-10 rounded overflow-hidden flex-shrink-0">
                            <img src={app.hero_image} alt={app.name} className="w-full h-full object-cover" />
                          </div>
                        )}
                        <span className="font-semibold">{app.name}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <code className="text-xs bg-gray-100 px-2 py-1 rounded">{app.slug}</code>
                    </TableCell>
                    <TableCell className="max-w-xs truncate text-sm text-gray-600">
                      {app.tagline}
                    </TableCell>
                    <TableCell>
                      <Badge>{app.product_count || 0} products</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleEdit(app)}
                          data-testid={`edit-application-${app.slug}`}
                        >
                          <Edit className="w-4 h-4" />
                        </Button>
                        <Button
                          size="sm"
                          variant="destructive"
                          onClick={() => handleDelete(app.slug)}
                          data-testid={`delete-application-${app.slug}`}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
