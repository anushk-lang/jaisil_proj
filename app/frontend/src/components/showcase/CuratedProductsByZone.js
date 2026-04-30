import React, { useState, useEffect } from 'react';
import { Button } from '../ui/button';
import { Skeleton } from '../ui/skeleton';
import { ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import api from '../../lib/api';
import { FeaturedProductCard } from './FeaturedProductCard';

export const CuratedProductsByZone = ({ zone, applicationSlug }) => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadCuratedProducts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [zone.id, applicationSlug]);

  const loadCuratedProducts = async () => {
    try {
      setLoading(true);
      
      // Fetch more products - don't filter too much
      const categoryPromises = zone.categorySlugs.map(async (categorySlug) => {
        try {
          const params = new URLSearchParams({
            application: applicationSlug,
            category: categorySlug,
            per_page: '8',  // Get plenty of products
            sort: 'relevance'
          });
          
          const data = await api.get(`/product-catalog?${params.toString()}`);
          return data.products || [];
        } catch (err) {
          console.error(`Failed to load products for category ${categorySlug}:`, err);
          return [];
        }
      });

      const results = await Promise.all(categoryPromises);
      const allProducts = results.flat();
      
      // If not enough products, fetch without category filter
      if (allProducts.length < 4) {
        try {
          const params = new URLSearchParams({
            application: applicationSlug,
            per_page: '12'
          });
          const data = await api.get(`/product-catalog?${params.toString()}`);
          const uniqueProducts = Array.from(
            new Map((data.products || []).map(p => [p.product_id, p])).values()
          ).slice(0, 12);
          setProducts(uniqueProducts);
          return;
        } catch (err) {
          console.error('Failed to load products without category filter:', err);
        }
      }
      
      // Deduplicate and show up to 12 products
      const uniqueProducts = Array.from(
        new Map(allProducts.map(p => [p.product_id, p])).values()
      ).slice(0, 12);
      
      setProducts(uniqueProducts);
    } catch (err) {
      console.error('Failed to load curated products:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleViewAll = () => {
    // Navigate to catalog filtered by application
    navigate(`/product-catalog?application=${applicationSlug}`);
  };

  if (loading) {
    return (
      <div className="py-12">
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {Array.from({ length: 10 }).map((_, idx) => (
            <Skeleton key={idx} className="h-72" />
          ))}
        </div>
      </div>
    );
  }

  if (products.length === 0) {
    return (
      <div className="py-12 text-center">
        <p className="text-gray-600 mb-4">No products currently available for this zone.</p>
        <Button variant="outline" onClick={handleViewAll}>
          View All Products
        </Button>
      </div>
    );
  }

  return (
    <div className="py-12" data-testid={`curated-products-${zone.id}`}>
      {/* Section Header */}
      <div className="mb-8">
        <h3 
          className="text-2xl font-semibold uppercase mb-2"
          style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
        >
          <span className="font-light">Featured Products for </span>
          <span className="font-bold">{zone.title}</span>
        </h3>
        <p 
          className="text-sm text-gray-600"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Curated selections that meet the requirements for this zone
        </p>
      </div>

      {/* Products Grid - 4-5 per row */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6 mb-8">
        {products.map((product) => (
          <FeaturedProductCard key={product.product_id} product={product} />
        ))}
      </div>

      {/* View All CTA */}
      <div className="text-center">
        <Button
          size="lg"
          variant="outline"
          onClick={handleViewAll}
          className="uppercase tracking-wider font-semibold group"
          data-testid="view-all-zone-products-cta"
        >
          View All Products for {zone.title}
          <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
        </Button>
      </div>
    </div>
  );
};
