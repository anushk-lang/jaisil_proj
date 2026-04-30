/**
 * Optimized image utility — generates URLs through the backend image CDN endpoint.
 * Automatically serves WebP with responsive sizing.
 *
 * Usage:
 *   import { optimizedSrc, OptimizedImage } from '../lib/image-cdn';
 *   <OptimizedImage src="/product-images/ABC.png" alt="Product" width={800} />
 *   <img src={optimizedSrc('/product-images/ABC.png', { w: 400 })} />
 */
const BACKEND = process.env.REACT_APP_BACKEND_URL;

/**
 * Build an optimized image URL via the backend /api/img endpoint.
 * @param {string} src - Original image path or URL
 * @param {object} opts - { w: width, fmt: 'webp'|'avif'|'jpeg', q: 'low'|'medium'|'high' }
 */
export function optimizedSrc(src, opts = {}) {
  if (!src) return '';
  // Skip external URLs that aren't our own product images
  if (src.startsWith('data:') || src.startsWith('blob:')) return src;

  const params = new URLSearchParams({ src });
  if (opts.w) params.set('w', String(opts.w));
  params.set('fmt', opts.fmt || 'webp');
  params.set('q', opts.q || 'medium');

  return `${BACKEND}/api/img?${params.toString()}`;
}

/**
 * Generate a srcSet string for responsive images
 */
export function optimizedSrcSet(src, widths = [400, 800, 1200], opts = {}) {
  if (!src) return '';
  return widths
    .map((w) => `${optimizedSrc(src, { ...opts, w })} ${w}w`)
    .join(', ');
}

export default optimizedSrc;
