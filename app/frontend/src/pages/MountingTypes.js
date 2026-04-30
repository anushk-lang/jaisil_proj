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
import { Lightbulb, Plus, Trash2, Edit, Loader2, Package } from 'lucide-react';

export default function MountingTypes() {
  const [mountingTypes, setMountingTypes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingType, setEditingType] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    slug: '',
    category: 'indoor',
    description: '',
    display_order: 1,
    icon: 'lightbulb',
    typical_applications: []
  });

  const fetchMountingTypes = async () => {
    try {
      const response = await api.get('/mounting-types');
      setMountingTypes(response.mounting_types || []);
    } catch (err) {
      console.error('Failed to fetch mounting types:', err);
      toast.error('Failed to load mounting types');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMountingTypes();
  }, []);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    
    // Auto-generate slug from name
    if (field === 'name' && !editingType) {
      const slug = value.toLowerCase().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, '');
      setFormData(prev => ({ ...prev, slug }));
    }
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.slug) {
      toast.error('Name and slug are required');
      return;
    }

    try {
      if (editingType) {
        await api.put(`/mounting-types/${editingType.slug}`, formData);
        toast.success('Mounting type updated successfully');
      } else {
        await api.post('/mounting-types', formData);
        toast.success('Mounting type created successfully');
      }
      
      setIsDialogOpen(false);
      resetForm();
      fetchMountingTypes();
    } catch (err) {
      toast.error(err.message || 'Failed to save mounting type');
    }
  };

  const handleEdit = (type) => {
    setEditingType(type);
    setFormData({
      name: type.name,
      slug: type.slug,
      category: type.category || 'indoor',
      description: type.description || '',
      display_order: type.display_order || 1,
      icon: type.icon || 'lightbulb',
      typical_applications: type.typical_applications || []
    });
    setIsDialogOpen(true);
  };

  const handleDelete = async (slug) => {
    if (!window.confirm('Are you sure you want to delete this mounting type?')) return;
    
    try {
      await api.delete(`/mounting-types/${slug}`);
      toast.success('Mounting type deleted successfully');
      fetchMountingTypes();
    } catch (err) {
      toast.error(err.message || 'Failed to delete mounting type');
    }
  };

  const resetForm = () => {
    setEditingType(null);
    setFormData({
      name: '',
      slug: '',
      category: 'indoor',
      description: '',
      display_order: 1,
      icon: 'lightbulb',
      typical_applications: []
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
          <h1 className="text-3xl font-bold mb-2" data-testid="mounting-types-title">Mounting Types</h1>
          <p className="text-gray-600">Manage installation methods for your lighting products</p>
        </div>
        <Dialog open={isDialogOpen} onOpenChange={(open) => {
          setIsDialogOpen(open);
          if (!open) resetForm();
        }}>
          <DialogTrigger asChild>
            <Button data-testid="add-mounting-type-btn">
              <Plus className="w-4 h-4 mr-2" />
              Add Mounting Type
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>{editingType ? 'Edit Mounting Type' : 'Add New Mounting Type'}</DialogTitle>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="name">Name *</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="e.g., Track Spot"
                    data-testid="mounting-type-name-input"
                  />
                </div>
                <div>
                  <Label htmlFor="slug">Slug *</Label>
                  <Input
                    id="slug"
                    value={formData.slug}
                    onChange={(e) => handleInputChange('slug', e.target.value)}
                    placeholder="e.g., track-spot"
                    disabled={!!editingType}
                    data-testid="mounting-type-slug-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="category">Category</Label>
                  <select
                    id="category"
                    value={formData.category}
                    onChange={(e) => handleInputChange('category', e.target.value)}
                    className="w-full px-3 py-2 border rounded-md"
                  >
                    <option value="indoor">Indoor</option>
                    <option value="outdoor">Outdoor</option>
                    <option value="specialized">Specialized</option>
                  </select>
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
              </div>

              <div>
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  value={formData.description}
                  onChange={(e) => handleInputChange('description', e.target.value)}
                  placeholder="Brief description of this mounting type..."
                  rows={3}
                />
              </div>

              <div>
                <Label htmlFor="icon">Icon Name</Label>
                <Input
                  id="icon"
                  value={formData.icon}
                  onChange={(e) => handleInputChange('icon', e.target.value)}
                  placeholder="lucide-react icon name"
                />
              </div>

              <div className="flex gap-2 pt-4">
                <Button onClick={handleSubmit} data-testid="save-mounting-type-btn">
                  {editingType ? 'Update' : 'Create'} Mounting Type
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
            <Package className="w-5 h-5" />
            All Mounting Types ({mountingTypes.length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {mountingTypes.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <Lightbulb className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>No mounting types yet. Create your first one!</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Order</TableHead>
                  <TableHead>Name</TableHead>
                  <TableHead>Slug</TableHead>
                  <TableHead>Category</TableHead>
                  <TableHead>Products</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mountingTypes.map((type) => (
                  <TableRow key={type.slug} data-testid={`mounting-type-row-${type.slug}`}>
                    <TableCell className="font-medium">{type.display_order}</TableCell>
                    <TableCell className="font-semibold">{type.name}</TableCell>
                    <TableCell>
                      <code className="text-xs bg-gray-100 px-2 py-1 rounded">{type.slug}</code>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">{type.category}</Badge>
                    </TableCell>
                    <TableCell>
                      <Badge>{type.product_count || 0} products</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleEdit(type)}
                          data-testid={`edit-mounting-type-${type.slug}`}
                        >
                          <Edit className="w-4 h-4" />
                        </Button>
                        <Button
                          size="sm"
                          variant="destructive"
                          onClick={() => handleDelete(type.slug)}
                          data-testid={`delete-mounting-type-${type.slug}`}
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
