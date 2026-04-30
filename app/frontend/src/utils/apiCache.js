/**
 * Simple client-side cache for API responses.
 * TTL-based cache using sessionStorage to survive page navigations.
 * Reduces redundant API calls for product/collection data.
 */

const DEFAULT_TTL = 5 * 60 * 1000; // 5 minutes

export function getCached(key) {
  try {
    const raw = sessionStorage.getItem(`cache_${key}`);
    if (!raw) return null;
    const { data, expiry } = JSON.parse(raw);
    if (Date.now() > expiry) {
      sessionStorage.removeItem(`cache_${key}`);
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export function setCache(key, data, ttl = DEFAULT_TTL) {
  try {
    sessionStorage.setItem(`cache_${key}`, JSON.stringify({
      data,
      expiry: Date.now() + ttl,
    }));
  } catch {
    // Storage full — silent fail
  }
}

/**
 * Fetch with cache — checks cache first, then fetches if needed.
 * @param {string} cacheKey - Unique cache key
 * @param {Function} fetchFn - Async function that returns the data
 * @param {number} ttl - Cache TTL in ms (default 5 minutes)
 */
export async function fetchWithCache(cacheKey, fetchFn, ttl = DEFAULT_TTL) {
  const cached = getCached(cacheKey);
  if (cached) return cached;
  const data = await fetchFn();
  setCache(cacheKey, data, ttl);
  return data;
}
