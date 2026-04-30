import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { Card, CardContent } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '../../components/ui/accordion';
import { RadioGroup, RadioGroupItem } from '../../components/ui/radio-group';
import { Checkbox } from '../../components/ui/checkbox';
import { Label } from '../../components/ui/label';
import { ScrollArea } from '../../components/ui/scroll-area';
import { Skeleton } from '../../components/ui/skeleton';
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger, SheetClose } from '../../components/ui/sheet';
import { Separator } from '../../components/ui/separator';
import { toast } from 'sonner';
import { 
  Search, SlidersHorizontal, X, Package, Filter,
  ArrowUpDown, Copy, ChevronLeft, ChevronRight
} from 'lucide-react';
import api from '../../lib/api';
import { getProductUrl } from '../../utils/productUrl';

export default function ProductCatalogFabulous() {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  // Products state
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(parseInt(searchParams.get('page') || '1'));
  const [perPage, setPerPage] = useState(parseInt(searchParams.get('per_page') || '24'));

  // Filter options from backend
  const [mountingTypes, setMountingTypes] = useState([]);
  const [productCategories, setProductCategories] = useState([]); // NEW: Product categories
  const [collections, setCollections] = useState([]);
  const [applications, setApplications] = useState([]);
  const [families, setFamilies] = useState([]);
  const [cctOptions, setCctOptions] = useState([]);
  const [colors, setColors] = useState([]);
  const [ipRatings, setIpRatings] = useState([]);
  const [wattageOptions, setWattageOptions] = useState([]);
  const [lumenOptions, setLumenOptions] = useState([]);

  // Active filters
  const [selectedMountingType, setSelectedMountingType] = useState(searchParams.get('mounting_type') || '');
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category') || ''); // NEW: Product category
  const [selectedCollections, setSelectedCollections] = useState(searchParams.getAll('collection') || []);
  const [selectedApplications, setSelectedApplications] = useState(searchParams.getAll('application') || []);
  const [selectedFamilies, setSelectedFamilies] = useState(searchParams.getAll('family') || []);
  const [selectedCCTs, setSelectedCCTs] = useState(searchParams.getAll('cct') || []);
  const [selectedColors, setSelectedColors] = useState(searchParams.getAll('color') || []);
  const [selectedIpRatings, setSelectedIpRatings] = useState(searchParams.getAll('ip_rating') || []);
  const [selectedWattages, setSelectedWattages] = useState(searchParams.getAll('wattage') || []);
  const [selectedLumens, setSelectedLumens] = useState(searchParams.getAll('lumen') || []);
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '');
  const [sortBy, setSortBy] = useState(searchParams.get('sort') || 'name');

  // UI state
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);
  const [familySearch, setFamilySearch] = useState('');

  // Fetch filter options
  useEffect(() => {
    const fetchFilters = async () => {
      try {
        const backendUrl = import.meta.env.REACT_APP_BACKEND_URL || process.env.REACT_APP_BACKEND_URL;
        
        // Check if collection is in URL params
        const collectionFromUrl = searchParams.get('collection');
        
        console.log(`[Catalog Filter Fetch] Collection from URL: "${collectionFromUrl}"`);
        console.log(`[Catalog Filter Fetch] selectedCollections state:`, selectedCollections);
        
        // If collection is selected, fetch collection-scoped filters
        if (collectionFromUrl) {
          console.log(`[Catalog] Fetching collection-scoped filters for: ${collectionFromUrl}`);
          
          const response = await fetch(`${backendUrl}/api/product-collections/${collectionFromUrl}`, {cache: 'no-store'});
          if (!response.ok) throw new Error(`HTTP ${response.status}`);
          
          const data = await response.json();
          
          setMountingTypes(data.mounting_types || []);
          setProductCategories(data.categories || []);
          setApplications(data.applications || []);
          setFamilies(data.families || []);
          setCctOptions(data.cct_options || []);
          setColors(data.colors || []);
          setIpRatings(data.ip_ratings || []);
          
          // Keep collections list global for switching
          const collResponse = await fetch(`${backendUrl}/api/product-collections`, {cache: 'no-store'});
          const collData = await collResponse.json();
          setCollections(collData.collections || []);
          
          console.log(`[Catalog] Collection-scoped loaded: MT=${data.mounting_types?.length}, Families=${data.families?.length}`);
        } else {
          // Global filters (no collection selected)
          console.log('[Catalog] Fetching global filters');
          
          const [mtRes, catRes, collRes, appRes, filtRes] = await Promise.all([
            fetch(`${backendUrl}/api/mounting-types`, {cache: 'no-store'}),
            fetch(`${backendUrl}/api/product-categories`, {cache: 'no-store'}),
            fetch(`${backendUrl}/api/product-collections`, {cache: 'no-store'}),
            fetch(`${backendUrl}/api/applications`, {cache: 'no-store'}),
            fetch(`${backendUrl}/api/product-filters`, {cache: 'no-store'})
          ]);
          
          const [mtData, catData, collData, appData, filtData] = await Promise.all([
            mtRes.json(),
            catRes.json(),
            collRes.json(),
            appRes.json(),
            filtRes.json()
          ]);
          
          setMountingTypes(mtData.mounting_types || []);
          setProductCategories(catData.categories || []);
          setCollections(collData.collections || []);
          setApplications(appData.applications || []);
          setFamilies(filtData.families || []);
          setCctOptions(filtData.cct_options || []);
          setColors(filtData.colors || []);
          setIpRatings(filtData.ip_ratings || []);
          setWattageOptions(filtData.wattage_options || []);
          setLumenOptions(filtData.lumen_options || []);
        }
      } catch (error) {
        console.error('Failed to fetch filters:', error);
        toast.error('Failed to load filters');
      }
    };
    fetchFilters();
  }, [searchParams.get('collection')]);

  // Fetch products when filters change
  useEffect(() => {
    const fetchProducts = async () => {
      setLoading(true);
      try {
        const backendUrl = import.meta.env.REACT_APP_BACKEND_URL || process.env.REACT_APP_BACKEND_URL;
        const params = new URLSearchParams();
        params.append('page', page);
        params.append('limit', perPage);

        if (selectedMountingType) params.append('mounting_type', selectedMountingType);
        if (selectedCategory) params.append('category', selectedCategory);
        if (searchQuery) params.append('search', searchQuery);
        
        selectedCollections.forEach(c => params.append('collection', c));
        selectedApplications.forEach(a => params.append('application', a));
        selectedFamilies.forEach(f => params.append('family', f));
        selectedCCTs.forEach(cct => params.append('cct', cct));
        selectedColors.forEach(col => params.append('color', col));
        selectedIpRatings.forEach(ip => params.append('ip_rating', ip));
        selectedWattages.forEach(w => params.append('wattage', w));
        selectedLumens.forEach(l => params.append('lumen', l));

        const response = await fetch(`${backendUrl}/api/product-catalog?${params.toString()}`, {
          cache: 'no-store'
        });
        const data = await response.json();
        setProducts(data.products || []);
        setTotal(data.total || 0);
      } catch (error) {
        console.error('Failed to fetch products:', error);
        toast.error('Failed to load products');
        setProducts([]);
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, [selectedMountingType, selectedCategory, selectedCollections, selectedApplications, selectedFamilies, selectedCCTs, selectedColors, selectedIpRatings, selectedWattages, selectedLumens, searchQuery, page, perPage]);

  // Update URL params when filters change
  useEffect(() => {
    const params = new URLSearchParams();
    
    if (selectedMountingType) params.set('mounting_type', selectedMountingType);
    if (selectedCategory) params.set('category', selectedCategory); // NEW
    if (searchQuery) params.set('search', searchQuery);
    if (sortBy !== 'name') params.set('sort', sortBy);
    if (page > 1) params.set('page', page.toString());
    if (perPage !== 24) params.set('per_page', perPage.toString());
    
    selectedCollections.forEach(c => params.append('collection', c));
    selectedApplications.forEach(a => params.append('application', a));
    selectedFamilies.forEach(f => params.append('family', f));
    selectedCCTs.forEach(cct => params.append('cct', cct));
    selectedColors.forEach(col => params.append('color', col));
    selectedIpRatings.forEach(ip => params.append('ip_rating', ip));
    selectedWattages.forEach(w => params.append('wattage', w));
    selectedLumens.forEach(l => params.append('lumen', l));

    setSearchParams(params, { replace: true });
  }, [selectedMountingType, selectedCategory, selectedCollections, selectedApplications, selectedFamilies, selectedCCTs, selectedColors, selectedIpRatings, selectedWattages, selectedLumens, searchQuery, sortBy, page, setSearchParams]);

  // Active filters count
  const activeFiltersCount = useMemo(() => {
    let count = 0;
    if (selectedMountingType) count++;
    if (selectedCategory) count++; // NEW
    count += selectedCollections.length;
    count += selectedApplications.length;
    count += selectedFamilies.length;
    count += selectedCCTs.length;
    count += selectedColors.length;
    count += selectedIpRatings.length;
    count += selectedWattages.length;
    count += selectedLumens.length;
    return count;
  }, [selectedMountingType, selectedCategory, selectedCollections, selectedApplications, selectedFamilies, selectedCCTs, selectedColors, selectedIpRatings, selectedWattages, selectedLumens]);

  // Clear all filters
  const clearAllFilters = () => {
    setSelectedMountingType('');
    setSelectedCategory(''); // NEW
    setSelectedCollections([]);
    setSelectedApplications([]);
    setSelectedFamilies([]);
    setSelectedCCTs([]);
    setSelectedColors([]);
    setSelectedIpRatings([]);
    setSelectedWattages([]);
    setSelectedLumens([]);
    setSearchQuery('');
    setPage(1);
  };

  // Remove single filter chip
  const removeFilter = (type, value) => {
    switch (type) {
      case 'mounting_type':
        setSelectedMountingType('');
        break;
      case 'collection':
        setSelectedCollections(prev => prev.filter(c => c !== value));
        break;
      case 'application':
        setSelectedApplications(prev => prev.filter(a => a !== value));
        break;
      case 'family':
        setSelectedFamilies(prev => prev.filter(f => f !== value));
        break;
      case 'cct':
        setSelectedCCTs(prev => prev.filter(c => c !== value));
        break;
      case 'color':
        setSelectedColors(prev => prev.filter(c => c !== value));
        break;
      case 'ip_rating':
        setSelectedIpRatings(prev => prev.filter(ip => ip !== value));
        break;
      case 'wattage':
        setSelectedWattages(prev => prev.filter(w => w !== value));
        break;
      case 'lumen':
        setSelectedLumens(prev => prev.filter(l => l !== value));
        break;
    }
    setPage(1);
  };

  // Copy current view link
  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    toast.success('Link copied to clipboard');
  };

  // Filtered families for search
  const filteredFamilies = useMemo(() => {
    if (!familySearch) return families;
    return families.filter(f => 
      f.toLowerCase().includes(familySearch.toLowerCase())
    );
  }, [families, familySearch]);

  // Pagination
  const totalPages = Math.ceil(total / perPage);

  // Filter Sidebar Component
  const FilterSidebar = ({ isMobile = false }) => (
    <div className="space-y-6">
      {/* Mounting Type - Single Select */}
      <Accordion type="multiple" defaultValue={['mounting', 'collection', 'application', 'cct', 'wattage', 'lumens']} className="w-full">
        <AccordionItem value="mounting">
          <AccordionTrigger className="text-sm font-medium">
            1. Mounting Type {selectedMountingType && <Badge variant="secondary" className="ml-2">1</Badge>}
          </AccordionTrigger>
          <AccordionContent>
            <RadioGroup value={selectedMountingType} onValueChange={(value) => {
              setSelectedMountingType(value);
              setPage(1);
            }}>
              <div className="flex items-center space-x-2 py-2">
                <RadioGroupItem value="" id="mounting-all" />
                <Label htmlFor="mounting-all" className="flex-1 cursor-pointer text-sm">
                  All Types
                </Label>
              </div>
              {mountingTypes.map((mt) => (
                <div key={mt.slug} className="flex items-center justify-between space-x-2 py-2" data-testid={`filter-option-mounting-type-${mt.slug}`}>
                  <div className="flex items-center space-x-2 flex-1">
                    <RadioGroupItem value={mt.slug} id={`mt-${mt.slug}`} />
                    <Label htmlFor={`mt-${mt.slug}`} className="cursor-pointer text-sm flex-1">
                      {mt.name}
                    </Label>
                  </div>
                  <Badge variant="outline" className="text-xs">{mt.product_count || 0}</Badge>
                </div>
              ))}
            </RadioGroup>
          </AccordionContent>
        </AccordionItem>

          {/* Product Category - Radio Select (NEW: WHAT the product is) */}
          <AccordionItem value="category">
            <AccordionTrigger className="text-sm font-medium">
              1b. Product Type {selectedCategory && <Badge variant="secondary" className="ml-2">1</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <RadioGroup value={selectedCategory} onValueChange={(value) => {
                setSelectedCategory(value);
                setPage(1);
              }}>
                <div className="flex items-center space-x-2 py-2">
                  <RadioGroupItem value="" id="category-all" />
                  <Label htmlFor="category-all" className="flex-1 cursor-pointer text-sm">
                    All Types
                  </Label>
                </div>
                <ScrollArea className="h-[300px]">
                  {productCategories.map((cat) => (
                    <div key={cat.slug} className="flex items-center justify-between space-x-2 py-2" data-testid={`filter-option-category-${cat.slug}`}>
                      <div className="flex items-center space-x-2 flex-1">
                        <RadioGroupItem value={cat.slug} id={`cat-${cat.slug}`} />
                        <Label htmlFor={`cat-${cat.slug}`} className="cursor-pointer text-sm flex-1">
                          {cat.name}
                        </Label>
                      </div>
                      <Badge variant="outline" className="text-xs">{cat.product_count || 0}</Badge>
                    </div>
                  ))}
                </ScrollArea>
              </RadioGroup>
            </AccordionContent>
          </AccordionItem>


        {/* Collection - Multi Select */}
        <AccordionItem value="collection">
          <AccordionTrigger className="text-sm font-medium">
            2. Collection {selectedCollections.length > 0 && <Badge variant="secondary" className="ml-2">{selectedCollections.length}</Badge>}
          </AccordionTrigger>
          <AccordionContent>
            <ScrollArea className="h-[240px]">
              {collections.map((col) => (
                <div key={col.slug} className="flex items-center justify-between space-x-2 py-2" data-testid={`filter-option-collection-${col.slug}`}>
                  <div className="flex items-center space-x-2 flex-1">
                    <Checkbox
                      id={`col-${col.slug}`}
                      checked={selectedCollections.includes(col.slug)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedCollections([...selectedCollections, col.slug]);
                        } else {
                          setSelectedCollections(selectedCollections.filter(c => c !== col.slug));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`col-${col.slug}`} className="cursor-pointer text-sm flex-1">
                      {col.name}
                    </Label>
                  </div>
                  <Badge variant="outline" className="text-xs">{col.product_count || 0}</Badge>
                </div>
              ))}
            </ScrollArea>
          </AccordionContent>
        </AccordionItem>

        {/* Application - Multi Select */}
        <AccordionItem value="application">
          <AccordionTrigger className="text-sm font-medium">
            3. Application {selectedApplications.length > 0 && <Badge variant="secondary" className="ml-2">{selectedApplications.length}</Badge>}
          </AccordionTrigger>
          <AccordionContent>
            <ScrollArea className="h-[200px]">
              {applications.map((app) => (
                <div key={app.slug} className="flex items-center justify-between space-x-2 py-2" data-testid={`filter-option-application-${app.slug}`}>
                  <div className="flex items-center space-x-2 flex-1">
                    <Checkbox
                      id={`app-${app.slug}`}
                      checked={selectedApplications.includes(app.slug)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedApplications([...selectedApplications, app.slug]);
                        } else {
                          setSelectedApplications(selectedApplications.filter(a => a !== app.slug));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`app-${app.slug}`} className="cursor-pointer text-sm flex-1">
                      {app.name}
                    </Label>
                  </div>
                  <Badge variant="outline" className="text-xs">{app.product_count || 0}</Badge>
                </div>
              ))}
            </ScrollArea>
          </AccordionContent>
        </AccordionItem>

        {/* Family - Multi Select with Search */}
        {families.length > 0 && (
          <AccordionItem value="family">
            <AccordionTrigger className="text-sm font-medium">
              4. Family {selectedFamilies.length > 0 && <Badge variant="secondary" className="ml-2">{selectedFamilies.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <Input
                placeholder="Search families..."
                value={familySearch}
                onChange={(e) => setFamilySearch(e.target.value)}
                className="mb-3"
              />
              <ScrollArea className="h-[240px]">
                {filteredFamilies.map((fam) => (
                  <div key={fam} className="flex items-center space-x-2 py-2">
                    <Checkbox
                      id={`fam-${fam}`}
                      checked={selectedFamilies.includes(fam)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedFamilies([...selectedFamilies, fam]);
                        } else {
                          setSelectedFamilies(selectedFamilies.filter(f => f !== fam));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`fam-${fam}`} className="cursor-pointer text-sm flex-1">
                      {fam}
                    </Label>
                  </div>
                ))}
                {filteredFamilies.length === 0 && (
                  <p className="text-sm text-muted-foreground py-4">No families found</p>
                )}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}

        {/* Advanced Filters Section */}
        {(cctOptions.length > 0 || colors.length > 0 || ipRatings.length > 0) && (
          <>
            <Separator className="my-4" />
            <div className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-3">
              Advanced Filters
            </div>
          </>
        )}

        {/* CCT - Multi Select */}
        {cctOptions.length > 0 && (
          <AccordionItem value="cct">
            <AccordionTrigger className="text-sm font-medium">
              Color Temperature {selectedCCTs.length > 0 && <Badge variant="secondary" className="ml-2">{selectedCCTs.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <ScrollArea className="h-[240px]">
                {cctOptions.map((cct) => (
                  <div key={cct} className="flex items-center space-x-2 py-2" data-testid={`filter-option-cct-${cct}`}>
                    <Checkbox
                      id={`cct-${cct}`}
                      checked={selectedCCTs.includes(cct)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedCCTs([...selectedCCTs, cct]);
                        } else {
                          setSelectedCCTs(selectedCCTs.filter(c => c !== cct));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`cct-${cct}`} className="cursor-pointer text-sm flex-1">
                      {cct}
                    </Label>
                  </div>
                ))}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}

        {/* Colors - Multi Select */}
        {colors.length > 0 && (
          <AccordionItem value="colors">
            <AccordionTrigger className="text-sm font-medium">
              Color {selectedColors.length > 0 && <Badge variant="secondary" className="ml-2">{selectedColors.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <ScrollArea className="h-[200px]">
                {colors.map((color) => (
                  <div key={color} className="flex items-center space-x-2 py-2">
                    <Checkbox
                      id={`color-${color}`}
                      checked={selectedColors.includes(color)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedColors([...selectedColors, color]);
                        } else {
                          setSelectedColors(selectedColors.filter(c => c !== color));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`color-${color}`} className="cursor-pointer text-sm flex-1">
                      {color}
                    </Label>
                  </div>
                ))}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}

        {/* IP Rating - Multi Select */}
        {ipRatings.length > 0 && (
          <AccordionItem value="ip_rating">
            <AccordionTrigger className="text-sm font-medium">
              IP Rating {selectedIpRatings.length > 0 && <Badge variant="secondary" className="ml-2">{selectedIpRatings.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <ScrollArea className="h-[200px]">
                {ipRatings.map((ip) => (
                  <div key={ip} className="flex items-center space-x-2 py-2">
                    <Checkbox
                      id={`ip-${ip}`}
                      checked={selectedIpRatings.includes(ip)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedIpRatings([...selectedIpRatings, ip]);
                        } else {
                          setSelectedIpRatings(selectedIpRatings.filter(i => i !== ip));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`ip-${ip}`} className="cursor-pointer text-sm flex-1">
                      {ip}
                    </Label>
                  </div>
                ))}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}

        {/* Wattage - Multi Select */}
        {wattageOptions.length > 0 && (
          <AccordionItem value="wattage">
            <AccordionTrigger className="text-sm font-medium">
              Wattage {selectedWattages.length > 0 && <Badge variant="secondary" className="ml-2">{selectedWattages.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <ScrollArea className="h-[240px]">
                {wattageOptions.map((watt) => (
                  <div key={watt} className="flex items-center space-x-2 py-2" data-testid={`filter-option-wattage-${watt}`}>
                    <Checkbox
                      id={`watt-${watt}`}
                      checked={selectedWattages.includes(watt)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedWattages([...selectedWattages, watt]);
                        } else {
                          setSelectedWattages(selectedWattages.filter(w => w !== watt));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`watt-${watt}`} className="cursor-pointer text-sm flex-1">
                      {watt}W
                    </Label>
                  </div>
                ))}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}

        {/* Lumens - Multi Select */}
        {lumenOptions.length > 0 && (
          <AccordionItem value="lumens">
            <AccordionTrigger className="text-sm font-medium">
              Lumens {selectedLumens.length > 0 && <Badge variant="secondary" className="ml-2">{selectedLumens.length}</Badge>}
            </AccordionTrigger>
            <AccordionContent>
              <ScrollArea className="h-[240px]">
                {lumenOptions.map((lumen) => (
                  <div key={lumen} className="flex items-center space-x-2 py-2" data-testid={`filter-option-lumen-${lumen}`}>
                    <Checkbox
                      id={`lumen-${lumen}`}
                      checked={selectedLumens.includes(lumen)}
                      onCheckedChange={(checked) => {
                        if (checked) {
                          setSelectedLumens([...selectedLumens, lumen]);
                        } else {
                          setSelectedLumens(selectedLumens.filter(l => l !== lumen));
                        }
                        setPage(1);
                      }}
                    />
                    <Label htmlFor={`lumen-${lumen}`} className="cursor-pointer text-sm flex-1">
                      {lumen} lm
                    </Label>
                  </div>
                ))}
              </ScrollArea>
            </AccordionContent>
          </AccordionItem>
        )}
      </Accordion>

      {/* Clear All Button */}
      {activeFiltersCount > 0 && (
        <Button
          variant="outline"
          onClick={clearAllFilters}
          className="w-full"
          data-testid="catalog-clear-filters-button"
        >
          Clear All Filters
        </Button>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-background mt-[72px]">
      {/* Header */}
      <div className="border-b bg-muted/30">
        <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-8">
          <h1 className="text-4xl sm:text-5xl font-bold mb-2">Product Catalog</h1>
          <p className="text-sm text-muted-foreground">
            Find luminaires by mounting, collection, application, or family — all paths lead to the same spec sheets
          </p>
        </div>
      </div>

      {/* Utility Bar */}
      <div className="border-b bg-background sticky top-[72px] z-40">
        <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-4">
          <div className="flex flex-col sm:flex-row gap-3 sm:items-center sm:justify-between">
            {/* Search */}
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Search products..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
                data-testid="catalog-search-input"
              />
            </div>

            {/* Sort & Filter */}
            <div className="flex gap-2">
              {/* Products per page */}
              <Select value={perPage.toString()} onValueChange={(val) => { setPerPage(parseInt(val)); setPage(1); }}>
                <SelectTrigger className="w-[120px]" data-testid="catalog-per-page-select">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="24">24 items</SelectItem>
                  <SelectItem value="30">30 items</SelectItem>
                  <SelectItem value="60">60 items</SelectItem>
                  <SelectItem value="100">100 items</SelectItem>
                </SelectContent>
              </Select>

              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-[140px]" data-testid="catalog-sort-select">
                  <ArrowUpDown className="w-4 h-4 mr-2" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="name">Name</SelectItem>
                  <SelectItem value="newest">Newest</SelectItem>
                  <SelectItem value="popular">Popular</SelectItem>
                </SelectContent>
              </Select>

              {/* Mobile Filter Button */}
              <Sheet open={mobileFiltersOpen} onOpenChange={setMobileFiltersOpen}>
                <SheetTrigger asChild>
                  <Button variant="outline" className="lg:hidden" data-testid="catalog-open-filters-button">
                    <Filter className="w-4 h-4 mr-2" />
                    Filters {activeFiltersCount > 0 && `(${activeFiltersCount})`}
                  </Button>
                </SheetTrigger>
                <SheetContent side="left" className="w-[300px] sm:w-[400px]">
                  <SheetHeader>
                    <SheetTitle>Filters</SheetTitle>
                  </SheetHeader>
                  <div className="mt-6">
                    <FilterSidebar isMobile={true} />
                  </div>
                  <SheetClose asChild>
                    <Button className="w-full mt-6">Apply Filters</Button>
                  </SheetClose>
                </SheetContent>
              </Sheet>

              <Button variant="outline" size="icon" onClick={copyLink} title="Copy link">
                <Copy className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Common Horizontal Filters (Family, CCT) - Only show when collection is selected */}
      {selectedCollections.length > 0 && (families.length > 0 || cctOptions.length > 0) && (
        <div className="border-b bg-background">
          <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-4">
            
            {/* Family Filter */}
            {families.length > 0 && families.length <= 30 && (
              <div className="mb-4">
                <h3 className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-3">Product Family</h3>
                <ScrollArea className="w-full">
                  <div className="flex gap-2 pb-2">
                    {families.map((family) => (
                      <Button
                        key={family}
                        variant={selectedFamilies.includes(family) ? "default" : "outline"}
                        size="sm"
                        onClick={() => {
                          if (selectedFamilies.includes(family)) {
                            setSelectedFamilies(selectedFamilies.filter(f => f !== family));
                          } else {
                            setSelectedFamilies([...selectedFamilies, family]);
                          }
                          setPage(1);
                        }}
                        className="whitespace-nowrap"
                        data-testid={`family-filter-${family.toLowerCase().replace(/\s+/g, '-')}`}
                      >
                        {family}
                      </Button>
                    ))}
                  </div>
                </ScrollArea>
              </div>
            )}

            {/* CCT Filter */}
            {cctOptions.length > 0 && cctOptions.length <= 25 && (
              <div>
                <h3 className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-3">Color Temperature (CCT)</h3>
                <div className="flex gap-2 flex-wrap">
                  {cctOptions.map((cct) => (
                    <Button
                      key={cct}
                      variant={selectedCCTs.includes(cct) ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        if (selectedCCTs.includes(cct)) {
                          setSelectedCCTs(selectedCCTs.filter(c => c !== cct));
                        } else {
                          setSelectedCCTs([...selectedCCTs, cct]);
                        }
                        setPage(1);
                      }}
                      className="whitespace-nowrap"
                      data-testid={`cct-filter-${cct.toLowerCase().replace(/[^a-z0-9]/g, '-')}`}
                    >
                      {cct}
                    </Button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Active Filters Chips */}
      {activeFiltersCount > 0 && (
        <div className="border-b bg-muted/20">
          <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-3">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-sm text-muted-foreground">Active filters:</span>
              {selectedMountingType && (
                <Badge variant="secondary" className="gap-1" data-testid={`active-filter-chip-mounting-type-${selectedMountingType}`}>
                  {mountingTypes.find(mt => mt.slug === selectedMountingType)?.name}
                  <button
                    onClick={() => removeFilter('mounting_type')}
                    className="ml-1 hover:bg-muted rounded-full"
                    data-testid="active-filter-chip-remove-button"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              )}

              {selectedCollections.map(slug => (
                <Badge key={slug} variant="secondary" className="gap-1">
                  {collections.find(c => c.slug === slug)?.name}
                  <button
                    onClick={() => removeFilter('collection', slug)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedApplications.map(slug => (
                <Badge key={slug} variant="secondary" className="gap-1">
                  {applications.find(a => a.slug === slug)?.name}
                  <button
                    onClick={() => removeFilter('application', slug)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedFamilies.map(fam => (
                <Badge key={fam} variant="secondary" className="gap-1">
                  {fam}
                  <button
                    onClick={() => removeFilter('family', fam)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedCCTs.map(cct => (
                <Badge key={cct} variant="secondary" className="gap-1">
                  {cct}
                  <button
                    onClick={() => removeFilter('cct', cct)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedColors.map(color => (
                <Badge key={color} variant="secondary" className="gap-1">
                  {color}
                  <button
                    onClick={() => removeFilter('color', color)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedIpRatings.map(ip => (
                <Badge key={ip} variant="secondary" className="gap-1">
                  IP{ip}
                  <button
                    onClick={() => removeFilter('ip_rating', ip)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedWattages.map(watt => (
                <Badge key={watt} variant="secondary" className="gap-1">
                  {watt}W
                  <button
                    onClick={() => removeFilter('wattage', watt)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              {selectedLumens.map(lumen => (
                <Badge key={lumen} variant="secondary" className="gap-1">
                  {lumen} lm
                  <button
                    onClick={() => removeFilter('lumen', lumen)}
                    className="ml-1 hover:bg-muted rounded-full"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </Badge>
              ))}

              <Button
                variant="ghost"
                size="sm"
                onClick={clearAllFilters}
                className="ml-auto text-xs"
              >
                Clear all
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="max-w-[1320px] mx-auto px-4 sm:px-6 py-8">
        <div className="grid grid-cols-12 gap-6">
          {/* Desktop Sidebar */}
          <div className="hidden lg:block col-span-3">
            <div className="sticky top-[200px]">
              <Card className="p-4 max-h-[calc(100vh-220px)] overflow-y-auto">
                <FilterSidebar />
              </Card>
            </div>
          </div>

          {/* Product Grid */}
          <div className="col-span-12 lg:col-span-9">
            {/* Results Count */}
            <div className="flex items-center justify-between mb-6">
              <p className="text-sm text-muted-foreground" data-testid="catalog-results-count">
                {loading ? 'Loading...' : `${total} products found`}
              </p>
            </div>

            {/* Loading State */}
            {loading && (
              <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4">
                {[...Array(8)].map((_, i) => (
                  <Card key={i} className="overflow-hidden">
                    <Skeleton className="h-48 w-full" />
                    <CardContent className="p-4">
                      <Skeleton className="h-4 w-3/4 mb-2" />
                      <Skeleton className="h-3 w-1/2" />
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {/* Empty State */}
            {!loading && products.length === 0 && (
              <Card className="p-12 text-center">
                <Package className="w-16 h-16 mx-auto mb-4 text-muted-foreground opacity-50" />
                <h3 className="text-lg font-semibold mb-2">No products found</h3>
                <p className="text-sm text-muted-foreground mb-6">
                  {activeFiltersCount > 0
                    ? "Try adjusting your filters to see more results"
                    : "No products available at the moment"}
                </p>
                {activeFiltersCount > 0 && (
                  <Button onClick={clearAllFilters} variant="outline">
                    Clear all filters
                  </Button>
                )}
              </Card>
            )}

            {/* Product Grid */}
            {!loading && products.length > 0 && (
              <>
                <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-5">
                  {products.map((product) => (
                    <Link
                      key={product.product_id}
                      to={getProductUrl(product)}
                      data-testid="product-card"
                    >
                      <Card className="overflow-hidden hover:shadow-lg transition-shadow duration-200 h-full">
                        <div className="aspect-[4/3] bg-muted relative overflow-hidden">
                          {product.images?.[0] ? (
                            <img
                              src={product.images[0]}
                              alt={product.name}
                              className="w-full h-full object-cover"
                            />
                          ) : (
                            <div className="w-full h-full flex items-center justify-center">
                              <Package className="w-12 h-12 text-muted-foreground" />
                            </div>
                          )}
                        </div>
                        <CardContent className="p-4">
                          <h3 className="font-semibold text-sm mb-1 line-clamp-2">{product.name}</h3>
                          <p className="text-xs text-muted-foreground mb-3">{product.family}</p>
                          <div className="flex gap-1 flex-wrap">
                            {product.sku && (
                              <Badge variant="outline" className="text-xs">
                                {product.sku}
                              </Badge>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    </Link>
                  ))}
                </div>

                {/* Pagination */}
                {totalPages > 1 && (
                  <div className="flex items-center justify-center gap-2 mt-8">
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => setPage(p => Math.max(1, p - 1))}
                      disabled={page === 1}
                      data-testid="catalog-pagination-prev"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </Button>
                    
                    <div className="flex items-center gap-1">
                      {[...Array(Math.min(5, totalPages))].map((_, i) => {
                        const pageNum = i + 1;
                        return (
                          <Button
                            key={pageNum}
                            variant={page === pageNum ? "default" : "outline"}
                            size="sm"
                            onClick={() => setPage(pageNum)}
                          >
                            {pageNum}
                          </Button>
                        );
                      })}
                      {totalPages > 5 && <span className="px-2">...</span>}
                    </div>

                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                      disabled={page === totalPages}
                      data-testid="catalog-pagination-next"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </Button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
