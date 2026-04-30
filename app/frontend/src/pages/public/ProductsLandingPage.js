import React, { useState, useEffect, lazy, Suspense } from 'react';
import { Tabs, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Layers, MapPin, Grid3x3, Lightbulb, FolderTree, Package } from 'lucide-react';
import api from '../../lib/api';
import SEO, { generateWebPageSchema, generateBreadcrumbSchema } from '../../components/SEO';
import { HeroCarousel } from '../../components/products-landing/HeroCarousel';
import { QuickLinksFooter } from '../../components/products-landing/QuickLinksFooter';

// Lazy-loaded tab components — only the active tab's JS is fetched
const CollectionTab = lazy(() => import('../../components/products-landing/CollectionTab').then(m => ({ default: m.CollectionTab })));
const MountingTab = lazy(() => import('../../components/products-landing/MountingTab').then(m => ({ default: m.MountingTab })));
const CategoryTab = lazy(() => import('../../components/products-landing/CategoryTab').then(m => ({ default: m.CategoryTab })));
const ApplicationTab = lazy(() => import('../../components/products-landing/ApplicationTab').then(m => ({ default: m.ApplicationTab })));
const FamilyTab = lazy(() => import('../../components/products-landing/FamilyTab').then(m => ({ default: m.FamilyTab })));
const AdvancedTab = lazy(() => import('../../components/products-landing/AdvancedTab').then(m => ({ default: m.AdvancedTab })));

function TabFallback() {
  return (
    <div className="text-center py-24">
      <div className="animate-spin rounded-full h-8 w-8 border-2 border-[hsl(var(--accent))] border-t-transparent mx-auto"></div>
    </div>
  );
}

export default function ProductsLandingPage() {
  const [mountingTypes, setMountingTypes] = useState([]);
  const [applications, setApplications] = useState([]);
  const [collections, setCollections] = useState([]);
  const [families, setFamilies] = useState([]);
  const [productCategories, setProductCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('collection');
  const [familySearch, setFamilySearch] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const [mountRes, appRes, colRes, famRes, catRes] = await Promise.all([
          api.get('/mounting-types').catch(() => ({ mounting_types: [] })),
          api.get('/applications').catch(() => ({ applications: [] })),
          api.get('/product-collections').catch(() => ({ collections: [] })),
          api.get('/product-families?limit=500').catch(() => ({ families: [] })),
          api.get('/product-categories').catch(() => ({ categories: [] }))
        ]);
        setMountingTypes(mountRes.mounting_types || []);
        setApplications(appRes.applications || []);
        setCollections(colRes.collections || []);
        setFamilies(famRes.families || []);
        setProductCategories(catRes.categories || []);
      } catch (error) {
        console.error('Failed to load landing page data:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const tabs = [
    { id: 'collection', label: 'Collection', icon: Layers },
    { id: 'mounting', label: 'Mounting', icon: MapPin },
    { id: 'category', label: 'Category', icon: Package },
    { id: 'application', label: 'Application', icon: Grid3x3 },
    { id: 'family', label: 'Family', icon: FolderTree },
    { id: 'advanced', label: 'Advanced', icon: Lightbulb },
  ];

  return (
    <div className="min-h-screen" data-testid="products-landing-page">
      <SEO
        title="Products | Professional LED Lighting Solutions | Lumibright"
        description="Browse our complete range of specification-grade LED lighting: downlights, spotlights, linear systems, outdoor, and more."
        url="/products"
        schemas={[generateWebPageSchema({ name: 'Products', description: 'Browse LED lighting' }), generateBreadcrumbSchema([{ name: 'Home', url: '/' }, { name: 'Products', url: '/products' }])]}
      />

      <HeroCarousel />

      {/* Tab Navigation */}
      <section className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-20" data-testid="products-tabs-section">
        <div className="flex justify-center mb-16">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="bg-muted/30 border border-border p-1.5 rounded-full flex-wrap h-auto gap-1">
              {tabs.map(tab => (
                <TabsTrigger key={tab.id} value={tab.id}
                  className="rounded-full px-6 py-2.5 text-xs tracking-wider data-[state=active]:bg-[hsl(var(--accent))] data-[state=active]:text-foreground"
                  data-testid={`tab-${tab.id}`}>
                  <tab.icon className="w-3.5 h-3.5 mr-2" />
                  {tab.label.toUpperCase()}
                </TabsTrigger>
              ))}
            </TabsList>
          </Tabs>
        </div>

        {loading ? (
          <div className="text-center py-32">
            <div className="animate-spin rounded-full h-12 w-12 border-2 border-[hsl(var(--accent))] border-t-transparent mx-auto"></div>
            <p className="mt-6 text-sm text-muted-foreground tracking-wider">LOADING CATALOG...</p>
          </div>
        ) : (
          <Suspense fallback={<TabFallback />}>
            {activeTab === 'collection' && <CollectionTab collections={collections} />}
            {activeTab === 'mounting' && <MountingTab mountingTypes={mountingTypes} />}
            {activeTab === 'category' && <CategoryTab productCategories={productCategories} loading={loading} />}
            {activeTab === 'application' && <ApplicationTab applications={applications} />}
            {activeTab === 'family' && <FamilyTab families={families} familySearch={familySearch} setFamilySearch={setFamilySearch} loading={loading} />}
            {activeTab === 'advanced' && <AdvancedTab />}
          </Suspense>
        )}
      </section>

      <QuickLinksFooter applications={applications} collections={collections} />
    </div>
  );
}
