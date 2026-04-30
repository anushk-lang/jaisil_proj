import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../lib/api';
import { Skeleton } from '../../components/ui/skeleton';
import { AspectRatio } from '../../components/ui/aspect-ratio';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function Applications() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadApplications();
  }, []);

  const loadApplications = async () => {
    try {
      const data = await api.get('/applications');
      setApplications(data.applications || []);
    } catch (err) {
      console.error('Failed to load applications:', err);
    } finally {
      setLoading(false);
    }
  };

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Applications', url: 'https://flipbook-gallery-1.preview.emergentagent.com/applications' }
  ]);

  // Define featured applications (the first 2 will be highlighted)
  const featuredSlugs = ['office', 'healthcare'];
  const featured = applications.filter(app => featuredSlugs.includes(app.slug));
  const secondary = applications.filter(app => !featuredSlugs.includes(app.slug));

  return (
    <>
      <SEO 
        title="Lighting Applications | Solutions for Every Space"
        description="Explore LUMIBRIGHT lighting solutions by application: Office, Retail, Hospitality, Healthcare, Education, Residential, Industrial, Landscape, Healthcare. Tailored LED systems for your project type."
        keywords="office lighting, retail lighting, hospitality lighting, healthcare lighting, commercial lighting applications, architectural lighting solutions"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="applications-page">
        {/* Hero Section with Refined Background */}
        <section 
          className="relative py-28 md:py-40 text-white overflow-hidden"
          data-testid="applications-hero"
          style={{
            backgroundImage: 'url(/hero-banner-1.png)',
            backgroundSize: 'cover',
            backgroundPosition: 'center'
          }}
        >
          {/* Refined overlay with subtle gradient wash */}
          <div className="absolute inset-0 bg-gradient-to-b from-black/70 via-black/60 to-black/80"></div>
          
          <div className="relative z-10 max-w-6xl mx-auto px-6 sm:px-8">
            {/* Kicker */}
            <p 
              className="text-xs uppercase tracking-widest text-white/60 mb-6 text-center"
              style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}
            >
              APPLICATIONS
            </p>
            
            {/* Main Heading */}
            <h1 
              className="text-5xl sm:text-6xl lg:text-7xl leading-tight uppercase mb-8 text-center"
              style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em'}}
            >
              <span style={{fontWeight: 300}}>LIGHTING FOR </span>
              <span style={{fontWeight: 700}}>EVERY SPACE</span>
            </h1>
            
            {/* Editorial Intro */}
            <p 
              className="text-base md:text-lg text-white/85 max-w-3xl mx-auto leading-relaxed text-center mb-12"
              style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.8}}
            >
              From precision workspace illumination to ambient hospitality environments, explore our curated lighting solutions designed for the unique requirements of each architectural space.
            </p>
          </div>
        </section>

        {/* Applications Showcase Grid */}
        <section className="py-20 md:py-28">
          <div className="max-w-7xl mx-auto px-6 sm:px-8 lg:px-12">
            {/* Section Header */}
            <div className="mb-16 text-center">
              <h2 
                className="text-2xl md:text-3xl uppercase mb-4"
                style={{fontFamily: 'Satoshi, system-ui', fontWeight: 600, letterSpacing: '0.01em'}}
              >
                <span className="font-light text-gray-700">Browse by </span>
                <span className="font-bold text-gray-900">Application</span>
              </h2>
              <p 
                className="text-sm text-gray-600 max-w-2xl mx-auto"
                style={{fontFamily: 'Inter, system-ui', lineHeight: 1.7}}
              >
                Each application page provides zone-based guidance, technical specifications, and curated product recommendations tailored to your project's unique lighting demands.
              </p>
            </div>

            {loading ? (
              <div className="space-y-8">
                {/* Featured skeleton */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <Skeleton className="aspect-[4/3] rounded-md" />
                  <Skeleton className="aspect-[4/3] rounded-md" />
                </div>
                {/* Secondary skeleton */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {Array.from({ length: 8 }).map((_, i) => (
                    <Skeleton key={i} className="aspect-[3/4] rounded-md" />
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-8" data-testid="applications-grid">
                {/* Featured Applications - Large Editorial Cards */}
                {featured.length > 0 && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
                    {featured.map((app) => (
                      <Link
                        key={app.application_id}
                        to={`/applications/${app.slug}`}
                        className="group h-full flex flex-col bg-black overflow-hidden rounded-md shadow-md hover:shadow-2xl transition-shadow duration-300"
                        data-testid={`application-card-${app.slug}`}
                        style={{willChange: 'transform'}}
                      >
                        {/* Fixed aspect ratio container */}
                        <AspectRatio ratio={4/3} className="relative overflow-hidden">
                          {/* Background Image with subtle parallax */}
                          <img
                            src={app.hero_image}
                            alt={`${app.name} lighting application - Professional LED solutions for ${app.name.toLowerCase()} environments`}
                            className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 ease-out group-hover:scale-110"
                            style={{transformOrigin: 'center center'}}
                            loading="lazy"
                          />
                          
                          {/* Refined gradient overlay */}
                          <div className="absolute inset-0 bg-gradient-to-t from-black/95 via-black/40 to-transparent"></div>
                          
                          {/* Application Info */}
                          <div className="absolute inset-0 flex flex-col justify-end p-10 md:p-12">
                            <div className="transform transition-transform duration-300 group-hover:translate-y-[-4px]">
                              <h3 
                                className="text-4xl md:text-5xl lg:text-6xl uppercase text-white mb-4 tracking-tight" 
                                style={{fontFamily: 'Satoshi, system-ui', fontWeight: 700, letterSpacing: '-0.01em'}}
                              >
                                {app.name}
                              </h3>
                              <p 
                                className="text-base md:text-lg text-white/90 leading-relaxed max-w-xl"
                                style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.6}}
                              >
                                {app.tagline}
                              </p>
                            </div>
                            
                            {/* Hover indicator */}
                            <div className="absolute bottom-10 right-10 md:bottom-12 md:right-12 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                              <div className="flex items-center gap-2 text-white/80 text-sm uppercase tracking-wider">
                                <span style={{fontFamily: 'Inter, system-ui', fontWeight: 500}}>Explore</span>
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                                  <path d="M5 12h14M12 5l7 7-7 7"/>
                                </svg>
                              </div>
                            </div>
                          </div>

                          {/* Hover overlay enhancement */}
                          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors duration-300"></div>
                        </AspectRatio>
                      </Link>
                    ))}
                  </div>
                )}

                {/* Secondary Applications - Refined Grid with consistent sizing */}
                {secondary.length > 0 && (
                  <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6">
                    {secondary.map((app) => (
                      <Link
                        key={app.application_id}
                        to={`/applications/${app.slug}`}
                        className="group h-full flex flex-col bg-black overflow-hidden rounded-md shadow-sm hover:shadow-xl transition-shadow duration-300"
                        data-testid={`application-card-${app.slug}`}
                        style={{willChange: 'transform'}}
                      >
                        {/* Fixed aspect ratio container */}
                        <AspectRatio ratio={3/4} className="relative overflow-hidden">
                          {/* Background Image */}
                          <img
                            src={app.hero_image}
                            alt={`${app.name} lighting application - Professional LED solutions for ${app.name.toLowerCase()} environments`}
                            className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 ease-out group-hover:scale-105"
                            loading="lazy"
                          />
                          
                          {/* Gradient overlay */}
                          <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/50 to-transparent"></div>
                          
                          {/* Application Info */}
                          <div className="absolute inset-0 flex flex-col justify-end p-6 md:p-8">
                            <div className="transform transition-transform duration-300 group-hover:translate-y-[-2px]">
                              <h3 
                                className="text-2xl md:text-3xl uppercase text-white mb-2 tracking-tight" 
                                style={{fontFamily: 'Satoshi, system-ui', fontWeight: 700, letterSpacing: '0.01em'}}
                              >
                                {app.name}
                              </h3>
                              <p 
                                className="text-xs md:text-sm text-white/80 leading-relaxed"
                                style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.5}}
                              >
                                {app.tagline}
                              </p>
                            </div>
                          </div>

                          {/* Hover overlay */}
                          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/15 transition-colors duration-300"></div>
                        </AspectRatio>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </section>
      </div>
    </>
  );
}
