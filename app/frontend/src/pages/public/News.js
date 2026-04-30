import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { Input } from '../../components/ui/input';
import { Card, CardContent } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Skeleton } from '../../components/ui/skeleton';
import { Search, Calendar, ArrowRight } from 'lucide-react';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function News() {
  const [newsPosts, setNewsPosts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');

  useEffect(() => {
    loadNews();
    loadCategories();
  }, []);

  useEffect(() => {
    loadNews();
  }, [search, categoryFilter]);

  const loadNews = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (categoryFilter) params.append('category', categoryFilter);
      params.append('limit', '20');
      
      const data = await api.get(`/public/news?${params}`);
      setNewsPosts(data.news || []);
    } catch (err) {
      console.error('Failed to load news:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadCategories = async () => {
    try {
      const data = await api.get('/public/news/categories');
      setCategories(data.categories || []);
    } catch (err) {
      console.error('Failed to load categories');
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    return new Date(dateString).toLocaleDateString('en-GB', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'News', url: 'https://flipbook-gallery-1.preview.emergentagent.com/news' }
  ]);

  return (
    <>
      <SEO 
        title="News & Insights | Lighting Industry Updates"
        description="Latest news, product launches, and lighting industry insights from LUMIBRIGHT. Stay updated on LED technology innovations, new collections, and company announcements."
        keywords="lighting news, LED technology, product launches, lighting industry, commercial lighting updates, architectural lighting news"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]">
      {/* Hero Section with Background Image - Minimal Pattern */}
      <section 
        className="relative py-32 text-white text-center overflow-hidden"
        style={{
          backgroundImage: 'url(/hero-banner-3.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        {/* Dark overlay for text readability */}
        <div className="absolute inset-0 bg-black/60"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            NEWS & INSIGHTS
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em'}}>
            <span style={{fontWeight: 300}}>LATEST </span>
            <span style={{fontWeight: 700}}>UPDATES</span>
          </h1>
          <p className="text-lg text-white/90 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Product launches, industry insights, and lighting innovations from LUMIBRIGHT
          </p>
        </div>
      </section>

      {/* Main Content */}
      <section className="py-10 md:py-16">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10">
          {/* Filters */}
          <div className="flex flex-col md:flex-row gap-4 mb-8">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search news..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <div className="flex gap-2 flex-wrap">
              <button
                onClick={() => setCategoryFilter('')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  categoryFilter === '' 
                    ? 'bg-primary text-primary-foreground' 
                    : 'bg-muted hover:bg-muted/80'
                }`}
              >
                All
              </button>
              {categories.map(cat => (
                <button
                  key={cat}
                  onClick={() => setCategoryFilter(cat)}
                  className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                    categoryFilter === cat 
                      ? 'bg-primary text-primary-foreground' 
                      : 'bg-muted hover:bg-muted/80'
                  }`}
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>

          {/* News Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {loading ? (
              Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-96 rounded-xl" />
              ))
            ) : newsPosts.length === 0 ? (
              <div className="col-span-full text-center py-20">
                <p className="text-muted-foreground">No news posts found matching your criteria.</p>
              </div>
            ) : (
              newsPosts.map(post => (
                <Link key={post.post_id} to={`/news/${post.slug}`} className="group">
                  <Card className="border-border overflow-hidden product-card-hover h-full">
                    {post.featured_image && (
                      <div className="aspect-[16/9] bg-muted overflow-hidden">
                        <img
                          src={post.featured_image}
                          alt={post.title}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                        />
                      </div>
                    )}
                    <CardContent className="p-5">
                      <div className="flex items-center gap-2 mb-3">
                        {post.categories?.slice(0, 2).map(cat => (
                          <Badge key={cat} variant="outline" className="text-xs">{cat}</Badge>
                        ))}
                      </div>
                      {post.published_at && (
                        <div className="flex items-center gap-1.5 text-xs text-muted-foreground mb-2">
                          <Calendar className="w-3 h-3" />
                          <span>{formatDate(post.published_at)}</span>
                        </div>
                      )}
                      <h3 className="font-display text-lg font-semibold mb-2 line-clamp-2 group-hover:text-[hsl(var(--primary))] transition-colors">
                        {post.title}
                      </h3>
                      <p className="text-sm text-muted-foreground line-clamp-3 mb-3">{post.excerpt}</p>
                      <span className="flex items-center gap-1 text-xs font-semibold text-[hsl(var(--primary))]">
                        Read More <ArrowRight className="w-3 h-3" />
                      </span>
                    </CardContent>
                  </Card>
                </Link>
              ))
            )}
          </div>
        </div>
      </section>
    </div>
    </>
  );
}
