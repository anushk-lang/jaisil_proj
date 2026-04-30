import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../../lib/api';
import { Button } from '../../components/ui/button';
import { Separator } from '../../components/ui/separator';
import { Skeleton } from '../../components/ui/skeleton';
import { AspectRatio } from '../../components/ui/aspect-ratio';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';
import { ArrowRight, Download, ExternalLink, CheckCircle2 } from 'lucide-react';
import { ZoneStickyNav } from '../../components/applications/ZoneStickyNav';
import { TechnicalDetailsPanel } from '../../components/applications/TechnicalDetailsPanel';
import { SpecChip } from '../../components/applications/SpecChip';
import { CredibilityBadges } from '../../components/applications/CredibilityBadges';
import { ControlsInteroperability } from '../../components/applications/ControlsInteroperability';
import { PhotometricsPerformance } from '../../components/applications/PhotometricsPerformance';
import { SustainabilityCompliance } from '../../components/applications/SustainabilityCompliance';
import { WarrantyServiceBlock } from '../../components/applications/WarrantyServiceBlock';
import { DownloadHub } from '../../components/applications/DownloadHub';
import { ProjectShowcase } from '../../components/applications/ProjectShowcase';
import { getCollectionRoute } from '../../utils/productUrl';
import { applicationConfigs } from '../../data/applicationConfigs';

export default function ApplicationDetailEnhanced() {
  const { applicationSlug } = useParams();
  const navigate = useNavigate();
  const [application, setApplication] = useState(null);
  const [featuredFamilies, setFeaturedFamilies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [productsLoading, setProductsLoading] = useState(true);
  const [activeZone, setActiveZone] = useState(null);

  const config = applicationConfigs[applicationSlug];

  useEffect(() => {
    loadApplication();
    loadFeaturedProducts();
    
    // Set up intersection observer for active zone tracking
    const observerOptions = {
      root: null,
      rootMargin: '-20% 0px -60% 0px',
      threshold: 0
    };

    const observerCallback = (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const zoneId = entry.target.id.replace('zone-', '');
          setActiveZone(zoneId);
        }
      });
    };

    const observer = new IntersectionObserver(observerCallback, observerOptions);
    
    // Observe all zone sections
    setTimeout(() => {
      if (config) {
        config.zones.forEach((zone) => {
          const element = document.getElementById(`zone-${zone.id}`);
          if (element) observer.observe(element);
        });
      }
    }, 1000);

    return () => observer.disconnect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [applicationSlug]);

  const loadApplication = async () => {
    // Application data is now in local config, no API call needed
    setLoading(false);
  };

  const loadFeaturedProducts = async () => {
    try {
      setProductsLoading(true);
      const data = await api.get(`/search/application-families/${applicationSlug}`);
      setFeaturedFamilies(data.families || []);
    } catch (err) {
      console.error('Failed to load families:', err);
    } finally {
      setProductsLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <Skeleton className="h-[80vh] w-full" />
      </div>
    );
  }

  if (!config) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <div className="max-w-5xl mx-auto px-8 py-20 text-center">
          <h1 className="text-5xl font-bold uppercase mb-4">Application Not Found</h1>
          <Button onClick={() => navigate('/applications')} size="lg">
            View All Applications
          </Button>
        </div>
      </div>
    );
  }

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Applications', url: 'https://flipbook-gallery-1.preview.emergentagent.com/applications' },
    { name: config.name, url: `https://flipbook-gallery-1.preview.emergentagent.com/applications/${applicationSlug}` }
  ]);

  return (
    <>
      <SEO 
        title={`${config.name} Lighting Solutions | LUMIBRIGHT`}
        description={config.description}
        image={config.heroImage}
        schema={breadcrumbSchema}
      />

      {/* Sticky Zone Navigation */}
      <ZoneStickyNav zones={config.zones} activeZone={activeZone} />
      
      <div className="min-h-screen bg-[hsl(var(--background))]" data-testid="application-detail-enhanced">
        
        {/* HERO SECTION - Dubai Premium with AI Image */}
        <section 
          className="relative h-[92vh] overflow-hidden pt-[72px]"
          data-testid="application-hero-section"
        >
          {/* Hero Image */}
          <div className="absolute inset-0">
            <img
              src={config.heroImage}
              alt={`${config.name} lighting showcase`}
              className="w-full h-full object-cover"
              loading="eager"
              data-testid="hero-image"
            />
          </div>

          {/* Subtle texture overlay */}
          <div 
            className="absolute inset-0 hero-noise opacity-[0.04]"
            style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='4' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E")`
            }}
          />
          
          {/* Gradient scrim for text readability */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/40 to-transparent" />

          {/* Hero Content */}
          <div className="absolute inset-0 flex flex-col justify-end">
            <div className="max-w-[1200px] mx-auto w-full px-6 sm:px-8 lg:px-10 pb-12 md:pb-16 lg:pb-20">
              
              {/* Kicker */}
              <p 
                className="text-[10px] sm:text-xs uppercase tracking-[0.15em] text-white/70 mb-3"
                style={{ fontFamily: 'Inter, system-ui', fontWeight: 500 }}
                data-testid="hero-kicker"
              >
                Application
              </p>

              {/* Title */}
              <h1 
                className="text-5xl sm:text-6xl md:text-7xl lg:text-8xl uppercase text-white mb-4 leading-[0.95]"
                style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em' }}
                data-testid="hero-title"
              >
                {config.name.split(' ').length > 1 ? (
                  <>
                    <span style={{ fontWeight: 300 }}>{config.name.split(' ').slice(0, -1).join(' ')} </span>
                    <span style={{ fontWeight: 700 }}>{config.name.split(' ').slice(-1)[0]}</span>
                  </>
                ) : (
                  <span style={{ fontWeight: 700 }}>{config.name}</span>
                )}
              </h1>

              {/* Tagline */}
              <p 
                className="text-lg sm:text-xl md:text-2xl text-white/90 mb-8 max-w-3xl italic font-light leading-relaxed"
                style={{ fontFamily: 'Inter, system-ui' }}
                data-testid="hero-tagline"
              >
                {config.tagline}
              </p>

              {/* Key Benefits Chips */}
              <div className="flex flex-wrap gap-2 mb-10" data-testid="hero-benefits">
                {config.keyBenefits.map((benefit, idx) => (
                  <SpecChip key={idx} label={benefit} variant="default" />
                ))}
              </div>

              {/* Hero CTAs */}
              <div className="flex flex-wrap gap-4">
                <Button 
                  onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
                  size="lg"
                  className="bg-white text-gray-900 hover:bg-white/90 shadow-lg"
                  data-testid="hero-view-products-btn"
                >
                  View Product Catalog
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
                <Button 
                  onClick={() => {
                    const firstZone = document.getElementById(`zone-${config.zones[0].id}`);
                    firstZone?.scrollIntoView({ behavior: 'smooth' });
                  }}
                  size="lg"
                  variant="outline"
                  className="bg-white/10 backdrop-blur-md text-white border-white/30 hover:bg-white/20"
                  data-testid="hero-explore-zones-btn"
                >
                  Explore Lighting Zones
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* ZONE SECTIONS - Image-based storytelling */}
        <div className="bg-[hsl(var(--background))]">
          {config.zones.map((zone, idx) => (
            <section 
              key={zone.id}
              id={`zone-${zone.id}`}
              className="py-16 md:py-20 lg:py-24"
              data-testid={`zone-section-${zone.id}`}
            >
              <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
                
                {/* Zone Header */}
                <div className="mb-8">
                  <p 
                    className="text-[10px] sm:text-xs uppercase tracking-[0.15em] text-[hsl(var(--muted-foreground))] mb-2"
                    style={{ fontFamily: 'Inter, system-ui', fontWeight: 500 }}
                    data-testid={`zone-kicker-${zone.id}`}
                  >
                    {zone.kicker} - {zone.title.toUpperCase()}
                  </p>
                  <h2 
                    className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl text-[hsl(var(--foreground))] mb-3"
                    style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.01em' }}
                    data-testid={`zone-title-${zone.id}`}
                  >
                    {zone.title.split(' ').length > 1 ? (
                      <>
                        <span style={{ fontWeight: 300 }}>{zone.title.split(' ').slice(0, -1).join(' ')} </span>
                        <span style={{ fontWeight: 700 }}>{zone.title.split(' ').slice(-1)[0]}</span>
                      </>
                    ) : (
                      <span style={{ fontWeight: 700 }}>{zone.title}</span>
                    )}
                  </h2>
                  <p 
                    className="text-base md:text-lg text-[hsl(var(--muted-foreground))] italic max-w-2xl"
                    style={{ fontFamily: 'Inter, system-ui', fontWeight: 300 }}
                    data-testid={`zone-intent-${zone.id}`}
                  >
                    {zone.intent}
                  </p>
                </div>

                {/* Primary Image - Large aspect ratio */}
                <div className="mb-8">
                  <AspectRatio ratio={4/3} className="overflow-hidden rounded-lg shadow-md">
                    <img
                      src={zone.primaryImage}
                      alt={`${config.name} - ${zone.title} lighting environment`}
                      className="w-full h-full object-cover"
                      loading="lazy"
                      data-testid={`zone-primary-image-${zone.id}`}
                    />
                  </AspectRatio>
                  {zone.alternateImage && (
                    <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                      <AspectRatio ratio={3/2} className="overflow-hidden rounded-lg shadow-sm">
                        <img
                          src={zone.alternateImage}
                          alt={`${config.name} - ${zone.title} alternate view`}
                          className="w-full h-full object-cover"
                          loading="lazy"
                          data-testid={`zone-alternate-image-${zone.id}`}
                        />
                      </AspectRatio>
                    </div>
                  )}
                </div>

                {/* Story Block */}
                <div className="mb-8 max-w-3xl">
                  <p 
                    className="text-sm md:text-base text-[hsl(var(--foreground))] leading-relaxed"
                    style={{ fontFamily: 'Inter, system-ui', maxWidth: '72ch' }}
                    data-testid={`zone-story-${zone.id}`}
                  >
                    {zone.story}
                  </p>
                </div>

                {/* Spec Chips Row */}
                <div className="flex flex-wrap gap-3 mb-8" data-testid={`zone-specs-${zone.id}`}>
                  {zone.specs.map((spec, specIdx) => (
                    <SpecChip 
                      key={specIdx}
                      label={`${spec.label}: ${spec.value}`}
                      variant={spec.variant}
                    />
                  ))}
                </div>

                {/* Technical Details Accordion */}
                <TechnicalDetailsPanel specs={zone.technicalDetails} />

                {/* Benefits List */}
                {zone.benefits && (
                  <div className="mt-8">
                    <ul className="flex flex-wrap gap-3">
                      {zone.benefits.map((benefit, bIdx) => (
                        <li 
                          key={bIdx}
                          className="flex items-center gap-2 text-sm text-[hsl(var(--muted-foreground))]"
                          style={{ fontFamily: 'Inter, system-ui' }}
                        >
                          <CheckCircle2 className="h-4 w-4 text-[hsl(var(--accent))]" />
                          {benefit}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* CTA to Category */}
                <div className="mt-10">
                  <Button 
                    onClick={() => navigate(`/products/catalog?application=${applicationSlug}&category=${zone.categorySlug}`)}
                    variant="outline"
                    data-testid={`zone-cta-${zone.id}`}
                  >
                    View {zone.title} Solutions
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Button>
                </div>

              </div>

              {/* Separator between zones */}
              {idx < config.zones.length - 1 && (
                <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10 mt-16 md:mt-20 lg:mt-24">
                  <Separator className="bg-[hsl(var(--border))]" />
                </div>
              )}
            </section>
          ))}
        </div>

        {/* TECHNICAL SPECIFICATIONS SECTION */}
        <section className="py-16 bg-[hsl(var(--background))]" data-testid="technical-specifications-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
            <div className="text-center mb-10">
              <h2 
                className="text-2xl md:text-3xl font-semibold mb-3"
                style={{ fontFamily: 'Satoshi, system-ui' }}
              >
                Technical Specifications & Performance
              </h2>
              <p 
                className="text-sm text-[hsl(var(--muted-foreground))] max-w-2xl mx-auto"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                Comprehensive technical data for specification professionals
              </p>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <PhotometricsPerformance />
              <ControlsInteroperability />
            </div>
          </div>
        </section>

        {/* SUSTAINABILITY & WARRANTY SECTION */}
        <section className="py-16 bg-[hsl(var(--muted))]" data-testid="sustainability-warranty-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
            <div className="text-center mb-10">
              <h2 
                className="text-2xl md:text-3xl font-semibold mb-3"
                style={{ fontFamily: 'Satoshi, system-ui' }}
              >
                Sustainability & Support
              </h2>
              <p 
                className="text-sm text-[hsl(var(--muted-foreground))] max-w-2xl mx-auto"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                Environmental compliance and comprehensive service for UAE projects
              </p>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SustainabilityCompliance />
              <WarrantyServiceBlock />
            </div>
          </div>
        </section>

        {/* CREDIBILITY & COMPLIANCE SECTION */}
        <section className="py-16 bg-[hsl(var(--muted))]" data-testid="credibility-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
            <div className="text-center mb-10">
              <h2 
                className="text-2xl md:text-3xl font-semibold mb-3"
                style={{ fontFamily: 'Satoshi, system-ui' }}
              >
                Industry Standards & Certifications
              </h2>
              <p 
                className="text-sm text-[hsl(var(--muted-foreground))] max-w-2xl mx-auto"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                LumiBright solutions align with international lighting standards and building certification programs
              </p>
            </div>
            
            <CredibilityBadges />
          </div>
        </section>

        {/* DOWNLOAD TECHNICAL DOCUMENTATION HUB */}
        <section className="py-16" data-testid="download-hub-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
            <DownloadHub 
              applicationName={config.name}
              applicationSlug={applicationSlug}
            />
          </div>
        </section>

        {/* FEATURED PROJECTS SECTION - Only for apps with project data */}
        {config.projects && config.projects.length > 0 && (
          <section className="py-20 bg-[hsl(var(--muted))]" data-testid="project-showcase-section">
            <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
              <div className="mb-12">
                <h2 
                  className="text-3xl md:text-4xl font-semibold mb-3 text-center"
                  style={{ fontFamily: 'Satoshi, system-ui' }}
                >
                  Featured{' '}
                  <span className="font-light text-[hsl(var(--muted-foreground))]">
                    Projects
                  </span>
                </h2>
                <p 
                  className="text-sm text-[hsl(var(--muted-foreground))] text-center max-w-2xl mx-auto"
                  style={{ fontFamily: 'Inter, system-ui' }}
                >
                  Real-world installations showcasing our lighting solutions in prestigious {config.name.toLowerCase()} environments
                </p>
              </div>
              <ProjectShowcase 
                projects={config.projects} 
                applicationSlug={applicationSlug}
                featuredFamilies={featuredFamilies}
              />
            </div>
          </section>
        )}

        {/* FEATURED PRODUCTS SECTION */}
        <section className="py-20 bg-[hsl(var(--muted))]" data-testid="featured-products-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10">
            <div className="mb-12">
              <h2 
                className="text-3xl md:text-4xl font-semibold mb-3 text-center"
                style={{ fontFamily: 'Satoshi, system-ui' }}
              >
                Featured Products for{' '}
                <span className="font-light text-[hsl(var(--muted-foreground))]">
                  {config.name}
                </span>
              </h2>
              <p 
                className="text-sm text-[hsl(var(--muted-foreground))] text-center max-w-2xl mx-auto"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                Curated lighting solutions engineered for {config.name.toLowerCase()} environments
              </p>
            </div>

            {productsLoading ? (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                {Array.from({ length: 6 }).map((_, i) => (
                  <Skeleton key={i} className="aspect-square rounded-md" />
                ))}
              </div>
            ) : featuredFamilies.length > 0 ? (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-10">
                {featuredFamilies.map((fam) => {
                  const route = getCollectionRoute(fam.collection);
                  const href = `/${route}/${fam.family_slug}`;
                  const BACKEND = process.env.REACT_APP_BACKEND_URL || '';
                  const imgSrc = fam.image ? (fam.image.startsWith('http') ? fam.image : `${BACKEND}${fam.image}?v2`) : '';
                  return (
                    <Link
                      key={fam.family}
                      to={href}
                      className="group h-full flex flex-col bg-[hsl(var(--card))] rounded-lg overflow-hidden border border-[hsl(var(--border))] hover:border-[hsl(var(--accent))] hover:shadow-lg transition-all duration-300"
                      data-testid={`featured-family-${fam.family_slug}`}
                    >
                      <AspectRatio ratio={1} className="bg-[#F8F8F8]">
                        {imgSrc ? (
                          <img 
                            src={imgSrc} 
                            alt={fam.family}
                            className="w-full h-full object-contain p-4 group-hover:scale-105 transition-transform duration-500"
                            loading="lazy"
                          />
                        ) : (
                          <div className="w-full h-full bg-gradient-to-br from-[hsl(var(--muted))] to-[hsl(var(--background))]" />
                        )}
                      </AspectRatio>
                      <div className="flex-1 p-3 flex flex-col gap-1">
                        <p className="text-xs font-bold uppercase tracking-wide text-[hsl(var(--foreground))]">
                          {fam.family}
                        </p>
                        <p className="text-[10px] text-[hsl(var(--muted-foreground))] leading-snug">
                          {fam.reason}
                        </p>
                        {fam.variant_count > 0 && (
                          <p className="text-[10px] text-[hsl(var(--muted-foreground))] mt-auto">
                            {fam.variant_count} variant{fam.variant_count !== 1 ? 's' : ''}
                          </p>
                        )}
                      </div>
                    </Link>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-[hsl(var(--muted-foreground))]">No products available for this application yet.</p>
              </div>
            )}

            {/* View All Products CTA */}
            <div className="text-center">
              <Button 
                onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
                variant="outline"
                size="lg"
                data-testid="view-all-products-btn"
              >
                View Complete Product Catalog
                <ExternalLink className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </div>
        </section>

        {/* FINAL CTA - Consult Request */}
        <section className="py-20 bg-gradient-to-br from-[hsl(var(--background))] to-[hsl(var(--muted))]" data-testid="final-cta-section">
          <div className="max-w-[1200px] mx-auto px-6 sm:px-8 lg:px-10 text-center">
            <h2 
              className="text-3xl md:text-4xl lg:text-5xl font-bold mb-4"
              style={{ fontFamily: 'Satoshi, system-ui' }}
            >
              Ready to Specify?
            </h2>
            <p 
              className="text-base md:text-lg text-[hsl(var(--muted-foreground))] mb-8 max-w-2xl mx-auto"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              Our lighting consultants are available to support your {config.name.toLowerCase()} project with technical guidance, photometric analysis, and specification documents.
            </p>
            <div className="flex flex-wrap gap-4 justify-center">
              <Button 
                onClick={() => navigate('/contact')}
                size="lg"
                className="bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] hover:bg-[hsl(var(--primary))]/90"
                data-testid="request-consultation-btn"
              >
                <Download className="mr-2 h-5 w-5" />
                Request Lighting Consultation
              </Button>
              <Button 
                onClick={() => navigate('/products/catalog')}
                size="lg"
                variant="outline"
                data-testid="browse-catalog-btn"
              >
                Browse Full Catalog
                <ExternalLink className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </div>
        </section>

      </div>
    </>
  );
}
