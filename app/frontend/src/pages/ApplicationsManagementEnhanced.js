import React, { useState, useEffect, useRef } from 'react';
import api from '../lib/api';
import Papa from 'papaparse';
import ReactQuill from 'react-quill';
import 'react-quill/dist/quill.snow.css';
import { DndContext, closestCenter, KeyboardSensor, PointerSensor, useSensor, useSensors } from '@dnd-kit/core';
import { arrayMove, SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy, useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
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
import { Building2, Plus, Trash2, Edit, Upload, GripVertical, Search, Download, FileSpreadsheet, ImagePlus } from 'lucide-react';

function SortableRow({ app, onEdit, onDelete }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: app.slug });
  
  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  return (
    <TableRow ref={setNodeRef} style={style} data-testid={`application-row-${app.slug}`}>
      <TableCell>
        <div {...attributes} {...listeners} className="cursor-grab active:cursor-grabbing">
          <GripVertical className="w-4 h-4 text-gray-400" />
        </div>
      </TableCell>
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
            onClick={() => onEdit(app)}
            data-testid={`edit-application-${app.slug}`}
          >
            <Edit className="w-4 h-4" />
          </Button>
          <Button
            size="sm"
            variant="destructive"
            onClick={() => onDelete(app.slug)}
            data-testid={`delete-application-${app.slug}`}
          >
            <Trash2 className="w-4 h-4" />
          </Button>
        </div>
      </TableCell>
    </TableRow>
  );
}

export default function ApplicationsManagementEnhanced() {
  const [applications, setApplications] = useState([]);
  const [filteredApps, setFilteredApps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [isImportDialogOpen, setIsImportDialogOpen] = useState(false);
  const [editingApp, setEditingApp] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const imageInputRef = useRef(null);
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

  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  const quillModules = {
    toolbar: [
      [{ 'header': [1, 2, 3, false] }],
      ['bold', 'italic', 'underline', 'strike'],
      [{ 'list': 'ordered'}, { 'list': 'bullet' }],
      ['link'],
      ['clean']
    ],
  };

  const fetchApplications = async () => {
    try {
      const response = await api.get('/applications');
      const apps = response.applications || [];
      setApplications(apps);
      setFilteredApps(apps);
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

  useEffect(() => {
    if (searchQuery.trim() === '') {
      setFilteredApps(applications);
    } else {
      const query = searchQuery.toLowerCase();
      const filtered = applications.filter(app =>
        app.name.toLowerCase().includes(query) ||
        app.slug.toLowerCase().includes(query) ||
        (app.tagline && app.tagline.toLowerCase().includes(query)) ||
        (app.description && app.description.toLowerCase().includes(query))
      );
      setFilteredApps(filtered);
    }
  }, [searchQuery, applications]);

  const handleDragEnd = async (event) => {
    const { active, over } = event;
    
    if (active.id !== over.id) {
      const oldIndex = filteredApps.findIndex((app) => app.slug === active.id);
      const newIndex = filteredApps.findIndex((app) => app.slug === over.id);
      
      const newOrder = arrayMove(filteredApps, oldIndex, newIndex);
      setFilteredApps(newOrder);
      
      try {
        for (let i = 0; i < newOrder.length; i++) {
          await api.put(`/applications/${newOrder[i].slug}`, {
            ...newOrder[i],
            display_order: i + 1
          });
        }
        toast.success('Order updated successfully');
        fetchApplications();
      } catch (err) {
        toast.error('Failed to update order');
        fetchApplications();
      }
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    
    if (field === 'name' && !editingApp) {
      const slug = value.toLowerCase().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, '');
      setFormData(prev => ({ ...prev, slug }));
    }
  };

  const handleArrayInput = (field, value) => {
    const arrayValue = value.split(',').map(item => item.trim()).filter(item => item);
    setFormData(prev => ({ ...prev, [field]: arrayValue }));
  };

  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (file.size > 2 * 1024 * 1024) {
      toast.error('Image size must be less than 2MB');
      return;
    }

    const reader = new FileReader();
    reader.onloadend = () => {
      setFormData(prev => ({ ...prev, hero_image: reader.result }));
      toast.success('Image uploaded successfully');
    };
    reader.readAsDataURL(file);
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

  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    Papa.parse(file, {
      header: true,
      complete: async (results) => {
        try {
          let successCount = 0;
          for (const row of results.data) {
            if (row.name && row.slug) {
              try {
                await api.post('/applications', {
                  name: row.name,
                  slug: row.slug,
                  tagline: row.tagline || '',
                  description: row.description || '',
                  hero_image: row.hero_image || '',
                  display_order: parseInt(row.display_order) || 1,
                  key_benefits: row.key_benefits ? row.key_benefits.split('|') : [],
                  typical_requirements: row.typical_requirements ? row.typical_requirements.split('|') : []
                });
                successCount++;
              } catch (err) {
                console.error(`Failed to import ${row.name}:`, err);
              }
            }
          }
          toast.success(`Successfully imported ${successCount} applications`);
          setIsImportDialogOpen(false);
          fetchApplications();
        } catch (err) {
          toast.error('Failed to import CSV');
        }
      },
      error: (err) => {
        toast.error('Failed to parse CSV file');
      }
    });
  };

  const handleExportCSV = () => {
    const csvData = applications.map(app => ({
      name: app.name,
      slug: app.slug,
      tagline: app.tagline || '',
      description: app.description || '',
      hero_image: app.hero_image || '',
      display_order: app.display_order,
      key_benefits: (app.key_benefits || []).join('|'),
      typical_requirements: (app.typical_requirements || []).join('|'),
      product_count: app.product_count || 0
    }));

    const csv = Papa.unparse(csvData);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `applications-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
    toast.success('CSV exported successfully');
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
        <div className="flex gap-2">
          <Dialog open={isImportDialogOpen} onOpenChange={setIsImportDialogOpen}>
            <DialogTrigger asChild>
              <Button variant="outline">
                <Upload className="w-4 h-4 mr-2" />
                Import CSV
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Import Applications from CSV</DialogTitle>
              </DialogHeader>
              <div className="space-y-4 py-4">
                <p className="text-sm text-gray-600">
                  Upload a CSV file with columns: name, slug, tagline, description, hero_image, display_order, key_benefits (pipe-separated), typical_requirements (pipe-separated)
                </p>
                <Input
                  type="file"
                  accept=".csv"
                  onChange={handleFileUpload}
                  data-testid="csv-upload-input"
                />
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleExportCSV}
                  className="w-full"
                >
                  <Download className="w-4 h-4 mr-2" />
                  Download Template
                </Button>
              </div>
            </DialogContent>
          </Dialog>

          <Button variant="outline" onClick={handleExportCSV}>
            <FileSpreadsheet className="w-4 h-4 mr-2" />
            Export CSV
          </Button>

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
            <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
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
                  <Label htmlFor="description">Description (Rich Text)</Label>
                  <ReactQuill
                    theme="snow"
                    value={formData.description}
                    onChange={(value) => handleInputChange('description', value)}
                    modules={quillModules}
                    placeholder="Detailed description of this application..."
                  />
                </div>

                <div>
                  <Label htmlFor="hero_image">Hero Image</Label>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <Input
                        id="hero_image"
                        value={formData.hero_image && !formData.hero_image.startsWith('data:') ? formData.hero_image : ''}
                        onChange={(e) => handleInputChange('hero_image', e.target.value)}
                        placeholder="https://images.unsplash.com/... or upload below"
                      />
                      <div className="mt-2">
                        <input
                          ref={imageInputRef}
                          type="file"
                          accept="image/*"
                          onChange={handleImageUpload}
                          className="hidden"
                        />
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => imageInputRef.current?.click()}
                        >
                          <ImagePlus className="w-4 h-4 mr-2" />
                          Upload Image
                        </Button>
                        <span className="text-xs text-gray-500 ml-2">Max 2MB</span>
                      </div>
                    </div>
                    {formData.hero_image && (
                      <div className="w-24 h-24 border rounded overflow-hidden flex-shrink-0">
                        <img 
                          src={formData.hero_image} 
                          alt="Preview" 
                          className="w-full h-full object-cover"
                          onError={(e) => e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="96" height="96"%3E%3Crect fill="%23ddd" width="96" height="96"/%3E%3C/svg%3E'}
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
      </div>

      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <CardTitle className="flex items-center gap-2">
              <Building2 className="w-5 h-5" />
              All Applications ({filteredApps.length})
            </CardTitle>
            <div className="relative w-64">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
              <Input
                placeholder="Search applications..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
                data-testid="search-applications"
              />
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {filteredApps.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <Building2 className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>{searchQuery ? 'No applications found' : 'No applications yet. Create your first one!'}</p>
            </div>
          ) : (
            <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-12"></TableHead>
                    <TableHead>Order</TableHead>
                    <TableHead>Name</TableHead>
                    <TableHead>Slug</TableHead>
                    <TableHead>Tagline</TableHead>
                    <TableHead>Products</TableHead>
                    <TableHead className="text-right">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <SortableContext items={filteredApps.map(a => a.slug)} strategy={verticalListSortingStrategy}>
                    {filteredApps.map((app) => (
                      <SortableRow
                        key={app.slug}
                        app={app}
                        onEdit={handleEdit}
                        onDelete={handleDelete}
                      />
                    ))}
                  </SortableContext>
                </TableBody>
              </Table>
            </DndContext>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
