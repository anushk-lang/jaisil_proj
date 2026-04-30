import React from 'react';
import ProductListingShell from './ProductListingShell';

/**
 * Collection-specific product listing page
 * This is a thin wrapper that sets collection scope
 * Route: /collections/:slug/products
 */
export default function CollectionProductsPage() {
  return <ProductListingShell />;
}
