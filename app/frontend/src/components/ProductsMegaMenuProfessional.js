import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ChevronDown } from 'lucide-react';

/**
 * Professional Products Mega Menu
 * - CLICK to go to /products landing page
 * - HOVER to see mega menu dropdown
 */
export default function ProductsMegaMenuProfessional({ isScrolled }) {
  const [isOpen, setIsOpen] = useState(false);
  const [mountingTypes, setMountingTypes] = useState([]);
  const [productCategories, setProductCategories] = useState([]);
  const [applications, setApplications] = useState([]);
  const [collections, setCollections] = useState([]);
  const [loading, setLoading] = useState(false);
  const closeTimeoutRef = React.useRef(null);

  // Fetch taxonomies when menu opens
  useEffect(() => {
    if (isOpen && mountingTypes.length === 0) {
      const fetchData = async () => {
        setLoading(true);
        try {
          const backendUrl = process.env.REACT_APP_BACKEND_URL;
          
          const [mountingRes, categoriesRes, appsRes, collectionsRes] = await Promise.all([
            fetch(`${backendUrl}/api/mounting-types`, { cache: 'no-store' }),
            fetch(`${backendUrl}/api/product-categories`, { cache: 'no-store' }),
            fetch(`${backendUrl}/api/applications`, { cache: 'no-store' }),
            fetch(`${backendUrl}/api/product-collections`, { cache: 'no-store' })
          ]);
          
          const mountingData = await mountingRes.json();
          const categoriesData = await categoriesRes.json();
          const appsData = await appsRes.json();
          const collectionsData = await collectionsRes.json();
          
          setMountingTypes(mountingData.mounting_types || []);
          setProductCategories(categoriesData.categories || []);
          setApplications(appsData.applications || []);
          setCollections(collectionsData.collections || []);
        } catch (error) {
          console.error('Failed to fetch menu data:', error);
        } finally {
          setLoading(false);
        }
      };
      fetchData();
    }
  }, [isOpen, mountingTypes.length]);

  // Sort mounting types by count (descending) for better UX
  const sortedMountingTypes = [...mountingTypes].sort((a, b) => b.product_count - a.product_count);
  
  // Sort product categories by count (descending) and take top 10
  const sortedCategories = [...productCategories]
    .sort((a, b) => b.product_count - a.product_count)
    .slice(0, 10);

  // Handle mouse enter - clear any pending close timeout
  const handleMouseEnter = () => {
    if (closeTimeoutRef.current) {
      clearTimeout(closeTimeoutRef.current);
      closeTimeoutRef.current = null;
    }
    setIsOpen(true);
  };

  // Handle mouse leave - delay closing to prevent accidental closure
  const handleMouseLeave = () => {
    closeTimeoutRef.current = setTimeout(() => {
      setIsOpen(false);
    }, 300); // 300ms delay
  };

  return (
    <div
      className="relative"
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      data-testid="products-mega-menu-professional"
    >
      {/* Trigger - CLICKABLE LINK + Hover for menu */}
      <Link
        to="/products"
        className={`text-[12px] uppercase tracking-[0.14em] font-display transition-colors flex items-center gap-1 ${
          isScrolled
            ? 'text-foreground hover:text-muted-foreground'
            : 'text-white hover:text-gray-300'
        }`}
        data-testid="products-menu-trigger"
      >
        Products
        <ChevronDown className={`w-3.5 h-3.5 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </Link>

      {/* Mega Menu Dropdown - Architect/Designer Focused */}
      {isOpen && (
        <div
          className="absolute left-0 top-full mt-2 w-screen max-w-6xl bg-card border border-border shadow-2xl rounded-sm overflow-hidden z-[100]"
          style={{ left: '-200px' }}
          data-testid="products-mega-menu-dropdown"
        >
          {loading ? (
            <div className="p-12 text-center">
              <div className="inline-block w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin" />
              <p className="text-sm text-muted-foreground mt-3">Loading...</p>
            </div>
          ) : (
            <div className="grid grid-cols-3 gap-0">
              {/* LEFT COLUMN: TOP MOUNTING TYPES (Sorted by Count) */}
              <div className="p-6 bg-muted/20 border-r border-border">
                <h3 className="text-[10px] uppercase tracking-[0.14em] font-semibold text-primary mb-4">
                  By Installation Method
                </h3>
                <ul className="space-y-2.5">
                  {sortedMountingTypes.slice(0, 8).map(mounting => (
                    <li key={mounting.slug}>
                      <Link
                        to={`/products/catalog?mounting_type=${mounting.slug}`}
                        reloadDocument
                        className="block text-sm text-muted-foreground hover:text-foreground transition-colors group"
                        onClick={() => setIsOpen(false)}
                        data-testid={`mounting-link-${mounting.slug}`}
                      >
                        <div className="font-medium group-hover:translate-x-1 transition-transform">
                          {mounting.name}
                        </div>
                        <div className="text-xs text-muted-foreground/70 mt-0.5">
                          {mounting.product_count} products
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
                
                {/* View All Mounting Types */}
                <div className="mt-4 pt-4 border-t border-border">
                  <Link
                    to="/products?tab=mounting"
                    reloadDocument
                    className="text-xs text-primary hover:text-primary/80 transition-colors flex items-center gap-1"
                    onClick={() => setIsOpen(false)}
                  >
                    View All Mounting Types
                    <ChevronDown className="w-3 h-3 -rotate-90" />
                  </Link>
                </div>
              </div>

              {/* MIDDLE COLUMN: TOP PRODUCT CATEGORIES */}
              <div className="p-6 border-r border-border">
                <h3 className="text-[10px] uppercase tracking-[0.14em] font-semibold text-primary mb-4">
                  By Product Type
                </h3>
                <ul className="space-y-2.5">
                  {sortedCategories.map(category => (
                    <li key={category.slug}>
                      <Link
                        to={`/products/catalog?category=${category.slug}`}
                        reloadDocument
                        className="block text-sm text-muted-foreground hover:text-foreground transition-colors group"
                        onClick={() => setIsOpen(false)}
                        data-testid={`category-link-${category.slug}`}
                      >
                        <div className="font-medium group-hover:translate-x-1 transition-transform">
                          {category.name}
                        </div>
                        <div className="text-xs text-muted-foreground/70 mt-0.5">
                          {category.product_count} products
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
                
                {/* View All Types */}
                <div className="mt-4 pt-4 border-t border-border">
                  <Link
                    to="/products?tab=category"
                    reloadDocument
                    className="text-xs text-primary hover:text-primary/80 transition-colors flex items-center gap-1"
                    onClick={() => setIsOpen(false)}
                  >
                    View All Product Types
                    <ChevronDown className="w-3 h-3 -rotate-90" />
                  </Link>
                </div>
              </div>

              {/* RIGHT COLUMN: APPLICATIONS */}
              <div className="p-6 bg-muted/20">
                <h3 className="text-[10px] uppercase tracking-[0.14em] font-semibold text-primary mb-4">
                  By Application
                </h3>
                <ul className="space-y-2.5">
                  {applications.map(app => (
                    <li key={app.slug}>
                      <Link
                        to={`/products/catalog?application=${app.slug}`}
                        reloadDocument
                        className="block text-sm text-muted-foreground hover:text-foreground transition-colors group"
                        onClick={() => setIsOpen(false)}
                        data-testid={`application-link-${app.slug}`}
                      >
                        <div className="font-medium group-hover:translate-x-1 transition-transform">
                          {app.name}
                        </div>
                        <div className="text-xs text-muted-foreground/70 mt-0.5">
                          {app.product_count} products
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          {/* Footer: View All */}
          <div className="border-t border-border bg-muted/30 p-4 text-center">
            <Link
              to="/products"
              reloadDocument
              className="text-xs uppercase tracking-[0.14em] font-semibold text-foreground hover:text-primary transition-colors"
              onClick={() => setIsOpen(false)}
              data-testid="view-all-products"
            >
              Browse All Products →
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
