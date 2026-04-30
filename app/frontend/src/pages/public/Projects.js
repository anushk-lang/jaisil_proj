import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Card } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Skeleton } from '../../components/ui/skeleton';
import { Badge } from '../../components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Building2, MapPin, Calendar, Zap, ArrowRight, Award, Users } from 'lucide-react';
import BrandName from '../../components/BrandName';
import SEO, { generateWebPageSchema, generateBreadcrumbSchema } from '../../components/SEO';

export default function Projects() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeSector, setActiveSector] = useState('all');
  const [sectors, setSectors] = useState([]);

  useEffect(() => {
    const fetchProjects = async () => {
      try {
        const backendUrl = import.meta.env.REACT_APP_BACKEND_URL || process.env.REACT_APP_BACKEND_URL;
        
        // Fetch all projects
        const projectsRes = await fetch(`${backendUrl}/api/public/projects?limit=50`);
        const projectsData = await projectsRes.json();
        
        // Fetch sectors
        const sectorsRes = await fetch(`${backendUrl}/api/public/projects/sectors`);
        const sectorsData = await sectorsRes.json();
        
        setProjects(projectsData.projects || []);
        setSectors(sectorsData.sectors || []);
      } catch (error) {
        console.error('Failed to fetch projects:', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchProjects();
  }, []);

  const filteredProjects = activeSector === 'all' 
    ? projects 
    : projects.filter(p => p.sector.toLowerCase() === activeSector.toLowerCase());

  if (loading) {
    return (
      <div className="min-h-screen bg-background pt-[72px]">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-20">
          <Skeleton className="h-96 w-full mb-8" />
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => <Skeleton key={i} className="h-96" />)}
          </div>
        </div>
      </div>
    );
  }

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-background" data-testid="projects-page">
      <SEO
        title="Projects - Lighting Installations"
        description="Explore LUMIBRIGHT lighting projects across commercial, hospitality, retail, residential and public spaces. Real-world installations and case studies."
        type="website"
        schema={[
          generateWebPageSchema('Projects', 'Lighting project installations by LUMIBRIGHT', BASE_URL, '/projects'),
          generateBreadcrumbSchema([
            { name: 'Home', url: `${BASE_URL}/` },
            { name: 'Projects', url: `${BASE_URL}/projects` },
          ]),
        ]}
      />
      {/* Hero Section */}
      <div className="relative mt-[72px]">
        <div className="relative h-[60vh] overflow-hidden">
          <img 
            src="https://images.unsplash.com/photo-1758448721149-aa0ce8e1b2c9?w=1920&q=90" 
            alt="Lighting Projects"
            className="absolute inset-0 w-full h-full object-cover"
          />
          
          <div className="absolute inset-0 bg-gradient-to-r from-black/90 via-black/60 to-black/30" />
          
          <div className="relative h-full max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 flex flex-col justify-center">
            <p className="text-xs uppercase tracking-[0.2em] text-[hsl(var(--accent))] mb-4 font-medium">
              PROJECTS & INSTALLATIONS
            </p>
            <h1 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-6 max-w-3xl leading-tight text-white">
              <span className="thin">LIGHTING</span>{' '}
              <span className="bold">EXCELLENCE</span>
            </h1>
            <p className="text-base md:text-lg text-white/90 max-w-2xl mb-8 leading-relaxed">
              Real-world applications of <BrandName /> lighting solutions across retail, hospitality, office, and architectural projects worldwide.
            </p>
            
            <div className="flex flex-wrap gap-4">
              <Button 
                size="lg"
                onClick={() => document.getElementById('projects-grid')?.scrollIntoView({ behavior: 'smooth' })}
                className="bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90"
                data-testid="explore-projects-btn"
              >
                EXPLORE PROJECTS
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
              <Button 
                size="lg"
                variant="outline"
                onClick={() => navigate('/products')}
                className="border-white text-white hover:bg-white/10"
                data-testid="view-products-btn"
              >
                VIEW PRODUCTS
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Bar */}
      <div className="bg-gradient-to-b from-muted/30 to-background py-12 border-b border-border">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <Building2 className="w-8 h-8 mx-auto mb-3 text-[hsl(var(--accent))]" />
              <div className="text-3xl font-bold text-foreground mb-1">{projects.length}+</div>
              <div className="text-sm text-muted-foreground uppercase tracking-wider">Projects</div>
            </div>
            <div>
              <MapPin className="w-8 h-8 mx-auto mb-3 text-[hsl(var(--accent))]" />
              <div className="text-3xl font-bold text-foreground mb-1">20+</div>
              <div className="text-sm text-muted-foreground uppercase tracking-wider">Countries</div>
            </div>
            <div>
              <Award className="w-8 h-8 mx-auto mb-3 text-[hsl(var(--accent))]" />
              <div className="text-3xl font-bold text-foreground mb-1">70%</div>
              <div className="text-sm text-muted-foreground uppercase tracking-wider">Avg Energy Savings</div>
            </div>
            <div>
              <Users className="w-8 h-8 mx-auto mb-3 text-[hsl(var(--accent))]" />
              <div className="text-3xl font-bold text-foreground mb-1">50+</div>
              <div className="text-sm text-muted-foreground uppercase tracking-wider">Design Partners</div>
            </div>
          </div>
        </div>
      </div>

      {/* Sector Filters */}
      <div className="bg-background py-8 sticky top-[72px] z-10 border-b border-border backdrop-blur-sm bg-background/95">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12">
          <Tabs value={activeSector} onValueChange={setActiveSector} className="w-full">
            <TabsList className="grid grid-cols-3 md:grid-cols-6 lg:flex lg:justify-center gap-2 h-auto p-2 bg-muted/30">
              <TabsTrigger 
                value="all" 
                className="data-[state=active]:bg-[hsl(var(--accent))] data-[state=active]:text-foreground uppercase text-xs tracking-wider py-3"
                data-testid="sector-all"
              >
                ALL
              </TabsTrigger>
              {sectors.map(sector => (
                <TabsTrigger 
                  key={sector}
                  value={sector.toLowerCase()} 
                  className="data-[state=active]:bg-[hsl(var(--accent))] data-[state=active]:text-foreground uppercase text-xs tracking-wider py-3"
                  data-testid={`sector-${sector.toLowerCase().replace(/\s+/g, '-')}`}
                >
                  {sector}
                </TabsTrigger>
              ))}
            </TabsList>
          </Tabs>
        </div>
      </div>

      {/* Projects Grid */}
      <div id="projects-grid" className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-16">
        {filteredProjects.length === 0 ? (
          <div className="text-center py-20">
            <Building2 className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
            <p className="text-muted-foreground">No projects found for this sector</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredProjects.map(project => (
              <Link
                key={project.project_id}
                to={`/projects/${project.slug}`}
                className="group"
                data-testid={`project-card-${project.slug}`}
              >
                <Card className="overflow-hidden hover:shadow-2xl transition-all duration-500 border-2 hover:border-[hsl(var(--accent))]">
                  {/* Project Image */}
                  <div className="relative aspect-[4/3] overflow-hidden bg-muted">
                    <img
                      src={project.hero_image}
                      alt={project.title}
                      className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                    />
                    
                    {/* Overlay gradient */}
                    <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />
                    
                    {/* Featured badge */}
                    {project.is_featured && (
                      <Badge className="absolute top-4 left-4 bg-[hsl(var(--accent))] border-0">
                        <Award className="w-3 h-3 mr-1" />
                        FEATURED
                      </Badge>
                    )}
                    
                    {/* Location badge */}
                    <div className="absolute bottom-4 left-4 flex items-center gap-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-md px-3 py-1.5">
                      <MapPin className="w-3.5 h-3.5 text-white" />
                      <span className="text-xs text-white font-medium">{project.location}</span>
                    </div>
                  </div>
                  
                  {/* Project Content */}
                  <div className="p-6 space-y-4">
                    {/* Sector tag */}
                    <p className="text-xs uppercase tracking-[0.15em] text-[hsl(var(--accent))] font-medium">
                      {project.sector}
                    </p>
                    
                    {/* Title */}
                    <h3 className="text-xl heading-mixed group-hover:text-[hsl(var(--accent))] transition-colors">
                      {project.title.split(' ').map((word, i) => (
                        <React.Fragment key={i}>
                          {i > 0 && ' '}
                          <span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span>
                        </React.Fragment>
                      ))}
                    </h3>
                    
                    {/* Excerpt */}
                    <p className="text-sm text-muted-foreground leading-relaxed line-clamp-2">
                      {project.excerpt}
                    </p>
                    
                    {/* Meta info */}
                    <div className="flex flex-wrap items-center gap-4 pt-2 text-xs text-muted-foreground">
                      {project.year_completed && (
                        <div className="flex items-center gap-1.5">
                          <Calendar className="w-3.5 h-3.5" />
                          <span>{project.year_completed}</span>
                        </div>
                      )}
                      {project.energy_savings && (
                        <div className="flex items-center gap-1.5">
                          <Zap className="w-3.5 h-3.5 text-[hsl(var(--accent))]" />
                          <span className="font-medium">{project.energy_savings} Energy Savings</span>
                        </div>
                      )}
                    </div>
                    
                    {/* Products used badges */}
                    {project.products_used && project.products_used.length > 0 && (
                      <div className="flex flex-wrap gap-2 pt-2">
                        {project.products_used.slice(0, 3).map(product => (
                          <Badge 
                            key={product} 
                            variant="outline" 
                            className="text-xs border-[hsl(var(--accent))]/30 text-muted-foreground"
                          >
                            {product}
                          </Badge>
                        ))}
                      </div>
                    )}
                    
                    {/* Read more link */}
                    <div className="flex items-center gap-2 text-sm font-medium text-[hsl(var(--accent))] group-hover:gap-3 transition-all pt-2">
                      <span>VIEW CASE STUDY</span>
                      <ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* CTA Section */}
      <div className="bg-gradient-to-b from-muted/30 to-muted/50 py-20 border-t border-border">
        <div className="max-w-3xl mx-auto px-5 sm:px-8 lg:px-12 text-center">
          <h2 className="text-3xl md:text-4xl heading-mixed mb-6 leading-tight">
            <span className="thin">START YOUR</span><br/>
            <span className="bold">PROJECT</span>
          </h2>
          <p className="text-base text-muted-foreground mb-8 leading-relaxed">
            Let our lighting design team help you create the perfect solution for your space
          </p>
          <div className="flex flex-wrap gap-4 justify-center">
            <Button 
              size="lg"
              asChild
              className="bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90"
            >
              <a href="mailto:info@lumibright.co.uk" data-testid="contact-projects-btn">
                CONTACT US
                <ArrowRight className="w-4 h-4 ml-2" />
              </a>
            </Button>
            <Button 
              size="lg"
              variant="outline"
              onClick={() => navigate('/products/catalog')}
              data-testid="browse-catalog-btn"
            >
              BROWSE CATALOG
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
