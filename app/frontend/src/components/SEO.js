import React from 'react';
import { Helmet } from 'react-helmet-async';

/**
 * SEO Component
 * Provides dynamic meta tags, Open Graph, Twitter Cards, and Schema.org structured data
 * 
 * Usage:
 *   <SEO 
 *     title="LUMI INDOOR Collection"
 *     description="Modern LED track lighting..."
 *     type="product.group"
 *     schema={productSchema}
 *   />
 */

export default function SEO({
  title = 'LUMIBRIGHT | Professional LED Lighting Solutions | Architectural & Commercial',
  description = 'LUMIBRIGHT offers premium LED lighting solutions for architects, designers, and contractors. Explore 13 collections including track lighting, downlights, outdoor fixtures, and retrofit systems. UK-based manufacturer since 2006.',
  keywords = 'LED lighting, architectural lighting, commercial lighting, track lights, downlights, outdoor lighting, professional lighting',
  image = 'https://flipbook-gallery-1.preview.emergentagent.com/og-image.jpg',
  url = typeof window !== 'undefined' ? window.location.href : '',
  type = 'website',
  schema = null,
  children
}) {
  
  // Ensure title ends with brand name for consistency
  const fullTitle = title.includes('LUMIBRIGHT') ? title : `${title} | LUMIBRIGHT`;
  
  return (
    <Helmet>
      {/* Primary Meta Tags */}
      <title>{fullTitle}</title>
      <meta name="title" content={fullTitle} />
      <meta name="description" content={description} />
      <meta name="keywords" content={keywords} />
      
      {/* Open Graph / Facebook */}
      <meta property="og:type" content={type} />
      <meta property="og:url" content={url} />
      <meta property="og:title" content={fullTitle} />
      <meta property="og:description" content={description} />
      <meta property="og:image" content={image} />
      <meta property="og:site_name" content="LUMIBRIGHT" />
      
      {/* Twitter */}
      <meta property="twitter:card" content="summary_large_image" />
      <meta property="twitter:url" content={url} />
      <meta property="twitter:title" content={fullTitle} />
      <meta property="twitter:description" content={description} />
      <meta property="twitter:image" content={image} />
      
      {/* Canonical URL */}
      <link rel="canonical" href={url} />
      
      {/* Schema.org structured data */}
      {schema && (
        <script type="application/ld+json">
          {JSON.stringify(schema)}
        </script>
      )}
      
      {children}
    </Helmet>
  );
}

// Helper function to generate breadcrumb schema
export function generateBreadcrumbSchema(items) {
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": items.map((item, index) => ({
      "@type": "ListItem",
      "position": index + 1,
      "name": item.name,
      "item": item.url
    }))
  };
}

// Helper function to generate product schema
export function generateProductSchema(product, baseUrl) {
  return {
    "@context": "https://schema.org",
    "@type": "Product",
    "name": product.name,
    "sku": product.sku || product.slug,
    "description": product.description,
    "brand": {
      "@type": "Brand",
      "name": product.collection_name || "LUMIBRIGHT"
    },
    "image": product.main_image,
    "offers": {
      "@type": "Offer",
      "availability": product.in_stock !== false ? "https://schema.org/InStock" : "https://schema.org/OutOfStock",
      "priceCurrency": "GBP",
      "url": `${baseUrl}/product/${product.slug}`
    },
    "additionalProperty": product.specifications?.map(spec => ({
      "@type": "PropertyValue",
      "name": spec.label,
      "value": spec.value
    })) || []
  };
}

// Helper: Collection schema (ProductGroup)
export function generateCollectionSchema(collection, baseUrl) {
  return {
    "@context": "https://schema.org",
    "@type": "ProductGroup",
    "name": collection.name,
    "description": collection.description || `${collection.name} LED lighting collection by LUMIBRIGHT`,
    "url": `${baseUrl}/collections/${collection.slug}`,
    "brand": { "@type": "Brand", "name": "LUMIBRIGHT" },
    "image": collection.hero_image || undefined,
    "numberOfItems": collection.total_products || undefined,
    "hasVariant": (collection.families || []).slice(0, 10).map(f => ({
      "@type": "Product",
      "name": typeof f === 'string' ? f : (f.name || f.family_name),
    })),
  };
}

// Helper: ItemList schema (for listing pages)
export function generateItemListSchema(items, listName, baseUrl) {
  return {
    "@context": "https://schema.org",
    "@type": "ItemList",
    "name": listName,
    "numberOfItems": items.length,
    "itemListElement": items.slice(0, 20).map((item, i) => ({
      "@type": "ListItem",
      "position": i + 1,
      "name": item.name || item.title,
      "url": item.url ? `${baseUrl}${item.url}` : undefined,
    })),
  };
}

// Helper: WebPage schema
export function generateWebPageSchema(title, description, baseUrl, path) {
  return {
    "@context": "https://schema.org",
    "@type": "WebPage",
    "name": title,
    "description": description,
    "url": `${baseUrl}${path}`,
    "isPartOf": { "@type": "WebSite", "name": "LUMIBRIGHT", "url": baseUrl },
    "publisher": { "@type": "Organization", "name": "LUMIBRIGHT" },
  };
}

// Helper: Article schema (for news)
export function generateArticleSchema(article, baseUrl) {
  return {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": article.title,
    "description": article.excerpt || article.summary,
    "image": article.image || article.featured_image,
    "datePublished": article.published_at || article.created_at,
    "dateModified": article.updated_at || article.published_at,
    "author": { "@type": "Organization", "name": "LUMIBRIGHT" },
    "publisher": { "@type": "Organization", "name": "LUMIBRIGHT" },
    "url": `${baseUrl}/news/${article.slug}`,
  };
}

// Organization schema (use once in App.js or main layout)
export const organizationSchema = {
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "LUMIBRIGHT",
  "url": "https://flipbook-gallery-1.preview.emergentagent.com",
  "logo": "https://flipbook-gallery-1.preview.emergentagent.com/logo.png",
  "description": "Professional LED lighting manufacturer specializing in architectural and commercial lighting solutions",
  "foundingDate": "2006",
  "address": {
    "@type": "PostalAddress",
    "addressCountry": "GB"
  },
  "sameAs": [
    "https://lumibright.co.uk"
  ]
};
