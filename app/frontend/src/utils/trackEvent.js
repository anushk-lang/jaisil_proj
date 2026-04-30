/**
 * Event Tracking Utility — Lumibright Conversion Tracking
 * Sends events to PostHog (or any analytics provider) for:
 * - WhatsApp clicks, Call clicks, Enquiry submits
 * - AURA interactions, Product page visits, Filter usage
 */

const trackEvent = (eventName, properties = {}) => {
  try {
    // PostHog tracking
    if (window.posthog && typeof window.posthog.capture === 'function') {
      window.posthog.capture(eventName, {
        ...properties,
        page_url: window.location.href,
        page_path: window.location.pathname,
        timestamp: new Date().toISOString(),
      });
    }
    // Google Analytics 4
    if (window.gtag) {
      window.gtag('event', eventName, properties);
    }
  } catch (e) {
    // Silent fail — never block UX for analytics
  }
};

// Pre-defined conversion events
export const trackWhatsAppClick = (context = {}) =>
  trackEvent('whatsapp_click', { category: 'conversion', ...context });

export const trackCallClick = (context = {}) =>
  trackEvent('call_click', { category: 'conversion', ...context });

export const trackEnquirySubmit = (context = {}) =>
  trackEvent('enquiry_submit', { category: 'conversion', ...context });

export const trackAuraInteraction = (context = {}) =>
  trackEvent('aura_interaction', { category: 'engagement', ...context });

export const trackProductView = (product = {}) =>
  trackEvent('product_view', { category: 'engagement', ...product });

export const trackFilterUsage = (filterType, filterValue) =>
  trackEvent('filter_usage', { category: 'engagement', filter_type: filterType, filter_value: filterValue });

export const trackCTAClick = (ctaType, context = {}) =>
  trackEvent('cta_click', { category: 'conversion', cta_type: ctaType, ...context });

export const trackPageView = (pageName, context = {}) =>
  trackEvent('page_view', { category: 'navigation', page_name: pageName, ...context });

export default trackEvent;
