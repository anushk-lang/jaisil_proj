import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../lib/api';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Badge } from '../components/ui/badge';
import { ArrowLeft, Save, Eye } from 'lucide-react';
import { toast } from 'sonner';

export default function ProjectEditor() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const isNew = projectId === 'new';

  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    title: '',
    slug: '',
    excerpt: '',
    content: '',
    featured_image: '',
    gallery_images: [],
    location: '',
    architect_designer: '',
    completion_date: '',
    sector: 'Retail',
    challenge: '',
    solution: '',
    products_used: [],
    is_featured: false,
    published: false,
  });

  useEffect(() => {
    if (!isNew) {
      loadProject();
    }
  }, [projectId]);

  const loadProject = async () => {
    try {
      const data = await api.get(`/projects/${projectId}`);
      setFormData(data);
    } catch (err) {
      toast.error('Failed to load project');
      navigate('/admin/projects');
    } finally {
      setLoading(false);
    }
  };

  const generateSlug = (title) => {
    return title
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/(^-|-$)/g, '');
  };

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (field === 'title' && isNew) {
      setFormData(prev => ({ ...prev, slug: generateSlug(value) }));
    }
  };

  const handleSave = async () => {
    if (!formData.title || !formData.slug) {
      toast.error('Title and slug are required');
      return;
    }

    try {
      setSaving(true);
      if (isNew) {
        const result = await api.post('/projects', formData);
        toast.success('Project created');
        navigate(`/admin/projects/edit/${result.project_id}`);
      } else {
        await api.put(`/projects/${projectId}`, formData);
        toast.success('Project updated');
      }
    } catch (err) {
      toast.error(`Failed to ${isNew ? 'create' : 'update'} project`);
    } finally {
      setSaving(false);
    }
  };

  const togglePublish = async () => {
    try {
      await api.post(`/projects/${projectId}/publish`);
      setFormData(prev => ({ ...prev, published: !prev.published }));
      toast.success(formData.published ? 'Project unpublished' : 'Project published');
    } catch (err) {
      toast.error('Failed to update status');
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-96">Loading...</div>;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="sm" onClick={() => navigate('/admin/projects')}>
            <ArrowLeft className="w-4 h-4 mr-2" /> Back
          </Button>
          <div>
            <h1 className="text-2xl font-display font-semibold tracking-tight">
              {isNew ? 'New Project' : 'Edit Project'}
            </h1>
            {!isNew && (
              <Badge variant={formData.published ? 'default' : 'secondary'} className="mt-1">
                {formData.published ? 'Published' : 'Draft'}
              </Badge>
            )}
          </div>
        </div>
        <div className="flex gap-2">
          {!isNew && (
            <Button variant="outline" onClick={togglePublish}>
              <Eye className="w-4 h-4 mr-2" />
              {formData.published ? 'Unpublish' : 'Publish'}
            </Button>
          )}
          <Button onClick={handleSave} disabled={saving}>
            <Save className="w-4 h-4 mr-2" />
            {saving ? 'Saving...' : 'Save'}
          </Button>
        </div>
      </div>

      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="content">Content</TabsTrigger>
          <TabsTrigger value="details">Details</TabsTrigger>
          <TabsTrigger value="media">Media</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Basic Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Title *</label>
                <Input
                  value={formData.title}
                  onChange={(e) => handleChange('title', e.target.value)}
                  placeholder="Project title"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Slug *</label>
                <Input
                  value={formData.slug}
                  onChange={(e) => handleChange('slug', e.target.value)}
                  placeholder="project-slug"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Excerpt</label>
                <Textarea
                  value={formData.excerpt}
                  onChange={(e) => handleChange('excerpt', e.target.value)}
                  placeholder="Brief description (shown in cards)"
                  rows={3}
                />
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="is_featured"
                  checked={formData.is_featured}
                  onChange={(e) => handleChange('is_featured', e.target.checked)}
                  className="rounded"
                />
                <label htmlFor="is_featured" className="text-sm font-medium cursor-pointer">
                  Featured Project (shown in carousel)
                </label>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Content Tab */}
        <TabsContent value="content" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Project Content</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Main Content</label>
                <Textarea
                  value={formData.content}
                  onChange={(e) => handleChange('content', e.target.value)}
                  placeholder="Full project description (Markdown supported)"
                  rows={8}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Challenge</label>
                <Textarea
                  value={formData.challenge}
                  onChange={(e) => handleChange('challenge', e.target.value)}
                  placeholder="What was the lighting challenge?"
                  rows={4}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Solution</label>
                <Textarea
                  value={formData.solution}
                  onChange={(e) => handleChange('solution', e.target.value)}
                  placeholder="How was it solved with Lumibright products?"
                  rows={4}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Details Tab */}
        <TabsContent value="details" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Project Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Location</label>
                  <Input
                    value={formData.location}
                    onChange={(e) => handleChange('location', e.target.value)}
                    placeholder="City, Country"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Sector</label>
                  <select
                    value={formData.sector}
                    onChange={(e) => handleChange('sector', e.target.value)}
                    className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm"
                  >
                    <option value="Retail">Retail</option>
                    <option value="Hospitality">Hospitality</option>
                    <option value="Office">Office</option>
                    <option value="Residential">Residential</option>
                    <option value="Exterior">Exterior</option>
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Architect/Designer</label>
                  <Input
                    value={formData.architect_designer}
                    onChange={(e) => handleChange('architect_designer', e.target.value)}
                    placeholder="Name of architect or designer"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Completion Date</label>
                  <Input
                    type="date"
                    value={formData.completion_date}
                    onChange={(e) => handleChange('completion_date', e.target.value)}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Media Tab */}
        <TabsContent value="media" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Project Images</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Featured Image URL</label>
                <Input
                  value={formData.featured_image}
                  onChange={(e) => handleChange('featured_image', e.target.value)}
                  placeholder="https://example.com/image.jpg"
                />
                {formData.featured_image && (
                  <img src={formData.featured_image} alt="Preview" className="mt-2 w-full max-w-md rounded" />
                )}
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Gallery Images (one URL per line)</label>
                <Textarea
                  value={formData.gallery_images?.join('\n') || ''}
                  onChange={(e) => handleChange('gallery_images', e.target.value.split('\n').filter(u => u.trim()))}
                  placeholder="https://example.com/image1.jpg\nhttps://example.com/image2.jpg"
                  rows={5}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
