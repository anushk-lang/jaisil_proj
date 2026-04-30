import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import { Skeleton } from '../../components/ui/skeleton';
import { Layers, ArrowRight, Anchor, Shapes, Home as HomeIcon, Cpu } from 'lucide-react';
import { fetchWithCache } from '../../utils/apiCache';
import SEO, { generateCollectionSchema, generateBreadcrumbSchema } from '../../components/SEO';
import {
  CollectionHero,
  BrowseTabSelector,
  FamiliesGrid,
  FilterCardGrid,
  getMountingIcon,
  getCategoryIcon,
  getApplicationIcon,
} from '../../components/collection';

export default function CollectionDetailPage() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const [collection, setCollection] = useState(null);
  const [totalProducts, setTotalProducts] = useState(0);
  const [mountingTypes, setMountingTypes] = useState([]);
  const [categories, setCategories] = useState([]);
  const [applications, setApplications] = useState([]);
  const [tronixCategories, setTronixCategories] = useState([]);
  const [flexCategories, setFlexCategories] = useState([]);
  const [families, setFamilies] = useState([]);
  const [loading, setLoading] = useState(true);

  const isTronix = slug === 'lumi-tronix';
  const isFlex = slug === 'lumi-flex';

  const [activeTab, setActiveTab] = useState(
    isTronix ? 'tronix' : isFlex ? 'flex' : 'families'
  );

  useEffect(() => {
    const fetchCollectionDetail = async () => {
      try {
        const backendUrl = process.env.REACT_APP_BACKEND_URL || '';

        const data = await fetchWithCache(`collection_${slug}`, async () => {
          const response = await fetch(`${backendUrl}/api/product-collections/${slug}`);
          if (!response.ok) throw new Error(`HTTP ${response.status}`);
          return response.json();
        });

        setCollection(data.collection);
        setTotalProducts(data.total_products);
        setMountingTypes(data.mounting_types || []);
        setCategories(data.categories || []);
        setApplications(data.applications || []);

        const fetchPromises = [];

        fetchPromises.push(
          fetchWithCache(`families_${slug}`, async () => {
            const res = await fetch(`${backendUrl}/api/product-families?collection=${slug}&limit=500`);
            if (!res.ok) return { families: [] };
            return res.json();
          }).then(d => setFamilies(d.families || []))
        );

        if (isTronix) {
          fetchPromises.push(
            fetchWithCache('tronix_categories', async () => {
              const res = await fetch(`${backendUrl}/api/product-collections/lumi-tronix/tronix-categories`);
              if (!res.ok) return { categories: [] };
              return res.json();
            }).then(d => setTronixCategories(d.categories || []))
          );
        }

        if (isFlex) {
          fetchPromises.push(
            fetchWithCache('flex_categories', async () => {
              const res = await fetch(`${backendUrl}/api/product-collections/lumi-flex/flex-categories`);
              if (!res.ok) return { categories: [] };
              return res.json();
            }).then(d => setFlexCategories(d.categories || []))
          );
        }

        await Promise.all(fetchPromises);
      } catch (error) {
        console.error('[CollectionDetailPage] Failed to fetch:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchCollectionDetail();
  }, [slug, isTronix, isFlex]);

  if (loading) {
    return (
      <div className="min-h-screen bg-background pt-[72px]" data-testid="collection-detail-loading">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-20">
          <Skeleton className="h-64 w-full mb-8" />
          <Skeleton className="h-96 w-full" />
        </div>
      </div>
    );
  }

  if (!collection) {
    return (
      <div className="min-h-screen bg-background pt-[72px]" data-testid="collection-detail-not-found">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-20 text-center">
          <Layers className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
          <h2 className="text-2xl heading-mixed mb-4">
            <span className="thin">COLLECTION</span> <span className="bold">NOT FOUND</span>
          </h2>
          <p className="text-muted-foreground mb-8">The collection you&rsquo;re looking for doesn&rsquo;t exist.</p>
          <Button onClick={() => navigate('/products')} data-testid="back-to-products-btn">Back to Products</Button>
        </div>
      </div>
    );
  }

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-background" data-testid="collection-detail-page">
      <SEO
        title={`${collection.name} Collection`}
        description={collection.description || `Explore the ${collection.name} LED lighting collection by LUMIBRIGHT. ${totalProducts} professional lighting products.`}
        type="product.group"
        schema={[
          generateCollectionSchema({ ...collection, slug, total_products: totalProducts, families }, BASE_URL),
          generateBreadcrumbSchema([
            { name: 'Home', url: `${BASE_URL}/` },
            { name: 'Collections', url: `${BASE_URL}/collections` },
            { name: collection.name, url: `${BASE_URL}/collections/${slug}` },
          ]),
        ]}
      />

      <CollectionHero collection={collection} totalProducts={totalProducts} />

      {collection.description && (
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-8">
          <p className="text-sm sm:text-base text-muted-foreground leading-relaxed max-w-2xl">{collection.description}</p>
        </div>
      )}

      <BrowseTabSelector activeTab={activeTab} setActiveTab={setActiveTab} isTronix={isTronix} isFlex={isFlex} />

      <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 pb-20">
        {activeTab === 'families' && <FamiliesGrid families={families} slug={slug} />}

        {activeTab === 'tronix' && isTronix && (
          <FilterCardGrid
            items={tronixCategories}
            title="PRODUCT TYPE"
            subtitle="DRIVERS & CONTROLLERS"
            emptyIcon={Cpu}
            emptyText="Loading categories..."
            getLink={(item) => `/products/catalog?collection=${slug}&tronix_category_slug=${item.slug}`}
            getImage={(item) => `/images/tronix-categories/tronix-${item.slug}.png`}
            getIcon={() => Cpu}
            testIdPrefix="collection-tronix"
            gridCols="grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"
            slug={slug}
            totalProducts={totalProducts}
          />
        )}

        {activeTab === 'flex' && isFlex && (
          <FilterCardGrid
            items={flexCategories}
            title="STRIP TYPE"
            subtitle="LED STRIPS & NEON FLEX"
            emptyIcon={Layers}
            emptyText="Loading categories..."
            getLink={(item) => `/products/catalog?collection=${slug}&flex_category_slug=${item.slug}`}
            getImage={(item) => `/images/flex-categories/flex-${item.slug}.png`}
            getIcon={() => Layers}
            testIdPrefix="collection-flex"
            gridCols="grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"
            slug={slug}
            totalProducts={totalProducts}
          />
        )}

        {activeTab === 'mounting' && (
          <FilterCardGrid
            items={mountingTypes}
            title="MOUNTING TYPE"
            subtitle="HOW TO INSTALL"
            emptyIcon={Anchor}
            emptyText="No mounting types available for this collection"
            getLink={(item) => `/products/catalog?collection=${slug}&mounting_type=${item.slug}`}
            getImage={(item) => `/images/mounting-types/mounting-${item.slug}.png`}
            getIcon={(item) => getMountingIcon(item.slug, item.name)}
            testIdPrefix="collection-mounting"
            slug={slug}
            totalProducts={totalProducts}
          />
        )}

        {activeTab === 'category' && (
          <FilterCardGrid
            items={categories}
            title="PRODUCT TYPE"
            subtitle="WHAT YOU NEED"
            emptyIcon={Shapes}
            emptyText="No product categories available for this collection"
            getLink={(item) => `/products/catalog?collection=${slug}&category=${item.slug}`}
            getImage={(item) => `/images/categories/category-${item.slug.replace(/\//g, '-')}.png`}
            getIcon={(item) => getCategoryIcon(item.slug, item.name)}
            testIdPrefix="collection-category"
            gridCols="grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6"
            cardHeight="220px"
            cardMinHeight="320px"
            slug={slug}
            totalProducts={totalProducts}
          />
        )}

        {activeTab === 'application' && (
          <FilterCardGrid
            items={applications}
            title="APPLICATION"
            subtitle="SPACE TYPE"
            emptyIcon={HomeIcon}
            emptyText="No applications available for this collection"
            getLink={(item) => `/products/catalog?collection=${slug}&application=${item.slug}`}
            getImage={(item) => `/images/applications/app-${item.slug}.png`}
            getIcon={(item) => getApplicationIcon(item.slug, item.name)}
            testIdPrefix="collection-application"
            gridCols="grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6"
            cardHeight="320px"
            cardMinHeight="420px"
            slug={slug}
            totalProducts={totalProducts}
          />
        )}
      </div>

      <div className="bg-gradient-to-b from-muted/30 to-muted/50 py-12 border-t border-border">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 text-center">
          <Button
            variant="ghost"
            onClick={() => navigate('/products')}
            className="text-muted-foreground hover:text-foreground"
            data-testid="back-to-all-collections-btn"
          >
            <ArrowRight className="w-4 h-4 mr-2 rotate-180" />
            Back to All Collections
          </Button>
        </div>
      </div>
    </div>
  );
}
