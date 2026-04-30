import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../../lib/api';
import { Skeleton } from '../../components/ui/skeleton';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';
import { getApplicationShowcase } from '../../content/applicationShowcase.config';
import { ApplicationHero } from '../../components/showcase/ApplicationHero';
import { PrinciplesGrid } from '../../components/showcase/PrinciplesGrid';
import { ZoneTabs } from '../../components/showcase/ZoneTabs';
import { TrendCards } from '../../components/showcase/TrendCards';
import { SimpleFeaturedProducts } from '../../components/showcase/SimpleFeaturedProducts';
import { ResourcesAndFAQ } from '../../components/showcase/ResourcesAndFAQ';

export default function ApplicationDetail() {
  const { applicationSlug } = useParams();
  const navigate = useNavigate();
  const [application, setApplication] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Get showcase configuration
  const showcaseConfig = getApplicationShowcase(applicationSlug);

  useEffect(() => {
    loadApplication();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [applicationSlug]);

  const loadApplication = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Fetch application details from the public API (for SEO data)
      const data = await api.get(`/public/applications/${applicationSlug}`);
      
      if (!data || !data.application) {
        setError('Application not found');
        setLoading(false);
        return;
      }

      setApplication(data.application);
    } catch (err) {
      console.error('Failed to load application:', err);
      setError('Failed to load application details');
    } finally {
      setLoading(false);
    }
  };

  const handleExploreCTA = () => {
    // Scroll to zones section
    const zonesSection = document.getElementById('zones-section');
    if (zonesSection) {
      zonesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const handleCatalogCTA = () => {
    navigate(`/products/catalog?application=${applicationSlug}`);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <div className="max-w-7xl mx-auto px-6 py-20">
          <Skeleton className="h-[70vh] w-full mb-8" />
          <Skeleton className="h-64 w-full mb-8" />
          <Skeleton className="h-96 w-full" />
        </div>
      </div>
    );
  }

  if (error || !application) {
    return (
      <div className="min-h-screen bg-white pt-[72px] flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">APPLICATION NOT FOUND</h1>
          <p className="text-gray-600 mb-6">
            {showcaseConfig 
              ? 'The application data could not be loaded.'
              : 'This application showcase is not yet available.'}
          </p>
        </div>
      </div>
    );
  }

  // If showcase config doesn't exist, show a minimal fallback
  if (!showcaseConfig) {
    return (
      <div className="min-h-screen bg-white pt-[72px]">
        <div className="max-w-5xl mx-auto px-6 py-20 text-center">
          <h1 className="text-4xl font-bold uppercase mb-4">{application.name}</h1>
          <p className="text-xl text-gray-700 mb-8">{application.tagline}</p>
          <p className="text-gray-600 mb-8">
            Showcase content for this application is coming soon.
          </p>
        </div>
      </div>
    );
  }

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Applications', url: 'https://flipbook-gallery-1.preview.emergentagent.com/applications' },
    { name: application.name, url: `https://flipbook-gallery-1.preview.emergentagent.com/applications/${application.slug}` }
  ]);

  return (
    <>
      <SEO 
        title={`${application.name} Lighting | LED Solutions for ${application.name} Spaces`}
        description={`${application.tagline || application.name + ' lighting solutions'}. Discover LUMIBRIGHT LED fixtures designed specifically for ${application.name.toLowerCase()} environments with Human-Centric Lighting, tunable white technology, and expert guidance.`}
        keywords={`${application.name} lighting, LED ${application.name.toLowerCase()} lights, ${application.name.toLowerCase()} LED fixtures, commercial lighting, architectural lighting, HCL lighting`}
        image={showcaseConfig.hero.imageUrl}
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="application-detail-page">
        {/* Hero Section */}
        <ApplicationHero 
          config={showcaseConfig}
          onExploreCTA={handleExploreCTA}
          onCatalogCTA={handleCatalogCTA}
        />

        {/* Principles Section */}
        <PrinciplesGrid principles={showcaseConfig.principles} />

        {/* Zones Section with Tabs */}
        <ZoneTabs 
          zones={showcaseConfig.zones}
          applicationSlug={applicationSlug}
        />

        {/* Simple Featured Products Section - ONE ROW */}
        <section className="py-16 bg-white border-t border-gray-200">
          <div className="max-w-7xl mx-auto px-6">
            <div className="mb-10">
              <h2 
                className="text-3xl font-semibold uppercase mb-3 text-center"
                style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
              >
                <span className="font-light">Featured </span>
                <span className="font-bold">Products</span>
              </h2>
              <p 
                className="text-sm text-gray-600 uppercase tracking-wider text-center"
                style={{ fontFamily: 'Inter, system-ui', letterSpacing: '0.15em' }}
              >
                Modern architectural lighting for {application?.name}
              </p>
            </div>
            
            <SimpleFeaturedProducts applicationSlug={applicationSlug} />
          </div>
        </section>

        {/* Trends Section */}
        <TrendCards trends={showcaseConfig.trends} />

        {/* Resources and FAQ Section */}
        <ResourcesAndFAQ 
          resources={showcaseConfig.resources}
          faqs={showcaseConfig.faqs}
          applicationSlug={applicationSlug}
        />
      </div>
    </>
  );
}
