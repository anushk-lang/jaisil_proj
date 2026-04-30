import React, { useState, useEffect } from 'react';
import { Button } from '../ui/button';
import { Skeleton } from '../ui/skeleton';
import { ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import api from '../../lib/api';
import { FeaturedProductCard } from './FeaturedProductCard';

export const SimpleFeaturedProducts = ({ applicationSlug }) => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadProducts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [applicationSlug]);

  const loadProducts = async () => {
    try {
      setLoading(true);
      
      // Define smart categories for each application
      const categoryMap = {
        'healthcare': ['down-light', 'panel', 'linear'],
        'office': ['panel', 'linear', 'down-light'],
        'retail': ['spot-light', 'track-light', 'down-light'],
        'hospitality': ['pendant', 'down-light', 'wall'],
        'education': ['panel', 'linear', 'down-light'],
        'residential': ['down-light', 'pendant', 'wall'],
        'industrial': ['high-bay', 'linear', 'flood-light'],
        'outdoor': ['street-light', 'bollard', 'inground'],
        'museum-gallery': ['spot-light', 'track-light', 'down-light']
      };
      
      // Get the right categories for this application
      const categories = categoryMap[applicationSlug] || ['down-light', 'panel', 'linear'];
      
      // Fetch 5 products from the first appropriate category
      for (const category of categories) {
        const params = new URLSearchParams({
          category: category,
          per_page: '5'
        });
        
        const data = await api.get(`/product-catalog?${params.toString()}`);
        const products = data.products || [];
        
        if (products.length >= 5) {
          setProducts(products.slice(0, 5));
          return;
        }
      }
      
      // Fallback: just get any 5 products
      const params = new URLSearchParams({ per_page: '5' });
      const data = await api.get(`/product-catalog?${params.toString()}`);
      setProducts(data.products || []);
      
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex gap-6 overflow-hidden">
        {Array.from({ length: 5 }).map((_, idx) => (
          <div key={idx} className="flex-shrink-0 w-64">
            <Skeleton className="h-72" />
          </div>
        ))}
      </div>
    );
  }

  if (products.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 mb-4">No products available</p>
      </div>
    );
  }

  return (
    <div data-testid="simple-featured-products">
      {/* ONE ROW - 5 Products */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6 mb-8">
        {products.slice(0, 5).map((product) => (
          <FeaturedProductCard key={product.product_id || product.sku} product={product} />
        ))}
      </div>

      {/* View More Button */}
      <div className="text-center">
        <Button
          size="lg"
          onClick={() => navigate(`/product-catalog?application=${applicationSlug}`)}
          className="uppercase tracking-wider font-semibold"
          data-testid="view-more-products-btn"
        >
          View More Products
          <ArrowRight className="w-4 h-4 ml-2" />
        </Button>
      </div>
    </div>
  );
};
