import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Skeleton } from '../../components/ui/skeleton';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { Building2, MapPin, Calendar, Zap, ArrowRight, Award, Users, Lightbulb } from 'lucide-react';
import BrandName from '../../components/BrandName';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function ProjectDetailPage() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchProject = async () => {
      try {
        const backendUrl = import.meta.env.REACT_APP_BACKEND_URL || process.env.REACT_APP_BACKEND_URL;
        
        const response = await fetch(`${backendUrl}/api/public/projects/${slug}`);
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        setProject(data);
      } catch (error) {
        console.error('Failed to fetch project:', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchProject();
  }, [slug]);

  if (loading) {
    return (
      <div className="min-h-screen bg-background pt-[72px]">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-20">
          <Skeleton className="h-96 w-full mb-8" />
          <Skeleton className="h-64 w-full" />
        </div>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="min-h-screen bg-background pt-[72px]" data-testid="project-not-found">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-20 text-center">
          <Building2 className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
          <h2 className="text-2xl heading-mixed mb-4">
            <span className="thin">PROJECT</span> <span className="bold">NOT FOUND</span>
          </h2>
          <p className="text-muted-foreground mb-8">This project doesn't exist or is no longer available.</p>
          <Button onClick={() => navigate('/projects')} data-testid="back-to-projects-btn">
            Back to Projects
          </Button>
        </div>
      </div>
    );
  }

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-background" data-testid="project-detail-page">
      <SEO
        title={`${project.title} - Project`}
        description={project.description || `${project.title} lighting project by LUMIBRIGHT. ${project.sector || ''} sector installation.`}
        type="article"
        schema={generateBreadcrumbSchema([
          { name: 'Home', url: `${BASE_URL}/` },
          { name: 'Projects', url: `${BASE_URL}/projects` },
          { name: project.title, url: `${BASE_URL}/projects/${slug}` },
        ])}
      />
      {/* Hero Section */}
      <div className="relative mt-[72px]">
        <div className="relative h-[70vh] overflow-hidden">
          <img 
            src={project.hero_image} 
            alt={project.title}
            className="absolute inset-0 w-full h-full object-cover"
          />
          
          <div className="absolute inset-0 bg-gradient-to-t from-black/95 via-black/50 to-black/20" />
          
          <div className="relative h-full max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 flex flex-col justify-end pb-16">
            {/* Featured badge */}
            {project.is_featured && (
              <Badge className="bg-[hsl(var(--accent))] border-0 mb-4 w-fit">
                <Award className="w-3 h-3 mr-1" />
                FEATURED PROJECT
              </Badge>
            )}
            
            <p className="text-xs uppercase tracking-[0.2em] text-[hsl(var(--accent))] mb-4 font-medium">
              {project.sector}
            </p>
            <h1 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-6 max-w-4xl leading-tight text-white">
              {project.title.split(' ').map((word, i) => (
                <React.Fragment key={i}>
                  {i > 0 && ' '}
                  <span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span>
                </React.Fragment>
              ))}
            </h1>
            
            <div className="flex flex-wrap items-center gap-4 text-white/90">
              <div className="flex items-center gap-2">
                <MapPin className="w-4 h-4" />
                <span className="text-sm">{project.location}</span>
              </div>
              {project.year_completed && (
                <>
                  <span className="text-white/40">•</span>
                  <div className="flex items-center gap-2">
                    <Calendar className="w-4 h-4" />
                    <span className="text-sm">{project.year_completed}</span>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Project Overview */}
      <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 py-16">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-12">
            {/* Excerpt */}
            <div>
              <h2 className="text-2xl heading-mixed mb-6">
                <span className="thin">PROJECT</span> <span className="bold">OVERVIEW</span>
              </h2>
              <p className="text-lg text-foreground leading-relaxed">
                {project.excerpt}
              </p>
            </div>

            <Separator />

            {/* Detailed Content */}
            <div>
              <h3 className="text-xl heading-mixed mb-6">
                <span className="thin">LIGHTING</span> <span className="bold">SOLUTION</span>
              </h3>
              <div className="prose prose-slate max-w-none">
                <p className="text-base text-muted-foreground leading-relaxed whitespace-pre-line">
                  {project.content}
                </p>
              </div>
            </div>

            {/* Gallery */}
            {project.gallery_images && project.gallery_images.length > 0 && (
              <div>
                <h3 className="text-xl heading-mixed mb-6">
                  <span className="thin">PROJECT</span> <span className="bold">GALLERY</span>
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {project.gallery_images.map((img, idx) => (
                    <Card key={idx} className="overflow-hidden">
                      <img 
                        src={img} 
                        alt={`${project.title} - Image ${idx + 1}`}
                        className="w-full h-64 object-cover hover:scale-105 transition-transform duration-700"
                      />
                    </Card>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Sidebar - Project Details */}
          <div className="space-y-6">
            {/* Key Metrics */}
            <Card className="p-6 bg-card/95 backdrop-blur-sm border-2">
              <h3 className="caption-two-word text-sm mb-6">PROJECT DETAILS</h3>
              
              <div className="space-y-5">
                {project.lighting_designer && (
                  <div>
                    <div className="text-xs uppercase tracking-wider text-muted-foreground mb-1">Lighting Designer</div>
                    <div className="text-sm font-medium">{project.lighting_designer}</div>
                  </div>
                )}
                
                {project.architect && (
                  <div>
                    <div className="text-xs uppercase tracking-wider text-muted-foreground mb-1">Architect</div>
                    <div className="text-sm font-medium">{project.architect}</div>
                  </div>
                )}
                
                {project.total_fixtures && (
                  <div>
                    <div className="text-xs uppercase tracking-wider text-muted-foreground mb-1">Total Fixtures</div>
                    <div className="text-sm font-medium">{project.total_fixtures.toLocaleString()}</div>
                  </div>
                )}
                
                {project.energy_savings && (
                  <div>
                    <div className="text-xs uppercase tracking-wider text-muted-foreground mb-1">Energy Savings</div>
                    <div className="flex items-center gap-2">
                      <Zap className="w-4 h-4 text-[hsl(var(--accent))]" />
                      <span className="text-sm font-bold text-[hsl(var(--accent))]">{project.energy_savings}</span>
                    </div>
                  </div>
                )}
              </div>
            </Card>

            {/* Products Used */}
            {project.products_used && project.products_used.length > 0 && (
              <Card className="p-6 bg-card/95 backdrop-blur-sm border-2">
                <h3 className="caption-two-word text-sm mb-4">PRODUCTS USED</h3>
                <div className="space-y-3">
                  {project.products_used.map(product => (
                    <div key={product} className="flex items-center gap-3 p-3 rounded-lg bg-muted/30 hover:bg-muted/50 transition-colors">
                      <Lightbulb className="w-5 h-5 text-[hsl(var(--accent))]" />
                      <span className="text-sm font-medium">{product}</span>
                    </div>
                  ))}
                </div>
                
                <Button 
                  size="sm"
                  variant="outline"
                  onClick={() => navigate('/products')}
                  className="w-full mt-4 border-[hsl(var(--accent))]/30 hover:border-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/10"
                  data-testid="view-collections-btn"
                >
                  VIEW COLLECTIONS
                  <ArrowRight className="w-3.5 h-3.5 ml-2" />
                </Button>
              </Card>
            )}

            {/* CTA Card */}
            <Card className="p-6 bg-gradient-to-br from-[hsl(var(--accent))]/5 to-[hsl(var(--accent))]/10 border-2 border-[hsl(var(--accent))]/20">
              <Users className="w-8 h-8 text-[hsl(var(--accent))] mb-4" />
              <h3 className="text-lg heading-mixed mb-3">
                <span className="thin">WORK</span> <span className="bold">WITH US</span>
              </h3>
              <p className="text-sm text-muted-foreground mb-4 leading-relaxed">
                Have a similar project? Our team can help you specify the perfect lighting solution.
              </p>
              <Button 
                size="sm"
                asChild
                className="w-full bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90"
              >
                <a href="mailto:info@lumibright.co.uk" data-testid="contact-designer-btn">
                  CONTACT DESIGN TEAM
                </a>
              </Button>
            </Card>
          </div>
        </div>
      </div>

      {/* Back to Projects */}
      <div className="bg-gradient-to-b from-muted/30 to-muted/50 py-12 border-t border-border">
        <div className="max-w-[1400px] mx-auto px-5 sm:px-8 lg:px-12 text-center">
          <Button 
            variant="ghost" 
            onClick={() => navigate('/projects')}
            className="text-muted-foreground hover:text-foreground"
            data-testid="back-to-all-projects-btn"
          >
            <ArrowRight className="w-4 h-4 mr-2 rotate-180" />
            Back to All Projects
          </Button>
        </div>
      </div>
    </div>
  );
}
