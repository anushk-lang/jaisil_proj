import { useState, useEffect, useMemo, useCallback, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useDebounce } from './useDebounce';

/**
 * Unified query state management hook for product catalog
 * Handles URL sync, filter state, and provides consistent interface
 * for all catalog entry points (collection, category, mounting, global)
 */
export const useCatalogFilters = () => {
  const [searchParams, setSearchParams] = useSearchParams();

  // === SCOPE FILTERS (define entry context) ===
  const [collection, setCollection] = useState(searchParams.get('collection') || '');
  const [category, setCategory] = useState(searchParams.get('category') || '');
  const [mounting, setMounting] = useState(searchParams.get('mounting') || searchParams.get('mounting_type') || '');
  const [application, setApplication] = useState(searchParams.get('application') || '');
  
  // === SPECIALIZED COLLECTION FILTERS ===
  const [tronixCategory, setTronixCategory] = useState(searchParams.get('tronix_category_slug') || '');
  const [flexCategory, setFlexCategory] = useState(searchParams.get('flex_category_slug') || '');

  // === QUICK SPECS (top bar) ===
  const [qsCategory, setQsCategory] = useState(searchParams.get('qs_category') || '');
  const [qsWattageRanges, setQsWattageRanges] = useState(searchParams.get('qs_watt_ranges')?.split('|').filter(Boolean) || []);
  const [qsCCTs, setQsCCTs] = useState(searchParams.get('qs_cct')?.split('|').filter(Boolean) || []);
  const [qsIPRatings, setQsIPRatings] = useState(searchParams.get('qs_ip')?.split('|').filter(Boolean) || []);
  const [qsDimming, setQsDimming] = useState(searchParams.get('qs_dimming') || '');

  // === ADVANCED FACETS (sidebar) ===
  const [families, setFamilies] = useState(searchParams.get('family')?.split(',').filter(Boolean) || []);
  const [colors, setColors] = useState(searchParams.get('color')?.split(',').filter(Boolean) || []);
  const [cri, setCri] = useState(searchParams.get('cri') || '');
  const [beam, setBeam] = useState(searchParams.get('beam') || '');
  
  // === BEHAVIOR ===
  const [search, setSearch] = useState(searchParams.get('q') || '');
  const [sort, setSort] = useState(searchParams.get('sort') || 'relevance');
  const [page, setPage] = useState(parseInt(searchParams.get('page') || '1'));
  const [perPage, setPerPage] = useState(parseInt(searchParams.get('per_page') || '60'));
  const [view, setView] = useState(searchParams.get('view') || 'grid');

  // Debounce search to avoid firing API call on every keystroke
  const debouncedSearch = useDebounce(search, 350);

  // Determine current scope type
  const scopeType = useMemo(() => {
    if (collection) return 'collection';
    if (category) return 'category';
    if (mounting) return 'mounting';
    if (application) return 'application';
    return 'global';
  }, [collection, category, mounting, application]);

  // Auto-clear specialized filters when collection changes
  // TRONIX filters only valid for lumi-tronix, FLEX filters only for lumi-flex
  const prevCollectionRef = useRef(collection);
  useEffect(() => {
    if (prevCollectionRef.current !== collection) {
      // Collection changed - clear specialized filters that don't apply
      if (collection !== 'lumi-tronix' && tronixCategory) {
        setTronixCategory('');
      }
      if (collection !== 'lumi-flex' && flexCategory) {
        setFlexCategory('');
      }
      prevCollectionRef.current = collection;
    }
  }, [collection, tronixCategory, flexCategory]);


  // Build filter state object for API calls
  const filterState = useMemo(() => ({
    // Scope
    collection,
    category,
    mounting_type: mounting,  // Backend expects mounting_type param
    application,
    tronix_category_slug: tronixCategory || undefined,  // Specialized for LUMI-TRONIX
    flex_category_slug: flexCategory || undefined,  // Specialized for LUMI-FLEX
    
    // Quick specs
    qs_category: qsCategory,
    qs_watt_ranges: qsWattageRanges.length > 0 ? qsWattageRanges.join('|') : undefined,
    qs_cct: qsCCTs.length > 0 ? qsCCTs.join('|') : undefined,
    qs_ip: qsIPRatings.length > 0 ? qsIPRatings.join('|') : undefined,
    qs_dimming: qsDimming || undefined,
    
    // Advanced
    family: families.length > 0 ? families.join(',') : undefined,
    color: colors.length > 0 ? colors.join(',') : undefined,
    cri: cri || undefined,
    beam: beam || undefined,
    
    // Behavior
    q: debouncedSearch || undefined,
    sort,
    page,
    per_page: perPage,
    view
  }), [collection, category, mounting, application, tronixCategory, flexCategory, qsCategory, qsWattageRanges, qsCCTs, qsIPRatings, qsDimming, families, colors, cri, beam, debouncedSearch, sort, page, perPage, view]);

  // Count active filters
  const activeFiltersCount = useMemo(() => {
    let count = 0;
    if (mounting) count++;
    if (qsCategory && qsCategory !== category) count++;  // Don't double-count category
    count += qsWattageRanges.length;
    count += qsCCTs.length;
    count += qsIPRatings.length;
    if (qsDimming) count++;
    count += families.length;
    count += colors.length;
    if (cri) count++;
    if (beam) count++;
    return count;
  }, [mounting, category, qsCategory, qsWattageRanges, qsCCTs, qsIPRatings, qsDimming, families, colors, cri, beam]);

  // Build active filter chips for display
  const activeChips = useMemo(() => {
    const chips = [];
    
    // Scope chips (stronger emphasis)
    if (collection) chips.push({ type: 'scope', key: 'collection', value: collection, label: `Collection: ${collection}`, removable: false });
    if (category) chips.push({ type: 'scope', key: 'category', value: category, label: `Category: ${category}`, removable: true });
    if (mounting) chips.push({ type: 'filter', key: 'mounting', value: mounting, label: mounting.replace('-', ' '), removable: true });
    if (application) chips.push({ type: 'scope', key: 'application', value: application, label: `App: ${application}`, removable: true });
    
    // Specialized collection filters
    if (tronixCategory) chips.push({ type: 'filter', key: 'tronix_category', value: tronixCategory, label: tronixCategory.replace('-', ' '), removable: true });
    if (flexCategory) chips.push({ type: 'filter', key: 'flex_category', value: flexCategory, label: flexCategory.replace('-', ' '), removable: true });
    
    // Quick specs chips
    if (qsCategory && qsCategory !== category) chips.push({ type: 'quick-spec', key: 'qs_category', value: qsCategory, label: qsCategory.replace('-', ' '), removable: true });
    qsWattageRanges.forEach(range => chips.push({ type: 'quick-spec', key: 'wattage_range', value: range, label: range, removable: true }));
    qsCCTs.forEach(cct => chips.push({ type: 'quick-spec', key: 'cct', value: cct, label: cct, removable: true }));
    qsIPRatings.forEach(ip => chips.push({ type: 'quick-spec', key: 'ip', value: ip, label: ip, removable: true }));
    if (qsDimming) chips.push({ type: 'quick-spec', key: 'dimming', value: qsDimming, label: qsDimming === 'dimmable' ? 'Dimmable' : 'Non-Dimmable', removable: true });
    
    // Advanced chips
    families.forEach(f => chips.push({ type: 'advanced', key: 'family', value: f, label: f, removable: true }));
    colors.forEach(c => chips.push({ type: 'advanced', key: 'color', value: c, label: c, removable: true }));
    if (cri) chips.push({ type: 'advanced', key: 'cri', value: cri, label: `CRI ${cri}`, removable: true });
    if (beam) chips.push({ type: 'advanced', key: 'beam', value: beam, label: beam, removable: true });
    
    return chips;
  }, [collection, category, mounting, application, tronixCategory, flexCategory, qsCategory, qsWattageRanges, qsCCTs, qsIPRatings, qsDimming, families, colors, cri, beam]);

  // Sync state to URL
  useEffect(() => {
    const params = new URLSearchParams();
    
    // Scope
    if (collection) params.set('collection', collection);
    if (category) params.set('category', category);
    if (mounting) params.set('mounting_type', mounting);
    if (application) params.set('application', application);
    
    // Specialized collection filters
    if (tronixCategory) params.set('tronix_category_slug', tronixCategory);
    if (flexCategory) params.set('flex_category_slug', flexCategory);
    
    // Quick specs
    if (qsCategory) params.set('qs_category', qsCategory);
    if (qsWattageRanges.length > 0) params.set('qs_watt_ranges', qsWattageRanges.join('|'));
    if (qsCCTs.length > 0) params.set('qs_cct', qsCCTs.join('|'));
    if (qsIPRatings.length > 0) params.set('qs_ip', qsIPRatings.join('|'));
    if (qsDimming) params.set('qs_dimming', qsDimming);
    
    // Advanced
    if (families.length > 0) params.set('family', families.join(','));
    if (colors.length > 0) params.set('color', colors.join(','));
    if (cri) params.set('cri', cri);
    if (beam) params.set('beam', beam);
    
    // Behavior
    if (debouncedSearch) params.set('q', debouncedSearch);
    if (sort !== 'image_quality') params.set('sort', sort);
    if (page > 1) params.set('page', page.toString());
    if (perPage !== 24) params.set('per_page', perPage.toString());
    if (view !== 'grid') params.set('view', view);
    
    setSearchParams(params, { replace: true });
  }, [collection, category, mounting, application, tronixCategory, flexCategory, qsCategory, qsWattageRanges, qsCCTs, qsIPRatings, qsDimming, families, colors, cri, beam, debouncedSearch, sort, page, perPage, view, setSearchParams]);

  // Remove a chip
  const removeChip = useCallback((chip) => {
    switch (chip.key) {
      case 'collection':
        setCollection('');
        break;
      case 'category':
        setCategory('');
        if (qsCategory === chip.value) setQsCategory('');
        break;
      case 'mounting':
        setMounting('');
        break;
      case 'application':
        setApplication('');
        break;
      case 'tronix_category':
        setTronixCategory('');
        break;
      case 'flex_category':
        setFlexCategory('');
        break;
      case 'qs_category':
        setQsCategory('');
        break;
      case 'wattage_range':
        setQsWattageRanges(prev => prev.filter(r => r !== chip.value));
        break;
      case 'cct':
        setQsCCTs(prev => prev.filter(c => c !== chip.value));
        break;
      case 'ip':
        setQsIPRatings(prev => prev.filter(ip => ip !== chip.value));
        break;
      case 'dimming':
        setQsDimming('');
        break;
      case 'family':
        setFamilies(prev => prev.filter(f => f !== chip.value));
        break;
      case 'color':
        setColors(prev => prev.filter(c => c !== chip.value));
        break;
      case 'cri':
        setCri('');
        break;
      case 'beam':
        setBeam('');
        break;
    }
    setPage(1);
  }, [qsCategory]);

  // Clear all filters (keep scope)
  const clearFilters = useCallback(() => {
    setMounting('');
    setTronixCategory('');  // Clear specialized filters
    setFlexCategory('');
    setQsCategory('');
    setQsWattageRanges([]);
    setQsCCTs([]);
    setQsIPRatings([]);
    setQsDimming('');
    setFamilies([]);
    setColors([]);
    setCri('');
    setBeam('');
    setSearch('');
    setPage(1);
  }, []);

  // Expand scope (remove scope constraint)
  const expandScope = useCallback(() => {
    if (collection) setCollection('');
    else if (category) setCategory('');
    else if (mounting) setMounting('');
    else if (application) setApplication('');
    setPage(1);
  }, [collection, category, mounting, application]);

  return {
    // State
    scopeType,
    collection,
    category,
    mounting,
    application,
    tronixCategory,  // NEW specialized filter
    flexCategory,    // NEW specialized filter
    qsCategory,
    qsWattageRanges,
    qsCCTs,
    qsIPRatings,
    qsDimming,
    families,
    colors,
    cri,
    beam,
    search,
    debouncedSearch,
    sort,
    page,
    perPage,
    view,
    
    // Setters
    setCollection,
    setCategory,
    setMounting,
    setApplication,
    setTronixCategory,  // NEW setter
    setFlexCategory,    // NEW setter
    setQsCategory,
    setQsWattageRanges,
    setQsCCTs,
    setQsIPRatings,
    setQsDimming,
    setFamilies,
    setColors,
    setCri,
    setBeam,
    setSearch,
    setSort,
    setPage,
    setPerPage,
    setView,
    
    // Computed
    filterState,
    activeFiltersCount,
    activeChips,
    
    // Actions
    removeChip,
    clearFilters,
    expandScope
  };
};

export default useCatalogFilters;
