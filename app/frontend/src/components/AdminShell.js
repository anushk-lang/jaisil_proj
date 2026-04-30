import React, { useState } from 'react';
import { Outlet, useLocation, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../App';
import {
  LayoutDashboard, Package, Upload, Sparkles, Tags,
  ChevronLeft, ChevronRight, LogOut, Search, Menu, X, Settings,
  FileImage, Download, Newspaper, Lightbulb, Building2,
  Shield, ClipboardCheck, FileText, Globe, Lock, Link2
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { ScrollArea } from './ui/scroll-area';
import { Separator } from './ui/separator';
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, DropdownMenuSeparator
} from './ui/dropdown-menu';

const navItems = [
  { icon: LayoutDashboard, label: 'Dashboard', path: '/admin' },
  { icon: Package, label: 'Products', path: '/admin/products' },
  { icon: Upload, label: 'Import', path: '/admin/import' },
  { icon: Sparkles, label: 'AI Generation', path: '/admin/ai' },
  { icon: Tags, label: 'Brands & Categories', path: '/admin/brands' },
  { icon: Lightbulb, label: 'Mounting Types', path: '/admin/mounting-types' },
  { icon: Building2, label: 'Applications', path: '/admin/applications' },
  { icon: FileImage, label: 'Projects', path: '/admin/projects' },
  { icon: Download, label: 'Downloads', path: '/admin/downloads' },
  { icon: Newspaper, label: 'News', path: '/admin/news' },
  { icon: Shield, label: 'Manual Review', path: '/admin/review' },
  { icon: ClipboardCheck, label: 'Nightly Audits', path: '/admin/audits' },
  { icon: FileText, label: 'Datasheets', path: '/admin/datasheets' },
  { icon: Globe, label: 'Publish Gates', path: '/admin/publish' },
  { icon: Lock, label: 'Taxonomy', path: '/admin/taxonomy' },
  { icon: Link2, label: 'Canonical Validation', path: '/admin/canonical' },
];

export default function AdminShell() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate('/admin/login');
  };

  const NavContent = () => (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 h-16 flex-shrink-0">
        <div className="w-8 h-8 rounded-lg bg-[hsl(var(--sidebar-active))] flex items-center justify-center flex-shrink-0">
          <span className="text-white font-bold text-sm">LB</span>
        </div>
        {!collapsed && (
          <div className="overflow-hidden">
            <h1 className="text-sm font-semibold text-[hsl(var(--sidebar-foreground))] truncate">
              <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span>
            </h1>
            <p className="text-[10px] text-[hsl(var(--sidebar-muted-foreground))] tracking-wider">ADMIN CMS</p>
          </div>
        )}
      </div>
      <Separator className="bg-[hsl(var(--sidebar-border))]" />

      {/* Nav Items */}
      <ScrollArea className="flex-1 py-3">
        <nav className="space-y-1 px-2">
          {navItems.map((item) => {
            const isActive = item.path === '/' 
              ? location.pathname === '/'
              : location.pathname.startsWith(item.path);
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setMobileOpen(false)}
                className={`group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors ${
                  isActive
                    ? 'bg-[hsl(var(--sidebar-muted))] text-[hsl(var(--sidebar-foreground))]'
                    : 'text-[hsl(var(--sidebar-muted-foreground))] hover:bg-[hsl(var(--sidebar-muted))] hover:text-[hsl(var(--sidebar-foreground))]'
                }`}
                data-testid={`nav-${item.label.toLowerCase().replace(/[^a-z]/g, '-')}`}
              >
                {isActive && <div className="w-1 h-5 rounded-full bg-[hsl(var(--sidebar-active))] flex-shrink-0" />}
                <item.icon className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-[hsl(var(--sidebar-active))]' : ''}`} />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </Link>
            );
          })}
        </nav>
      </ScrollArea>

      {/* User Section */}
      <div className="p-3 border-t border-[hsl(var(--sidebar-border))]">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button className="flex items-center gap-3 w-full px-2 py-2 rounded-lg hover:bg-[hsl(var(--sidebar-muted))] transition-colors" data-testid="user-menu-button">
              <div className="w-8 h-8 rounded-full bg-[hsl(var(--sidebar-active))] flex items-center justify-center flex-shrink-0">
                <span className="text-white text-xs font-medium">{user?.name?.[0] || 'A'}</span>
              </div>
              {!collapsed && (
                <div className="text-left overflow-hidden">
                  <p className="text-xs font-medium text-[hsl(var(--sidebar-foreground))] truncate">{user?.name || 'Admin'}</p>
                  <p className="text-[10px] text-[hsl(var(--sidebar-muted-foreground))] truncate">{user?.email || ''}</p>
                </div>
              )}
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" side="top" className="w-48">
            <DropdownMenuItem className="cursor-pointer">
              <Settings className="w-4 h-4 mr-2" /> Settings
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={handleLogout} className="cursor-pointer text-destructive">
              <LogOut className="w-4 h-4 mr-2" /> Logout
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex flex-col bg-[hsl(var(--sidebar))] border-r border-[hsl(var(--sidebar-border))] sidebar-glow transition-[width] duration-200 flex-shrink-0 ${
          collapsed ? 'w-[72px]' : 'w-[280px]'
        }`}
      >
        <NavContent />
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="absolute top-[68px] -right-3 w-6 h-6 bg-card border border-border rounded-full flex items-center justify-center shadow-sm hover:shadow-md transition-shadow z-50"
          style={{ left: collapsed ? '60px' : '268px' }}
        >
          {collapsed ? <ChevronRight className="w-3 h-3" /> : <ChevronLeft className="w-3 h-3" />}
        </button>
      </aside>

      {/* Mobile Sidebar Overlay */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/50" onClick={() => setMobileOpen(false)} />
          <aside className="absolute left-0 top-0 bottom-0 w-[280px] bg-[hsl(var(--sidebar))] sidebar-glow">
            <NavContent />
          </aside>
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Top Command Bar */}
        <header className="sticky top-0 z-20 bg-background/80 backdrop-blur border-b border-border flex-shrink-0">
          <div className="flex items-center gap-3 px-4 md:px-6 h-14">
            <button
              className="lg:hidden p-1"
              onClick={() => setMobileOpen(true)}
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex-1" />
            <div className="text-xs text-muted-foreground">
              {user?.name || 'Admin'}
            </div>
          </div>
        </header>

        {/* Page Content */}
        <ScrollArea className="flex-1">
          <div className="p-4 md:p-6 min-h-[calc(100vh-3.5rem)]">
            <Outlet />
          </div>
        </ScrollArea>
      </main>
    </div>
  );
}
