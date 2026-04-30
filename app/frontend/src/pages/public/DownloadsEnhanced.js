import React, { useState, useEffect } from 'react';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Card, CardContent } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Skeleton } from '../../components/ui/skeleton';
import SEO, { generateWebPageSchema } from '../../components/SEO';
import { 
  Search, Download as DownloadIcon, FileText, File, 
  FileCode, Box, FileSpreadsheet, HardDrive,
  ChevronRight, Star, Grid3x3, List, Filter
} from 'lucide-react';

export default function Downloads() {
  const [downloads, setDownloads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [fileTypeFilter, setFileTypeFilter] = useState('');
  const [viewMode, setViewMode] = useState('grid'); // grid or list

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
      params.append('limit', '100');
      
      const data = await api.get(`/public/downloads?${params}`);
      setDownloads(data.downloads || []);
    } catch (err) {
      console.error('Failed to load downloads:', err);
      setDownloads([]);
    } finally {
      setLoading(false);
    }
  };

  const getFileIcon = (fileType) => {
    const type = fileType?.toLowerCase();
    if (type === 'pdf') return <FileText className="w-5 h-5" />;
    if (type === 'dwg' || type === 'dxf') return <FileCode className="w-5 h-5" />;
    if (type === 'ies' || type === 'ldt') return <FileCode className="w-5 h-5" />;
    if (type === 'rfa' || type === 'rvt') return <HardDrive className="w-5 h-5" />;
    if (type === 'xlsx' || type === 'xls') return <FileSpreadsheet className="w-5 h-5" />;
    return <File className="w-5 h-5" />;
  };

  const getFileColor = (fileType) => {
    const type = fileType?.toLowerCase();
    if (type === 'pdf') return 'bg-red-500/10 text-red-700 dark:text-red-400';
    if (type === 'dwg' || type === 'dxf') return 'bg-blue-500/10 text-blue-700 dark:text-blue-400';
    if (type === 'ies' || type === 'ldt') return 'bg-purple-500/10 text-purple-700 dark:text-purple-400';
    if (type === 'rfa' || type === 'rvt') return 'bg-orange-500/10 text-orange-700 dark:text-orange-400';
    if (type === 'xlsx') return 'bg-green-500/10 text-green-700 dark:text-green-400';
    return 'bg-muted text-muted-foreground';
  };

  // Calculate category counts
  const categories = [
    'Catalogues',
    'Data Sheets',
    'Photometric Data',
    'BIM & CAD',
    'Installation Guides',
    'Certificates',
    'Planning Tools',
    'Software',
    'Sustainability'
  ];

  const getCategoryCount = (category) => {
    if (!categoryFilter && category === 'all') return downloads.length;
    return downloads.filter(d => d.category === category).length;
  };

  const featuredDownloads = downloads.filter(d => d.is_featured);

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-white pt-[72px]" data-testid="downloads-page">
      <SEO
        title="Downloads - Technical Documentation"
        description="Access LUMIBRIGHT technical resources: data sheets, photometric data, BIM/CAD files, installation guides, certificates and planning tools."
        type="website"
        schema={generateWebPageSchema('Downloads', 'Technical documentation and resources by LUMIBRIGHT', BASE_URL, '/downloads')}
      />
      {/* Hero Section with Background Image - Minimal Pattern */}
      <section 
        className="relative py-32 text-white overflow-hidden"
        style={{
          backgroundImage: 'url(/hero-banner-2.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        {/* Dark overlay */}
        <div className="absolute inset-0 bg-black/60"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            TECHNICAL RESOURCES
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 300}}>DOWNLOADS </span>
            <span style={{fontWeight: 700}}>LIBRARY</span>
          </h1>
          <p className="text-lg text-white/90 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Product catalogues, technical documentation, photometric data, BIM files, and compliance certificates
          </p>
          
          {/* Quick stats in hero */}
          <div className="flex justify-center gap-8 mt-10">
            <div>
              <div className="text-3xl font-bold text-white">{downloads.length || '64'}</div>
              <div className="text-xs text-white/70 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>Total Files</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white">{categories.length || '9'}</div>
              <div className="text-xs text-white/70 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>Categories</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white">44</div>
              <div className="text-xs text-white/70 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>Product Families</div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <section className="py-8 md:py-12">
        <div className="max-w-[1240px] mx-auto px-4 sm:px-6 lg:px-8">
          {/* Featured Downloads Banner */}
          {!categoryFilter && !search && featuredDownloads.length > 0 && (
            <div className="mb-10" data-testid="featured-downloads">
              <div className="flex items-center gap-2 mb-4">
                <Star className="w-4 h-4 text-[hsl(var(--accent))]" />
                <h2 className="text-xl font-semibold">Featured Resources</h2>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {featuredDownloads.slice(0, 3).map(download => (
                  <a
                    key={download.download_id}
                    href={download.file_url}
                    download
                    className="group block"
                    data-testid={`featured-download-${download.download_id}`}
                  >
                    <Card className="border-border hover:border-[hsl(var(--accent))] transition-all duration-300 overflow-hidden h-full">
                      <div className="aspect-[16/9] bg-muted overflow-hidden relative">
                        {download.thumbnail && (
                          <img 
                            src={download.thumbnail} 
                            alt={download.title}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                          />
                        )}
                        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
                        <div className="absolute bottom-3 left-3">
                          <Badge className={`${getFileColor(download.file_type)} border-0`}>
                            {download.file_type?.toUpperCase()}
                          </Badge>
                        </div>
                      </div>
                      <CardContent className="p-5">
                        <div className="flex items-start justify-between gap-3">
                          <div className="flex-1 min-w-0">
                            <h3 className="font-semibold text-base mb-1 line-clamp-2 group-hover:text-[hsl(var(--accent))] transition-colors">
                              {download.title}
                            </h3>
                            <p className="text-sm text-muted-foreground line-clamp-2 mb-3">
                              {download.description}
                            </p>
                            <div className="flex items-center gap-3 text-xs text-muted-foreground">
                              {download.file_size && <span>{download.file_size}</span>}
                              {download.pages && <span>•</span>}
                              {download.pages && <span>{download.pages} pages</span>}
                            </div>
                          </div>
                          <DownloadIcon className="w-5 h-5 text-[hsl(var(--accent))] opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
                        </div>
                      </CardContent>
                    </Card>
                  </a>
                ))}
              </div>
            </div>
          )}

          {/* Search & Filters */}
          <div className="mb-8 space-y-4">
            <div className="flex flex-col sm:flex-row gap-3">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground pointer-events-none" />
                <Input
                  placeholder="Search by product name, file type, or keyword..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-9 h-11"
                  data-testid="downloads-search"
                />
              </div>
              
              <div className="flex gap-3">
                <select
                  value={fileTypeFilter}
                  onChange={(e) => setFileTypeFilter(e.target.value)}
                  className="flex h-11 w-full sm:w-44 rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring transition-all"
                  data-testid="file-type-filter"
                >
                  <option value="">All File Types</option>
                  <option value="pdf">PDF Documents</option>
                  <option value="ies">IES Files</option>
                  <option value="ldt">LDT Files</option>
                  <option value="dwg">DWG (AutoCAD)</option>
                  <option value="rfa">RFA (Revit)</option>
                  <option value="xlsx">Excel Tools</option>
                  <option value="exe">Software</option>
                </select>
                
                {/* View toggle */}
                <div className="hidden md:flex border border-input rounded-md overflow-hidden">
                  <button
                    onClick={() => setViewMode('grid')}
                    className={`px-3 py-2 transition-colors ${
                      viewMode === 'grid' 
                        ? 'bg-muted text-foreground' 
                        : 'bg-background text-muted-foreground hover:bg-muted/50'
                    }`}
                    data-testid="view-grid"
                  >
                    <Grid3x3 className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => setViewMode('list')}
                    className={`px-3 py-2 transition-colors border-l border-input ${
                      viewMode === 'list' 
                        ? 'bg-muted text-foreground' 
                        : 'bg-background text-muted-foreground hover:bg-muted/50'
                    }`}
                    data-testid="view-list"
                  >
                    <List className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
            
            {/* Active filters display */}
            {(categoryFilter || fileTypeFilter || search) && (
              <div className="flex items-center gap-2 flex-wrap">
                <Filter className="w-3.5 h-3.5 text-muted-foreground" />
                <span className="text-xs text-muted-foreground">Active filters:</span>
                {categoryFilter && (
                  <Badge variant="secondary" className="gap-1.5">
                    {categoryFilter}
                    <button onClick={() => setCategoryFilter('')} className="hover:text-foreground">×</button>
                  </Badge>
                )}
                {fileTypeFilter && (
                  <Badge variant="secondary" className="gap-1.5">
                    {fileTypeFilter.toUpperCase()}
                    <button onClick={() => setFileTypeFilter('')} className="hover:text-foreground">×</button>
                  </Badge>
                )}
                {search && (
                  <Badge variant="secondary" className="gap-1.5">
                    "{search}"
                    <button onClick={() => setSearch('')} className="hover:text-foreground">×</button>
                  </Badge>
                )}
                <button 
                  onClick={() => { setCategoryFilter(''); setFileTypeFilter(''); setSearch(''); }}
                  className="text-xs text-muted-foreground hover:text-foreground ml-1 underline"
                >
                  Clear all
                </button>
              </div>
            )}
          </div>

          {/* Category Navigation */}
          <Tabs value={categoryFilter} onValueChange={setCategoryFilter} className="space-y-6">
            <div className="overflow-x-auto -mx-4 px-4 sm:mx-0 sm:px-0">
              <TabsList className="inline-flex w-auto gap-2 bg-muted/50 p-1 h-auto flex-wrap">
                <TabsTrigger 
                  value="" 
                  className="data-[state=active]:bg-background data-[state=active]:shadow-sm px-4 py-2"
                  data-testid="category-all"
                >
                  All Resources
                  <Badge variant="outline" className="ml-2 text-xs">{downloads.length}</Badge>
                </TabsTrigger>
                {categories.map(cat => {
                  const count = downloads.filter(d => d.category === cat).length;
                  if (count === 0) return null;
                  
                  return (
                    <TabsTrigger 
                      key={cat} 
                      value={cat}
                      className="data-[state=active]:bg-background data-[state=active]:shadow-sm px-4 py-2"
                      data-testid={`category-${cat.toLowerCase().replace(/\s+/g, '-')}`}
                    >
                      {cat}
                      <Badge variant="outline" className="ml-2 text-xs">{count}</Badge>
                    </TabsTrigger>
                  );
                })}
              </TabsList>
            </div>

            <TabsContent value={categoryFilter} className="mt-0 space-y-6">
              {/* Results header */}
              {!loading && downloads.length > 0 && (
                <div className="flex items-center justify-between">
                  <p className="text-sm text-muted-foreground">
                    Showing <span className="font-medium text-foreground">{downloads.length}</span> {downloads.length === 1 ? 'file' : 'files'}
                    {categoryFilter && <span> in <span className="font-medium text-foreground">{categoryFilter}</span></span>}
                  </p>
                </div>
              )}

              {/* Downloads Grid/List */}
              {loading ? (
                <div className={viewMode === 'grid' ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4' : 'space-y-3'}>
                  {Array.from({ length: 9 }).map((_, i) => (
                    <Skeleton key={i} className={viewMode === 'grid' ? 'h-64 rounded-lg' : 'h-24 rounded-lg'} />
                  ))}
                </div>
              ) : downloads.length === 0 ? (
                <div className="text-center py-20">
                  <div className="w-16 h-16 rounded-full bg-muted/50 flex items-center justify-center mx-auto mb-4">
                    <DownloadIcon className="w-8 h-8 text-muted-foreground/30" />
                  </div>
                  <h3 className="text-lg font-medium mb-2">No downloads found</h3>
                  <p className="text-muted-foreground mb-6 max-w-md mx-auto">
                    {search || categoryFilter || fileTypeFilter 
                      ? "Try adjusting your search criteria or filters" 
                      : "Downloads will appear here once content is added"}
                  </p>
                  {(search || categoryFilter || fileTypeFilter) && (
                    <Button 
                      variant="outline" 
                      onClick={() => { setSearch(''); setCategoryFilter(''); setFileTypeFilter(''); }}
                    >
                      Clear filters
                    </Button>
                  )}
                </div>
              ) : (
                <>
                  {viewMode === 'grid' ? (
                    /* Grid View */
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5" data-testid="downloads-grid">
                      {downloads.map(download => (
                        <a
                          key={download.download_id}
                          href={download.file_url}
                          download
                          className="group block"
                          data-testid={`download-card-${download.download_id}`}
                        >
                          <Card className="border-border hover:border-[hsl(var(--accent))] hover:shadow-md transition-all duration-300 h-full">
                            <CardContent className="p-0">
                              {/* Thumbnail */}
                              {download.thumbnail && (
                                <div className="aspect-[16/10] bg-muted overflow-hidden relative">
                                  <img 
                                    src={download.thumbnail} 
                                    alt={download.title}
                                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                                  />
                                  <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent" />
                                  {download.is_featured && (
                                    <div className="absolute top-3 right-3">
                                      <Star className="w-4 h-4 text-[hsl(var(--accent))] fill-[hsl(var(--accent))]" />
                                    </div>
                                  )}
                                </div>
                              )}
                              
                              <div className="p-5">
                                {/* File type badge */}
                                <div className="flex items-center gap-2 mb-3">
                                  <div className={`w-10 h-10 rounded-lg ${getFileColor(download.file_type)} flex items-center justify-center flex-shrink-0`}>
                                    {getFileIcon(download.file_type)}
                                  </div>
                                  <div className="flex-1 min-w-0">
                                    <Badge variant="outline" className="text-[10px] uppercase font-mono">
                                      {download.file_type}
                                    </Badge>
                                    {download.product_family && (
                                      <p className="text-xs text-muted-foreground mt-0.5 font-mono">
                                        {download.product_family}
                                      </p>
                                    )}
                                  </div>
                                </div>
                                
                                {/* Title */}
                                <h3 className="font-semibold text-sm mb-2 line-clamp-2 group-hover:text-[hsl(var(--accent))] transition-colors">
                                  {download.title}
                                </h3>
                                
                                {/* Description */}
                                {download.description && (
                                  <p className="text-xs text-muted-foreground line-clamp-2 mb-3 leading-relaxed">
                                    {download.description}
                                  </p>
                                )}
                                
                                {/* Meta info */}
                                <div className="flex items-center justify-between text-xs text-muted-foreground pt-3 border-t border-border">
                                  <div className="flex items-center gap-2">
                                    {download.file_size && <span>{download.file_size}</span>}
                                    {download.pages && (
                                      <>
                                        <span>•</span>
                                        <span>{download.pages} pages</span>
                                      </>
                                    )}
                                    {download.version && (
                                      <>
                                        <span>•</span>
                                        <span>v{download.version}</span>
                                      </>
                                    )}
                                  </div>
                                  <ChevronRight className="w-3.5 h-3.5 text-[hsl(var(--accent))] opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all" />
                                </div>
                              </div>
                            </CardContent>
                          </Card>
                        </a>
                      ))}
                    </div>
                  ) : (
                    /* List View */
                    <div className="space-y-2" data-testid="downloads-list">
                      {downloads.map(download => (
                        <a
                          key={download.download_id}
                          href={download.file_url}
                          download
                          className="group block"
                          data-testid={`download-row-${download.download_id}`}
                        >
                          <Card className="border-border hover:border-[hsl(var(--accent))] hover:shadow-sm transition-all">
                            <CardContent className="p-4">
                              <div className="flex items-center gap-4">
                                {/* Icon */}
                                <div className={`w-12 h-12 rounded-lg ${getFileColor(download.file_type)} flex items-center justify-center flex-shrink-0`}>
                                  {getFileIcon(download.file_type)}
                                </div>
                                
                                {/* Content */}
                                <div className="flex-1 min-w-0">
                                  <div className="flex items-center gap-2 mb-1">
                                    <h3 className="font-semibold text-sm group-hover:text-[hsl(var(--accent))] transition-colors">
                                      {download.title}
                                    </h3>
                                    {download.is_featured && (
                                      <Star className="w-3.5 h-3.5 text-[hsl(var(--accent))] fill-[hsl(var(--accent))]" />
                                    )}
                                  </div>
                                  <p className="text-xs text-muted-foreground line-clamp-1">
                                    {download.description}
                                  </p>
                                </div>
                                
                                {/* Meta */}
                                <div className="hidden lg:flex items-center gap-4 text-xs text-muted-foreground">
                                  <Badge variant="outline" className="font-mono">
                                    {download.file_type?.toUpperCase()}
                                  </Badge>
                                  {download.file_size && <span>{download.file_size}</span>}
                                  {download.product_family && (
                                    <span className="font-mono">{download.product_family}</span>
                                  )}
                                </div>
                                
                                {/* Download icon */}
                                <DownloadIcon className="w-4 h-4 text-[hsl(var(--accent))] opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
                              </div>
                            </CardContent>
                          </Card>
                        </a>
                      ))}
                    </div>
                  )}
                </>
              )}
            </TabsContent>
          </Tabs>
        </div>
      </section>

      {/* Support Section */}
      <section className="py-12 md:py-16 border-t border-border bg-muted/20">
        <div className="max-w-[1240px] mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl mx-auto text-center">
            <h2 className="text-2xl md:text-3xl font-semibold mb-4">
              Need additional documentation?
            </h2>
            <p className="text-muted-foreground leading-relaxed mb-6">
              Can't find what you're looking for? Our technical support team can provide 
              custom specifications, project-specific calculations, or additional documentation.
            </p>
            <div className="flex flex-col sm:flex-row gap-3 justify-center">
              <Button size="lg" className="gap-2" data-testid="contact-support-btn">
                Contact Technical Support
                <ChevronRight className="w-4 h-4" />
              </Button>
              <Button size="lg" variant="outline" className="gap-2">
                <Box className="w-4 h-4" />
                Request Custom Files
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
