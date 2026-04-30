import React, { useState, useEffect } from 'react';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Card, CardContent } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Skeleton } from '../../components/ui/skeleton';
import { Search, Download as DownloadIcon, FileText, File } from 'lucide-react';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function Downloads() {
  const [downloads, setDownloads] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [fileTypeFilter, setFileTypeFilter] = useState('');

  useEffect(() => {
    loadCategories();
  }, []);

  useEffect(() => {
    loadDownloads();
  }, [search, categoryFilter, fileTypeFilter]);

  const loadDownloads = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (categoryFilter) params.append('category', categoryFilter);
      if (fileTypeFilter) params.append('file_type', fileTypeFilter);
      params.append('limit', '50');
      
      const data = await api.get(`/public/downloads?${params}`);
      setDownloads(data.downloads || []);
    } catch (err) {
      console.error('Failed to load downloads:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadCategories = async () => {
    try {
      const data = await api.get('/public/downloads/categories');
      setCategories(data.categories || []);
    } catch (err) {
      console.error('Failed to load categories');
    }
  };

  const getFileIcon = (fileType) => {
    const type = fileType?.toLowerCase();
    if (type === 'pdf') return <FileText className="w-5 h-5" />;
    return <File className="w-5 h-5" />;
  };

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Downloads', url: 'https://flipbook-gallery-1.preview.emergentagent.com/downloads' }
  ]);

  return (
    <>
      <SEO 
        title="Downloads & Technical Resources | Datasheets, IES Files, Catalogs"
        description="Download LUMIBRIGHT technical documentation: product datasheets, IES/LDT photometric files, CAD drawings, installation guides, certifications, and collection catalogs. Free resources for architects and specifiers."
        keywords="lighting downloads, IES files, LDT files, product datasheets, technical documentation, CAD drawings, installation guides, lighting catalogs, photometric data"
        schema={breadcrumbSchema}
      />
      
      <div className="pt-[72px]">
      {/* Hero Section */}
      <section className="border-b border-border bg-card">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-10 md:py-16">
          <p className="font-mono text-xs uppercase tracking-[0.2em] text-muted-foreground mb-3">Downloads Library</p>
          <h1 className="font-display text-3xl sm:text-4xl lg:text-5xl font-semibold tracking-tight mb-4">
            Technical Resources
          </h1>
          <p className="text-lg text-muted-foreground leading-relaxed max-w-2xl">
            Access product catalogues, technical documentation, planning aids, sustainability reports, and certificates.
          </p>
        </div>
      </section>

      {/* Main Content */}
      <section className="py-10 md:py-16">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10">
          {/* Search & Filters */}
          <div className="flex flex-col md:flex-row gap-4 mb-8">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search downloads..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <select
              value={fileTypeFilter}
              onChange={(e) => setFileTypeFilter(e.target.value)}
              className="flex h-9 w-full md:w-40 rounded-md border border-input bg-transparent px-3 py-1 text-sm"
            >
              <option value="">All File Types</option>
              <option value="pdf">PDF</option>
              <option value="dwg">DWG</option>
              <option value="ies">IES</option>
              <option value="ldt">LDT</option>
              <option value="revit">Revit</option>
            </select>
          </div>

          {/* Category Tabs */}
          <Tabs value={categoryFilter} onValueChange={setCategoryFilter} className="space-y-6">
            <TabsList className="flex-wrap h-auto gap-2">
              <TabsTrigger value="" className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">
                All
              </TabsTrigger>
              {categories.map(cat => (
                <TabsTrigger 
                  key={cat.name} 
                  value={cat.name}
                  className="data-[state=active]:bg-primary data-[state=active]:text-primary-foreground"
                >
                  {cat.name} <span className="ml-1.5 text-xs opacity-70">({cat.count})</span>
                </TabsTrigger>
              ))}
            </TabsList>

            <TabsContent value={categoryFilter} className="mt-0">
              {/* Downloads Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {loading ? (
                  Array.from({ length: 9 }).map((_, i) => (
                    <Skeleton key={i} className="h-40 rounded-lg" />
                  ))
                ) : downloads.length === 0 ? (
                  <div className="col-span-full text-center py-20">
                    <DownloadIcon className="w-12 h-12 text-muted-foreground/30 mx-auto mb-4" />
                    <p className="text-muted-foreground">No downloads found matching your criteria.</p>
                  </div>
                ) : (
                  downloads.map(download => (
                    <a
                      key={download.download_id}
                      href={download.file_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="group"
                    >
                      <Card className="border-border product-card-hover h-full">
                        <CardContent className="p-5">
                          <div className="flex items-start gap-4">
                            <div className="w-12 h-12 rounded-lg bg-muted flex items-center justify-center text-muted-foreground flex-shrink-0">
                              {getFileIcon(download.file_type)}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center gap-2 mb-1">
                                <Badge variant="outline" className="text-[10px] uppercase font-mono">
                                  {download.file_type}
                                </Badge>
                                {download.category && (
                                  <Badge variant="secondary" className="text-[10px]">
                                    {download.category}
                                  </Badge>
                                )}
                              </div>
                              <h3 className="font-medium text-sm mb-1 line-clamp-2 group-hover:text-[hsl(var(--primary))] transition-colors">
                                {download.title}
                              </h3>
                              {download.description && (
                                <p className="text-xs text-muted-foreground line-clamp-2">
                                  {download.description}
                                </p>
                              )}
                              {download.brand && (
                                <p className="text-xs text-muted-foreground mt-2 font-mono">
                                  {download.brand}
                                </p>
                              )}
                            </div>
                            <DownloadIcon className="w-4 h-4 text-[hsl(var(--primary))] opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
                          </div>
                        </CardContent>
                      </Card>
                    </a>
                  ))
                )}
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </section>

      {/* Support Section */}
      <section className="py-10 md:py-16 bg-muted/30">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 text-center">
          <h2 className="font-display text-2xl font-semibold mb-4">Need more documentation?</h2>
          <p className="text-muted-foreground mb-6 max-w-2xl mx-auto">
            Can't find what you're looking for? Contact our technical support team for additional documentation, custom specifications, or project-specific resources.
          </p>
          <Button size="lg">Contact Support</Button>
        </div>
      </section>
    </div>
    </>
  );
}
