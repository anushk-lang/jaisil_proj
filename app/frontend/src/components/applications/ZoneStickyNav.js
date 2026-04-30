import React, { useState, useEffect } from 'react';

/**
 * Sticky zone navigation for quick jumping between sections
 * Per design guidelines: Glass strip with active indicator
 */
export const ZoneStickyNav = ({ zones, activeZone }) => {
  const [isSticky, setIsSticky] = useState(false);

  useEffect(() => {
    const onScroll = () => {
      setIsSticky(window.scrollY > 600);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const scrollToZone = (zoneId) => {
    const element = document.getElementById(`zone-${zoneId}`);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  if (!isSticky || zones.length === 0) return null;

  return (
    <nav 
      className="fixed top-[72px] left-0 right-0 z-40 bg-white/80 backdrop-blur-md border-b border-gray-200/60 shadow-sm"
      data-testid="zone-sticky-nav"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-10">
        <div className="flex items-center gap-1 py-3 overflow-x-auto scrollbar-hide">
          <span 
            className="text-[10px] uppercase tracking-widest text-gray-500 font-medium mr-4 flex-shrink-0"
            style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}
          >
            Jump to
          </span>
          {zones.map((zone) => (
            <button
              key={zone.id}
              onClick={() => scrollToZone(zone.id)}
              className={`flex-shrink-0 px-4 py-2 rounded-md text-xs font-mono transition-colors duration-200 ${
                activeZone === zone.id
                  ? 'bg-gray-900 text-white'
                  : 'bg-gray-100/60 text-gray-700 hover:bg-gray-200/80'
              }`}
              data-testid={`zone-nav-${zone.id}`}
            >
              {zone.title}
            </button>
          ))}
        </div>
      </div>
    </nav>
  );
};
