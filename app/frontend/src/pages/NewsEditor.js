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

export default function NewsEditor() {
  const { postId } = useParams();
  const navigate = useNavigate();
  const isNew = postId === 'new';

  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    title: '',
    slug: '',
    excerpt: '',
    content: '',
    featured_image: '',
    gallery_images: [],
    categories: '',
    tags: '',
    published: false,
  });

  useEffect(() => {
    if (!isNew) {
      loadPost();
    }
  }, [postId]);

  const loadPost = async () => {
    try {
      const data = await api.get(`/news/${postId}`);
      setFormData({
        ...data,
        categories: data.categories?.join(', ') || '',
        tags: data.tags?.join(', ') || '',
      });
    } catch (err) {
      toast.error('Failed to load post');
      navigate('/admin/news');
    } finally {
      setLoading(false);
    }
  };

  const generateSlug = (title) => {
    return title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
  };

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (field === 'title' && isNew) {
      setFormData(prev => ({ ...prev, slug: generateSlug(value) }));
    }
  };

  const handleSave = async () => {
    if (!formData.title || !formData.slug || !formData.content) {
      toast.error('Title, slug, and content are required');
      return;
    }

    const payload = {
      ...formData,
      categories: formData.categories ? formData.categories.split(',').map(c => c.trim()) : [],
      tags: formData.tags ? formData.tags.split(',').map(t => t.trim()) : [],
    };

    try {
      setSaving(true);
      if (isNew) {
        const result = await api.post('/news', payload);
        toast.success('Post created');
        navigate(`/admin/news/edit/${result.post_id}`);
      } else {
        await api.put(`/news/${postId}`, payload);
        toast.success('Post updated');
      }
    } catch (err) {
      toast.error(`Failed to ${isNew ? 'create' : 'update'} post`);
    } finally {
      setSaving(false);
    }
  };

  const togglePublish = async () => {
    try {
      await api.post(`/news/${postId}/publish`);
      setFormData(prev => ({ ...prev, published: !prev.published }));
      toast.success(formData.published ? 'Post unpublished' : 'Post published');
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
          <Button variant="ghost" size="sm" onClick={() => navigate('/admin/news')}>
            <ArrowLeft className="w-4 h-4 mr-2" /> Back
          </Button>
          <div>
            <h1 className="text-2xl font-display font-semibold tracking-tight">
              {isNew ? 'New Post' : 'Edit Post'}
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

      <Tabs defaultValue="content" className="space-y-4">
        <TabsList>
          <TabsTrigger value="content">Content</TabsTrigger>
          <TabsTrigger value="media">Media</TabsTrigger>
          <TabsTrigger value="meta">Categories & Tags</TabsTrigger>
        </TabsList>

        {/* Content Tab */}
        <TabsContent value="content" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Post Content</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Title *</label>
                <Input
                  value={formData.title}
                  onChange={(e) => handleChange('title', e.target.value)}
                  placeholder="Post title"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Slug *</label>
                <Input
                  value={formData.slug}
                  onChange={(e) => handleChange('slug', e.target.value)}
                  placeholder="post-slug"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Excerpt</label>
                <Textarea
                  value={formData.excerpt}
                  onChange={(e) => handleChange('excerpt', e.target.value)}
                  placeholder="Brief summary (shown in cards)"
                  rows={2}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Content *</label>
                <Textarea
                  value={formData.content}
                  onChange={(e) => handleChange('content', e.target.value)}
                  placeholder="Full post content (Markdown supported)"
                  rows={12}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Media Tab */}
        <TabsContent value="media" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Post Images</CardTitle>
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

        {/* Meta Tab */}
        <TabsContent value="meta" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Categories & Tags</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Categories (comma-separated)</label>
                <Input
                  value={formData.categories}
                  onChange={(e) => handleChange('categories', e.target.value)}
                  placeholder="Product Launch, Industry News, Case Study"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Tags (comma-separated)</label>
                <Input
                  value={formData.tags}
                  onChange={(e) => handleChange('tags', e.target.value)}
                  placeholder="LED, Sustainability, Innovation"
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
