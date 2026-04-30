import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, X, Lightbulb, ArrowRight, Loader2, TrendingUp, Clock } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const ProductImage = ({ src, alt }) => {
  const [err, setErr] = useState(false);
  if (!src || err) return <div className="w-full h-full flex items-center justify-center bg-[#F5F5F5]"><Lightbulb className="w-4 h-4 text-[#CCC]" /></div>;
  return <img src={`${src}?v2`} alt={alt} className="w-full h-full object-contain" loading="eager" onError={() => setErr(true)} />;
};

const formatCollection = (col) => {
  if (!col) return '';
  return col.split('-').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
};

export default function GlobalSearch({ isOpen, onClose }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const [popular, setPopular] = useState([]);
  const [tags, setTags] = useState([]);
  const [recentSearches, setRecentSearches] = useState([]);
  const inputRef = useRef(null);
  const resultsRef = useRef(null);
  const navigate = useNavigate();
  const abortRef = useRef(null);

  // Load popular on mount + recent from localStorage
  useEffect(() => {
    if (isOpen) {
      setQuery('');
      setResults([]);
      setActiveIndex(-1);
      setTimeout(() => inputRef.current?.focus(), 50);

      // Load recent searches
      try {
        const stored = JSON.parse(localStorage.getItem('lb_recent_searches') || '[]');
        setRecentSearches(stored.slice(0, 4));
      } catch { setRecentSearches([]); }

      // Fetch popular
      fetch(`${BACKEND_URL}/api/search/popular?limit=8`)
        .then(r => r.json())
        .then(d => {
          setPopular(d.popular || []);
          setTags(d.tags || []);
        })
        .catch(() => {});
    }
  }, [isOpen]);

  // Close on Escape
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    if (isOpen) document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  // Debounced fetch
  useEffect(() => {
    if (!query || query.length < 2) {
      setResults([]);
      setLoading(false);
      return;
    }
    setLoading(true);
    const timer = setTimeout(async () => {
      if (abortRef.current) abortRef.current.abort();
      abortRef.current = new AbortController();
      try {
        const res = await fetch(
          `${BACKEND_URL}/api/search/autocomplete?q=${encodeURIComponent(query)}&limit=15`,
          { signal: abortRef.current.signal }
        );
        const data = await res.json();
        setResults(data.results || []);
        setActiveIndex(-1);
      } catch (e) {
        if (e.name !== 'AbortError') setResults([]);
      } finally {
        setLoading(false);
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [query]);

  const trackClick = useCallback((item, searchQuery) => {
    // Track in backend
    fetch(`${BACKEND_URL}/api/search/track-click`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ family: item.family, base_code: item.base_code, query: searchQuery })
    }).catch(() => {});

    // Save to recent searches in localStorage
    try {
      const stored = JSON.parse(localStorage.getItem('lb_recent_searches') || '[]');
      const entry = { family: item.family, base_code: item.base_code, url: item.url, primary_image: item.primary_image };
      const filtered = stored.filter(s => s.family !== item.family);
      localStorage.setItem('lb_recent_searches', JSON.stringify([entry, ...filtered].slice(0, 6)));
    } catch {}
  }, []);

  const goTo = useCallback((item, searchQuery = '') => {
    if (item?.family) trackClick(item, searchQuery);
    onClose();
    navigate(item?.url || `/products/catalog?q=${encodeURIComponent(searchQuery)}`);
  }, [onClose, navigate, trackClick]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (activeIndex >= 0 && results[activeIndex]) {
      goTo(results[activeIndex], query);
    } else if (query.trim()) {
      onClose();
      navigate(`/products/catalog?q=${encodeURIComponent(query.trim())}`);
    }
  };

  const handleKeyDown = (e) => {
    const list = query.length >= 2 ? results : popular;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActiveIndex(prev => Math.min(prev + 1, list.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActiveIndex(prev => Math.max(prev - 1, -1));
    }
  };

  useEffect(() => {
    if (activeIndex >= 0 && resultsRef.current) {
      const el = resultsRef.current.children[activeIndex];
      el?.scrollIntoView({ block: 'nearest' });
    }
  }, [activeIndex]);

  if (!isOpen) return null;

  const showResults = query.length >= 2 && results.length > 0;
  const showEmpty = query.length >= 2 && !loading && results.length === 0;
  const showPopular = query.length < 2;

  return (
    <div className="fixed inset-0 z-[100]" data-testid="global-search-overlay">
      <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={onClose} />

      <div className="relative max-w-2xl mx-auto mt-[10vh] px-4">
        <div className="bg-white rounded-xl shadow-2xl overflow-hidden border border-[#E5E5E5]">
          {/* Input */}
          <form onSubmit={handleSubmit} className="flex items-center border-b border-[#E5E5E5]">
            <Search className="w-5 h-5 text-[#999] ml-4 shrink-0" />
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Search by family, article code, product name..."
              className="flex-1 px-4 py-4 text-base text-[#1A1A1A] placeholder:text-[#999] outline-none bg-transparent"
              data-testid="global-search-input"
              autoComplete="off"
              spellCheck="false"
            />
            {loading && <Loader2 className="w-4 h-4 text-[#999] animate-spin mr-2" />}
            <button type="button" onClick={onClose} className="p-3 text-[#999] hover:text-[#333] transition-colors" data-testid="global-search-close">
              <X className="w-5 h-5" />
            </button>
          </form>

          {/* Search Results */}
          {showResults && (
            <div ref={resultsRef} className="max-h-[60vh] overflow-y-auto" data-testid="global-search-results">
              {results.map((item, i) => (
                <ResultRow key={item.canonical_slug || item.base_code} item={item} active={i === activeIndex} onClick={() => goTo(item, query)} />
              ))}
              <button
                onClick={() => { onClose(); navigate(`/products/catalog?q=${encodeURIComponent(query.trim())}`); }}
                className="w-full flex items-center justify-center gap-2 px-4 py-3 text-sm text-[#666] hover:text-[#1A1A1A] hover:bg-[#FAFAF8] transition-colors border-t border-[#F0F0F0]"
                data-testid="search-view-all"
              >
                View all results for "{query}" <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}

          {/* Empty state */}
          {showEmpty && (
            <div className="px-4 py-8 text-center" data-testid="global-search-empty">
              <p className="text-sm text-[#999]">No products found for "{query}"</p>
              <p className="text-xs text-[#BBB] mt-1">Try a different family name, article number, or keyword</p>
            </div>
          )}

          {/* Popular / Home state */}
          {showPopular && (
            <div className="max-h-[60vh] overflow-y-auto">
              {/* Quick Tags */}
              {tags.length > 0 && (
                <div className="px-4 pt-4 pb-2">
                  <div className="flex flex-wrap gap-2">
                    {tags.map(tag => (
                      <button
                        key={tag.query}
                        onClick={() => setQuery(tag.query)}
                        className="text-xs px-3 py-1.5 rounded-full bg-[#F5F5F0] text-[#555] hover:bg-[#EAEAE5] hover:text-[#1A1A1A] transition-colors"
                        data-testid={`search-tag-${tag.query.replace(/\s/g, '-')}`}
                      >
                        {tag.label}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Recent Searches */}
              {recentSearches.length > 0 && (
                <div className="px-4 pt-3">
                  <p className="text-[10px] uppercase tracking-wider text-[#999] font-medium flex items-center gap-1.5 mb-2">
                    <Clock className="w-3 h-3" /> Recent
                  </p>
                  <div className="flex flex-wrap gap-2 pb-2">
                    {recentSearches.map(r => (
                      <button
                        key={r.family}
                        onClick={() => goTo(r)}
                        className="flex items-center gap-2 px-2.5 py-1.5 rounded-lg bg-[#FAFAF8] hover:bg-[#F0F0ED] transition-colors border border-[#F0F0F0]"
                      >
                        <div className="w-6 h-6 rounded bg-[#F5F5F5] overflow-hidden shrink-0">
                          <ProductImage src={r.primary_image} alt={r.family} />
                        </div>
                        <span className="text-xs text-[#444] font-medium">{r.family}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Popular Families */}
              {popular.length > 0 && (
                <div className="px-4 pt-2 pb-1">
                  <p className="text-[10px] uppercase tracking-wider text-[#999] font-medium flex items-center gap-1.5 mb-2">
                    <TrendingUp className="w-3 h-3" /> Popular
                  </p>
                </div>
              )}
              <div ref={resultsRef}>
                {popular.map((item, i) => (
                  <ResultRow key={item.canonical_slug || item.base_code} item={item} active={i === activeIndex} onClick={() => goTo(item, '')} />
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Keyboard hints */}
        <div className="flex items-center justify-center gap-4 mt-3">
          <span className="text-[10px] text-white/50">
            <kbd className="px-1.5 py-0.5 bg-white/10 rounded text-white/70 font-mono">↑↓</kbd> navigate
          </span>
          <span className="text-[10px] text-white/50">
            <kbd className="px-1.5 py-0.5 bg-white/10 rounded text-white/70 font-mono">↵</kbd> select
          </span>
          <span className="text-[10px] text-white/50">
            <kbd className="px-1.5 py-0.5 bg-white/10 rounded text-white/70 font-mono">esc</kbd> close
          </span>
        </div>
      </div>
    </div>
  );
}

function ResultRow({ item, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center gap-4 px-4 py-3 text-left transition-colors border-t border-[#F0F0F0] first:border-t-0 ${
        active ? 'bg-[#F5F5F0]' : 'hover:bg-[#FAFAF8]'
      }`}
      data-testid={`search-result-${item.base_code}`}
    >
      <div className="w-14 h-14 rounded-lg bg-[#F5F5F5] overflow-hidden shrink-0 border border-[#EAEAEA]">
        <ProductImage src={item.primary_image} alt={item.family} />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-sm text-[#1A1A1A] truncate">{item.family}</span>
          <span className="text-xs text-[#999] font-mono">{item.base_code}</span>
        </div>
        <div className="flex items-center gap-2 mt-0.5">
          {item.primary_category_name && <span className="text-xs text-[#666]">{item.primary_category_name}</span>}
          {item.primary_collection && (
            <span className="text-[10px] uppercase tracking-wider text-[#999] bg-[#F0F0F0] px-1.5 py-0.5 rounded">
              {formatCollection(item.primary_collection)}
            </span>
          )}
          {item.variant_count > 1 && <span className="text-[10px] text-[#999]">{item.variant_count} variants</span>}
        </div>
      </div>
      <ArrowRight className="w-4 h-4 text-[#CCC] shrink-0" />
    </button>
  );
}
