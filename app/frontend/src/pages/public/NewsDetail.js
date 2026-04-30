import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { ChevronRight, Calendar, Download, ArrowRight } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import SEO, { generateArticleSchema, generateBreadcrumbSchema } from '../../components/SEO';

export default function NewsDetail() {
  const { slug } = useParams();
  const [post, setPost] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPost();
  }, [slug]);

  const loadPost = async () => {
    try {
      const data = await api.get(`/public/news/${slug}`);
      setPost(data);
    } catch (err) {
      console.error('Failed to load post');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    return new Date(dateString).toLocaleDateString('en-GB', {
      day: 'numeric',
      month: 'long',
      year: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="pt-[72px] flex items-center justify-center h-96">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!post) {
    return (
      <div className="pt-[72px] flex items-center justify-center h-96">
        <div className="text-center">
          <h2 className="text-2xl font-display mb-2">Post not found</h2>
          <Link to="/news"><Button variant="outline">Back to News</Button></Link>
        </div>
      </div>
    );
  }

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="pt-[72px]">
      <SEO
        title={post.title}
        description={post.excerpt || post.summary || `${post.title} - LUMIBRIGHT news and updates`}
        type="article"
        schema={[
          generateArticleSchema(post, BASE_URL),
          generateBreadcrumbSchema([
            { name: 'Home', url: `${BASE_URL}/` },
            { name: 'News', url: `${BASE_URL}/news` },
            { name: post.title, url: `${BASE_URL}/news/${slug}` },
          ]),
        ]}
      />
      {/* Breadcrumb */}
      <div className="border-b border-border bg-card">
        <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-3">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Link to="/" className="hover:text-foreground">Home</Link>
            <ChevronRight className="w-3 h-3" />
            <Link to="/news" className="hover:text-foreground">News</Link>
            <ChevronRight className="w-3 h-3" />
            <span className="text-foreground">{post.title}</span>
          </div>
        </div>
      </div>

      {/* Featured Image */}
      {post.featured_image && (
        <div className="bg-muted">
          <div className="max-w-[1400px] mx-auto">
            <div className="aspect-[21/9] overflow-hidden">
              <img
                src={post.featured_image}
                alt={post.title}
                className="w-full h-full object-cover"
              />
            </div>
          </div>
        </div>
      )}

      {/* Content */}
      <div className="max-w-[1200px] mx-auto px-4 md:px-8 lg:px-10 py-10 md:py-16">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-10">
          {/* Main Content */}
          <article className="lg:col-span-2 space-y-6">
            {/* Header */}
            <div>
              <div className="flex items-center gap-2 mb-3">
                {post.categories?.map(cat => (
                  <Badge key={cat} variant="outline">{cat}</Badge>
                ))}
              </div>
              {post.published_at && (
                <div className="flex items-center gap-1.5 text-sm text-muted-foreground mb-3">
                  <Calendar className="w-4 h-4" />
                  <span>{formatDate(post.published_at)}</span>
                </div>
              )}
              <h1 className="font-display text-3xl sm:text-4xl font-semibold tracking-tight mb-4">
                {post.title}
              </h1>
              {post.excerpt && (
                <p className="text-lg text-muted-foreground leading-relaxed">{post.excerpt}</p>
              )}
            </div>

            <Separator />

            {/* Content */}
            <div className="prose prose-sm max-w-none">
              <ReactMarkdown>{post.content}</ReactMarkdown>
            </div>

            {/* Gallery */}
            {post.gallery_images && post.gallery_images.length > 0 && (
              <div className="grid grid-cols-2 gap-4 mt-8">
                {post.gallery_images.map((img, i) => (
                  <div key={i} className="aspect-[4/3] bg-muted rounded-lg overflow-hidden">
                    <img src={img} alt={`Gallery ${i + 1}`} className="w-full h-full object-cover" />
                  </div>
                ))}
              </div>
            )}

            {/* Tags */}
            {post.tags && post.tags.length > 0 && (
              <div className="pt-6">
                <p className="text-xs text-muted-foreground mb-2">Tags:</p>
                <div className="flex flex-wrap gap-2">
                  {post.tags.map(tag => (
                    <Badge key={tag} variant="secondary" className="text-xs">{tag}</Badge>
                  ))}
                </div>
              </div>
            )}
          </article>

          {/* Sidebar */}
          <aside className="space-y-6">
            {/* Attachments */}
            {post.attachments && post.attachments.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Downloads</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {post.attachments.map((attachment, i) => (
                      <a
                        key={i}
                        href={attachment.file_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center justify-between p-2 rounded hover:bg-muted transition-colors"
                      >
                        <div className="flex items-center gap-2 flex-1 min-w-0">
                          <Download className="w-4 h-4 text-muted-foreground flex-shrink-0" />
                          <span className="text-sm truncate">{attachment.title}</span>
                        </div>
                        <Badge variant="outline" className="text-[10px] uppercase ml-2">
                          {attachment.file_type}
                        </Badge>
                      </a>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Related Products */}
            {post.related_products && post.related_products.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Related Products</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {post.related_products.map((product, i) => (
                      <Link key={i} to={`/product/${product.product_id}`}>
                        <div className="flex items-center justify-between p-2 rounded hover:bg-muted transition-colors">
                          <span className="text-sm font-medium">{product.name}</span>
                          <ArrowRight className="w-3 h-3 text-muted-foreground" />
                        </div>
                      </Link>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* CTA */}
            <Card className="bg-[hsl(var(--accent))]">
              <CardContent className="p-6">
                <h3 className="font-display text-lg font-semibold mb-2">Stay updated</h3>
                <p className="text-sm text-muted-foreground mb-4">Get the latest news, product launches, and lighting insights.</p>
                <Link to="/news">
                  <Button variant="outline" className="w-full">View All News</Button>
                </Link>
              </CardContent>
            </Card>
          </aside>
        </div>
      </div>
    </div>
  );
}
