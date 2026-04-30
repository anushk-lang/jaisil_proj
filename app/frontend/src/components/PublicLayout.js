import React, { useState, useEffect, useMemo } from 'react';
import Logo from './Logo';
import ProductsMegaMenuProfessional from './ProductsMegaMenuProfessional';
import GlobalSearch from './GlobalSearch';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Sheet, SheetContent, SheetTrigger, SheetTitle } from './ui/sheet';
import { Separator } from './ui/separator';
import { Search, Menu, X, ArrowRight } from 'lucide-react';
import StickyMobileCTA from './StickyMobileCTA';

const navLinks = [
  { label: 'Collections', path: '/collections' },
  { label: 'Applications', path: '/applications' },
  { label: 'Systems', path: '/systems' },
  { label: 'Projects', path: '/projects' },
];

const menuLinks = [
  { label: 'Products', path: '/products' },
  { label: 'Collections', path: '/collections' },
  { label: 'Applications', path: '/applications' },
  { label: 'Systems', path: '/systems' },
  { label: 'Projects', path: '/projects' },
  { label: 'Catalogues & Brochures', path: '/catalogues' },
  { label: 'Company', path: '/company' },
  { label: 'Contact', path: '/contact' },
  { label: 'Downloads', path: '/downloads' },
];

export default function PublicLayout() {
  const [scrolled, setScrolled] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();

  // Determine which pages show the sticky CTA bar
  const showStickyCTA = useMemo(() => {
    const path = location.pathname;
    return path.startsWith('/collections') || path.startsWith('/products') || 
           path.startsWith('/systems') || path.startsWith('/applications') ||
           path.startsWith('/configurator');
  }, [location.pathname]);

  const pageContext = useMemo(() => location.pathname.split('/').filter(Boolean).join(' > '), [location.pathname]);

  // Determine if header should use dark mode styling
  // Always use dark mode on pages with white backgrounds
  const pagesWithWhiteBackground = ['/products', '/products/catalog', '/collections', '/applications', '/systems', '/configurator', '/downloads', '/projects', '/news', '/company'];
  
  // Check if current path is a collection or family page (/:collection or /:collection/:family)
  const pathSegments = location.pathname.split('/').filter(Boolean);
  const isCollectionOrFamilyPage = pathSegments.length >= 1 && !pagesWithWhiteBackground.some(path => location.pathname.startsWith(path));
  
  const forceDarkHeader = pagesWithWhiteBackground.some(path => location.pathname.startsWith(path)) || isCollectionOrFamilyPage;
  const headerDarkMode = scrolled || forceDarkHeader;

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', onScroll);
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  useEffect(() => {
    setMobileOpen(false);
    setSearchOpen(false);
  }, [location.pathname]);

  // Cmd/Ctrl+K to open search
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setSearchOpen(true);
      }
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div className="min-h-screen bg-background overflow-x-hidden">
      {/* Global Search Overlay */}
      <GlobalSearch isOpen={searchOpen} onClose={() => setSearchOpen(false)} darkMode={headerDarkMode} />

      {/* Header - Minimal flat design */}
      <header
        className={`fixed top-0 left-0 right-0 z-50 transition-colors duration-300 ${
          headerDarkMode
            ? 'bg-background border-b border-border'
            : 'bg-transparent'
        }`}
        data-testid="public-header"
      >
        <div className="max-w-[1600px] mx-auto px-4 md:px-6 lg:px-12">
          <div className="flex items-center justify-between h-[72px]">
            {/* Logo - SVG, BIGGER & PROMINENT - Reduced 20% */}
            <Link to="/" className="flex items-center" data-testid="public-header-logo-link">
              <Logo 
                variant={headerDarkMode ? 'black' : 'white'} 
                className="h-8 sm:h-10 md:h-11 w-auto"
              />
            </Link>

            {/* Desktop Nav - Minimal uppercase */}
            <nav className="hidden lg:flex items-center gap-10">
              <ProductsMegaMenuProfessional isScrolled={headerDarkMode} />
              {navLinks.map(link => (
                <Link
                  key={link.path}
                  to={link.path}
                  className={`text-[12px] uppercase tracking-[0.14em] font-display transition-colors ${
                    headerDarkMode
                      ? (location.pathname === link.path ? 'text-foreground' : 'text-muted-foreground hover:text-foreground')
                      : 'text-white hover:text-gray-300'
                  }`}
                  data-testid={`nav-link-${link.label.toLowerCase()}`}
                >
                  {link.label}
                </Link>
              ))}
            </nav>

            {/* Actions */}
            <div className="flex items-center gap-1 sm:gap-3 shrink-0">
              {/* Search */}
              <button
                onClick={() => setSearchOpen(true)}
                className={`p-2 transition-colors ${
                  headerDarkMode 
                    ? 'text-muted-foreground hover:text-foreground' 
                    : 'text-white hover:text-gray-300'
                }`}
                data-testid="public-header-search-button"
              >
                <Search className="w-5 h-5" />
              </button>

              {/* Hamburger Menu — always visible */}
              <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
                <SheetTrigger asChild>
                  <button 
                    className={`p-2 rounded-md transition-colors ${
                      headerDarkMode 
                        ? 'text-foreground hover:bg-muted' 
                        : 'text-white hover:bg-white/10'
                    }`} 
                    data-testid="public-header-menu-button"
                    aria-label="Open menu"
                  >
                    <Menu className="w-5 h-5" />
                  </button>
                </SheetTrigger>
                <SheetContent side="right" className="w-80 sm:w-96 p-0" aria-describedby={undefined}>
                  <SheetTitle className="sr-only">Navigation Menu</SheetTitle>
                  <div className="flex flex-col h-full">
                    <div className="p-6 pb-4">
                      <Logo variant="black" className="h-7 w-auto" />
                    </div>
                    <Separator />
                    <nav className="flex-1 py-4">
                      {menuLinks.map(link => (
                        <Link
                          key={link.path}
                          to={link.path}
                          className={`block px-6 py-3 text-[13px] uppercase tracking-[0.12em] transition-colors hover:bg-gray-50 ${
                            location.pathname === link.path ? 'text-black font-semibold' : 'text-gray-500'
                          }`}
                          style={{ fontFamily: 'Satoshi, system-ui' }}
                          onClick={() => setMobileOpen(false)}
                          data-testid={`menu-link-${link.label.toLowerCase().replace(/\s+/g, '-')}`}
                        >
                          {link.label}
                        </Link>
                      ))}
                    </nav>
                    <Separator />
                    <div className="p-6">
                      <Link to="/products/catalog" onClick={() => setMobileOpen(false)}>
                        <Button className="w-full rounded-none uppercase tracking-wider text-xs h-11" style={{ letterSpacing: '0.12em' }}>
                          Browse Full Catalog <ArrowRight className="w-4 h-4 ml-2" />
                        </Button>
                      </Link>
                    </div>
                  </div>
                </SheetContent>
              </Sheet>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main>
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-border bg-card mt-20 pb-16 xl:pb-0">
        <div className="max-w-[1400px] mx-auto px-4 md:px-6 lg:px-10 py-12 md:py-16">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6 md:gap-8">
            <div className="col-span-2 md:col-span-1">
              <div className="mb-3">
                <Logo variant="black" className="h-9 w-auto" />
              </div>
              <p className="text-xs text-muted-foreground leading-relaxed pr-4">
                Specification-grade LED lighting solutions for architects, designers, and specifiers worldwide.
              </p>
            </div>
            <div>
              <h4 className="text-xs font-semibold mb-3">Products</h4>
              <ul className="space-y-2 text-xs text-muted-foreground">
                <li><Link to="/products/catalog" className="hover:text-foreground transition-colors">All Products</Link></li>
                <li><Link to="/collections" className="hover:text-foreground transition-colors">Collections</Link></li>
                <li><Link to="/applications" className="hover:text-foreground transition-colors">Applications</Link></li>
                <li><Link to="/configurator" className="hover:text-foreground transition-colors">Configurator</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="text-xs font-semibold mb-3">Company</h4>
              <ul className="space-y-2 text-xs text-muted-foreground">
                <li><Link to="/company" className="hover:text-foreground transition-colors">About Us</Link></li>
                <li><Link to="/contact" className="hover:text-foreground transition-colors">Contact</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="text-xs font-semibold mb-3">Resources</h4>
              <ul className="space-y-2 text-xs text-muted-foreground">
                <li><Link to="/catalogues" className="hover:text-foreground transition-colors">Brochures & Catalogues</Link></li>
                <li><Link to="/downloads" className="hover:text-foreground transition-colors">Downloads</Link></li>
                <li><Link to="/news" className="hover:text-foreground transition-colors">News</Link></li>
                <li><Link to="/admin/login" className="hover:text-foreground transition-colors">Admin Portal</Link></li>
              </ul>
            </div>
          </div>
          <Separator className="my-6" />
          <p className="text-[10px] text-muted-foreground text-center">
            &copy; {new Date().getFullYear()} <span style={{fontWeight: 300}}>Lumi</span><span style={{fontWeight: 700}}>bright</span>. All rights reserved. Inspired by light.
          </p>
        </div>
      </footer>

      {/* Sticky Mobile CTA Bar — Product/Collection/Systems pages */}
      {showStickyCTA && <StickyMobileCTA pageContext={pageContext} />}
    </div>
  );
}
