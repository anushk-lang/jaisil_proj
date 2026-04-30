import React, { lazy, Suspense, useState, useEffect, createContext, useContext } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { HelmetProvider } from 'react-helmet-async';
import { Toaster } from './components/ui/sonner';
import api from './lib/api';
import './App.css';

// Layout shells loaded eagerly (needed for every route)
import PublicLayout from './components/PublicLayout';
import AdminShell from './components/AdminShell';
import AuraChat from './components/AuraChatFinal';

// Lazy-loaded Admin pages
const Login = lazy(() => import('./pages/Login'));
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Products = lazy(() => import('./pages/Products'));
const ProductEditor = lazy(() => import('./pages/ProductEditor'));
const ImportJobs = lazy(() => import('./pages/ImportJobs'));
const AIGeneration = lazy(() => import('./pages/AIGeneration'));
const Brands = lazy(() => import('./pages/Brands'));
const MountingTypes = lazy(() => import('./pages/MountingTypesEnhanced'));
const ApplicationsManagement = lazy(() => import('./pages/ApplicationsManagementEnhanced'));
const ProjectsManagement = lazy(() => import('./pages/ProjectsManagement'));
const ProjectEditor = lazy(() => import('./pages/ProjectEditor'));
const DownloadsManagement = lazy(() => import('./pages/DownloadsManagement'));
const NewsManagement = lazy(() => import('./pages/NewsManagement'));
const NewsEditor = lazy(() => import('./pages/NewsEditor'));
const ManualReviewDashboard = lazy(() => import('./pages/admin/ManualReviewDashboard'));
const NightlyAuditViewer = lazy(() => import('./pages/admin/NightlyAuditViewer'));
const DatasheetManager = lazy(() => import('./pages/admin/DatasheetManager'));
const PublishGatesManager = lazy(() => import('./pages/admin/PublishGatesManager'));
const TaxonomyProtection = lazy(() => import('./pages/admin/TaxonomyProtection'));
const CanonicalValidation = lazy(() => import('./pages/admin/CanonicalValidation'));
const DataAuditDownload = lazy(() => import('./pages/admin/DataAuditDownload'));

// Lazy-loaded Public pages
const PublicHome = lazy(() => import('./pages/public/Home'));
const ProductsLandingPage = lazy(() => import('./pages/public/ProductsLandingPage'));
const ProductListingShell = lazy(() => import('./pages/products/ProductListingShell'));
const FamilyListingPage = lazy(() => import('./pages/products/FamilyListingPage'));
const PIMFamilyBridge = lazy(() => import('./pages/products/PIMFamilyBridge'));
const ProductDetailPageEnhanced = lazy(() => import('./pages/public/ProductDetailPageEnhanced'));
const AccessoriesPage = lazy(() => import('./pages/public/AccessoriesPage'));
const Collections = lazy(() => import('./pages/public/Collections'));
const CollectionDetailPage = lazy(() => import('./pages/public/CollectionDetailPage'));
const CataloguesPage = lazy(() => import('./pages/public/CataloguesPage'));
const PDFViewerPage = lazy(() => import('./pages/public/PDFViewerPage'));
const PDFFlipbookViewer = lazy(() => import('./pages/public/PDFFlipbookViewer'));
const SharedConfigViewer = lazy(() => import('./pages/systems/SharedConfigViewer'));
const ConfiguratorLanding = lazy(() => import('./pages/public/ConfiguratorLanding'));
const ConfiguratorBuilder = lazy(() => import('./pages/public/ConfiguratorBuilder'));
const Projects = lazy(() => import('./pages/public/Projects'));
const ProjectDetail = lazy(() => import('./pages/public/ProjectDetail'));
const Downloads = lazy(() => import('./pages/public/DownloadsEnhanced'));
const News = lazy(() => import('./pages/public/News'));
const NewsDetail = lazy(() => import('./pages/public/NewsDetail'));
const Applications = lazy(() => import('./pages/public/Applications'));
const ApplicationDetailEnhanced = lazy(() => import('./pages/public/ApplicationDetailEnhanced'));
const Company = lazy(() => import('./pages/public/AboutPage'));
const Contact = lazy(() => import('./pages/public/Contact'));

// Lazy-loaded Systems pages
const SystemsLanding = lazy(() => import('./pages/systems/SystemsLanding'));
const SystemFamilyDetail = lazy(() => import('./pages/systems/SystemFamilyDetail'));
const ConfiguratorPage = lazy(() => import('./pages/systems/ConfiguratorPage'));
const SystemsCategoryPage = lazy(() => import('./pages/systems/SystemsCategoryPage'));

// Auth Context
export const AuthContext = createContext(null);

export function useAuth() {
  return useContext(AuthContext);
}

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = api.getToken();
    if (token) {
      api.get('/auth/me').then(u => {
        setUser(u);
        setLoading(false);
      }).catch(() => {
        api.setToken(null);
        setLoading(false);
      });
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email, password) => {
    const data = await api.post('/auth/login', { email, password });
    api.setToken(data.access_token);
    setUser(data.user);
    return data;
  };

  const register = async (email, password, name) => {
    const data = await api.post('/auth/register', { email, password, name });
    api.setToken(data.access_token);
    setUser(data.user);
    return data;
  };

  const logout = () => {
    api.setToken(null);
    setUser(null);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-background">
        <div className="flex flex-col items-center gap-4">
          <div className="w-10 h-10 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          <p className="text-sm text-muted-foreground font-medium">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ user, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

function ProtectedRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/admin/login" replace />;
  return children;
}

function PageLoader() {
  return (
    <div className="flex items-center justify-center h-[60vh]">
      <div className="flex flex-col items-center gap-4">
        <div className="w-8 h-8 border-2 border-neutral-300 border-t-neutral-800 rounded-full animate-spin" />
      </div>
    </div>
  );
}

function AppRoutes() {
  return (
    <Suspense fallback={<PageLoader />}>
    <Routes>
      {/* Fullscreen routes (no layout wrapper) */}
      <Route path="/catalogues/:type/:id" element={<PDFFlipbookViewer />} />
      <Route path="/shared-config/:shareCode" element={<SharedConfigViewer />} />
      <Route path="/systems/:familyName/configure" element={<ConfiguratorPage />} />

      {/* Public Routes */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<PublicHome />} />
        
        {/* Products Discovery */}
        <Route path="/products" element={<ProductsLandingPage />} />
        <Route path="/products/catalog" element={<ProductListingShell />} />
        <Route path="/products/accessories" element={<AccessoriesPage />} />
        
        {/* Hierarchical Collection/Family routes */}
        <Route path="/:collection/:family/:productId" element={<PIMFamilyBridge />} />
        <Route path="/:collection/:family" element={<FamilyListingPage />} />
        <Route path="/:collection" element={<ProductListingShell />} />
        
        {/* Legacy product routes */}
        <Route path="/products/:productId" element={<ProductDetailPageEnhanced />} />
        
        {/* Collections */}
        <Route path="/collections" element={<Collections />} />
        <Route path="/collections/:slug" element={<CollectionDetailPage />} />
        
        {/* Catalogues */}
        <Route path="/catalogues" element={<CataloguesPage />} />
        <Route path="/pdf-viewer" element={<PDFViewerPage />} />
        
        {/* Applications */}
        <Route path="/applications" element={<Applications />} />
        <Route path="/applications/:applicationSlug" element={<ApplicationDetailEnhanced />} />
        
        {/* Systems Configurator */}
        <Route path="/systems" element={<SystemsLanding />} />
        <Route path="/systems/category/:categoryId" element={<SystemsCategoryPage />} />
        <Route path="/systems/:familyName" element={<SystemFamilyDetail />} />
        
        {/* Admin/Data Tools */}
        <Route path="/admin/data-audit" element={<DataAuditDownload />} />
        
        {/* Configurator (Legacy) */}
        <Route path="/configurator" element={<ConfiguratorLanding />} />
        <Route path="/configurator/:familyId" element={<ConfiguratorBuilder />} />
        <Route path="/projects" element={<Projects />} />
        <Route path="/projects/:slug" element={<ProjectDetail />} />
        <Route path="/downloads" element={<Downloads />} />
        <Route path="/news" element={<News />} />
        <Route path="/news/:slug" element={<NewsDetail />} />
        
        {/* Company */}
        <Route path="/company" element={<Company />} />
        <Route path="/about" element={<Company />} />
        <Route path="/contact" element={<Contact />} />
      </Route>

      {/* Admin Routes */}
      <Route path="/admin/login" element={<Login />} />
      <Route path="/admin" element={
        <ProtectedRoute>
          <AdminShell />
        </ProtectedRoute>
      }>
        <Route index element={<Dashboard />} />
        <Route path="products" element={<Products />} />
        <Route path="products/:productId" element={<ProductEditor />} />
        <Route path="import" element={<ImportJobs />} />
        <Route path="ai" element={<AIGeneration />} />
        <Route path="brands" element={<Brands />} />
        <Route path="mounting-types" element={<MountingTypes />} />
        <Route path="applications" element={<ApplicationsManagement />} />
        <Route path="projects" element={<ProjectsManagement />} />
        <Route path="projects/:action/:projectId" element={<ProjectEditor />} />
        <Route path="downloads" element={<DownloadsManagement />} />
        <Route path="news" element={<NewsManagement />} />
        <Route path="news/:action/:postId" element={<NewsEditor />} />
        <Route path="review" element={<ManualReviewDashboard />} />
        <Route path="audits" element={<NightlyAuditViewer />} />
        <Route path="datasheets" element={<DatasheetManager />} />
        <Route path="publish" element={<PublishGatesManager />} />
        <Route path="taxonomy" element={<TaxonomyProtection />} />
        <Route path="canonical" element={<CanonicalValidation />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
    </Suspense>
  );
}

export default function App() {
  return (
    <HelmetProvider>
      <BrowserRouter>
        <AuthProvider>
          <AppRoutes />
          <AuraChat />
          <Toaster position="bottom-right" richColors />
        </AuthProvider>
      </BrowserRouter>
    </HelmetProvider>
  );
}
