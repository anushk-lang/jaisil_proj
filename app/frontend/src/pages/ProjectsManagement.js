import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../lib/api';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Plus, Search, Eye, EyeOff, Star, Edit, Trash2 } from 'lucide-react';
import { toast } from 'sonner';

export default function ProjectsManagement() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [sectorFilter, setSectorFilter] = useState('');
  const [publishedFilter, setPublishedFilter] = useState('all');

  useEffect(() => {
    loadProjects();
  }, [search, sectorFilter, publishedFilter]);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (sectorFilter) params.append('sector', sectorFilter);
      if (publishedFilter !== 'all') params.append('published', publishedFilter === 'published');
      
      const data = await api.get(`/projects?${params}`);
      setProjects(data.projects || []);
    } catch (err) {
      toast.error('Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  const togglePublish = async (projectId, currentStatus) => {
    try {
      await api.post(`/projects/${projectId}/publish`);
      toast.success(currentStatus ? 'Project unpublished' : 'Project published');
      loadProjects();
    } catch (err) {
      toast.error('Failed to update project');
    }
  };

  const deleteProject = async (projectId) => {
    if (!window.confirm('Are you sure you want to delete this project?')) return;
    try {
      await api.delete(`/projects/${projectId}`);
      toast.success('Project deleted');
      loadProjects();
    } catch (err) {
      toast.error('Failed to delete project');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-semibold tracking-tight">Projects</h1>
          <p className="text-sm text-muted-foreground mt-1">Manage case studies and inspiration content</p>
        </div>
        <Link to="/admin/projects/new">
          <Button>
            <Plus className="w-4 h-4 mr-2" /> New Project
          </Button>
        </Link>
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
                placeholder="Search projects..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <select
              value={sectorFilter}
              onChange={(e) => setSectorFilter(e.target.value)}
              className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm"
            >
              <option value="">All Sectors</option>
              <option value="Retail">Retail</option>
              <option value="Hospitality">Hospitality</option>
              <option value="Office">Office</option>
              <option value="Residential">Residential</option>
              <option value="Exterior">Exterior</option>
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

      {/* Projects Table */}
      <Card>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Project</TableHead>
              <TableHead>Location</TableHead>
              <TableHead>Sector</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="text-right">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-8 text-muted-foreground">
                  Loading projects...
                </TableCell>
              </TableRow>
            ) : projects.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-8 text-muted-foreground">
                  No projects found. Create your first project!
                </TableCell>
              </TableRow>
            ) : (
              projects.map(project => (
                <TableRow key={project.project_id}>
                  <TableCell>
                    <div className="flex items-center gap-3">
                      {project.featured_image && (
                        <img
                          src={project.featured_image}
                          alt=""
                          className="w-12 h-12 rounded object-cover"
                        />
                      )}
                      <div>
                        <div className="font-medium flex items-center gap-2">
                          {project.title}
                          {project.is_featured && <Star className="w-3 h-3 fill-amber-400 text-amber-400" />}
                        </div>
                        <div className="text-xs text-muted-foreground">{project.excerpt?.slice(0, 60)}...</div>
                      </div>
                    </div>
                  </TableCell>
                  <TableCell className="text-sm">{project.location || '-'}</TableCell>
                  <TableCell>
                    {project.sector && <Badge variant="outline">{project.sector}</Badge>}
                  </TableCell>
                  <TableCell>
                    <Badge variant={project.published ? 'default' : 'secondary'}>
                      {project.published ? 'Published' : 'Draft'}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-right">
                    <div className="flex items-center justify-end gap-2">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => togglePublish(project.project_id, project.published)}
                        title={project.published ? 'Unpublish' : 'Publish'}
                      >
                        {project.published ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </Button>
                      <Link to={`/admin/projects/edit/${project.project_id}`}>
                        <Button variant="ghost" size="sm">
                          <Edit className="w-4 h-4" />
                        </Button>
                      </Link>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => deleteProject(project.project_id)}
                      >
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
    </div>
  );
}
