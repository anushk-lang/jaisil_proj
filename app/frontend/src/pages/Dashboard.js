import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import StatusPill from '../components/StatusPill';
import { Package, Tags, Upload, Sparkles, ArrowRight, Layers, Database } from 'lucide-react';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get('/dashboard/stats'),
      api.get('/dashboard/recent-activity'),
    ]).then(([s, a]) => {
      setStats(s);
      setActivity(a);
    }).catch(() => {}).finally(() => setLoading(false));
  }, []);

  const kpiCards = stats ? [
    { label: 'Total Products', value: stats.total_products, icon: Package, color: 'text-[hsl(var(--primary))]', bg: 'bg-[hsl(var(--accent))]' },
    { label: 'Brands', value: stats.brands, icon: Tags, color: 'text-amber-600', bg: 'bg-amber-50' },
    { label: 'Categories', value: stats.categories, icon: Layers, color: 'text-blue-600', bg: 'bg-blue-50' },
    { label: 'Detailed Products', value: stats.detailed_products, icon: Database, color: 'text-emerald-600', bg: 'bg-emerald-50' },
    { label: 'AI Generated', value: stats.ai_generated, icon: Sparkles, color: 'text-purple-600', bg: 'bg-purple-50' },
    { label: 'Import Jobs', value: stats.import_jobs, icon: Upload, color: 'text-orange-600', bg: 'bg-orange-50' },
  ] : [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="admin-gradient-header -mx-4 md:-mx-6 -mt-4 md:-mt-6 px-4 md:px-6 pt-6 pb-8 mb-2">
        <h1 className="text-3xl font-display font-bold tracking-tight" data-testid="dashboard-title">Dashboard</h1>
        <p className="text-muted-foreground mt-1">Lumibright Product Management Overview</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {loading ? (
          Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="border-border">
              <CardContent className="p-4">
                <Skeleton className="h-4 w-16 mb-3" />
                <Skeleton className="h-8 w-12" />
              </CardContent>
            </Card>
          ))
        ) : (
          kpiCards.map((kpi, i) => (
            <Card key={i} className="border-border hover:shadow-md transition-shadow">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 mb-2">
                  <div className={`w-8 h-8 rounded-lg ${kpi.bg} flex items-center justify-center`}>
                    <kpi.icon className={`w-4 h-4 ${kpi.color}`} />
                  </div>
                </div>
                <p className="text-2xl font-display font-bold" data-testid={`dashboard-kpi-${kpi.label.toLowerCase().replace(/\s/g, '-')}`}>
                  {kpi.value?.toLocaleString()}
                </p>
                <p className="text-xs text-muted-foreground mt-1">{kpi.label}</p>
              </CardContent>
            </Card>
          ))
        )}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link to="/admin/import">
          <Card className="border-border hover:shadow-md transition-shadow cursor-pointer group">
            <CardContent className="p-5 flex items-center gap-4">
              <div className="w-12 h-12 rounded-xl bg-[hsl(var(--accent))] flex items-center justify-center flex-shrink-0">
                <Upload className="w-6 h-6 text-[hsl(var(--primary))]" />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-sm">Import Products</h3>
                <p className="text-xs text-muted-foreground">Scrape from lumibright.co.uk</p>
              </div>
              <ArrowRight className="w-4 h-4 text-muted-foreground group-hover:text-foreground transition-colors" />
            </CardContent>
          </Card>
        </Link>
        <Link to="/admin/ai">
          <Card className="border-border hover:shadow-md transition-shadow cursor-pointer group">
            <CardContent className="p-5 flex items-center gap-4">
              <div className="w-12 h-12 rounded-xl bg-purple-50 flex items-center justify-center flex-shrink-0">
                <Sparkles className="w-6 h-6 text-purple-600" />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-sm">AI Generation</h3>
                <p className="text-xs text-muted-foreground">Generate datasheets & specs</p>
              </div>
              <ArrowRight className="w-4 h-4 text-muted-foreground group-hover:text-foreground transition-colors" />
            </CardContent>
          </Card>
        </Link>
        <Link to="/admin/products">
          <Card className="border-border hover:shadow-md transition-shadow cursor-pointer group">
            <CardContent className="p-5 flex items-center gap-4">
              <div className="w-12 h-12 rounded-xl bg-emerald-50 flex items-center justify-center flex-shrink-0">
                <Package className="w-6 h-6 text-emerald-600" />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-sm">Browse Products</h3>
                <p className="text-xs text-muted-foreground">View & edit product catalog</p>
              </div>
              <ArrowRight className="w-4 h-4 text-muted-foreground group-hover:text-foreground transition-colors" />
            </CardContent>
          </Card>
        </Link>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Products */}
        <Card className="border-border">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-display">Recent Products</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-3">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            ) : activity?.recent_products?.length > 0 ? (
              <div className="space-y-2">
                {activity.recent_products.map((p, i) => (
                  <div key={i} className="flex items-center gap-3 p-2 rounded-lg hover:bg-muted/50 transition-colors">
                    <div className="w-8 h-8 rounded bg-muted flex items-center justify-center flex-shrink-0">
                      <Package className="w-4 h-4 text-muted-foreground" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm truncate">{p.name}</p>
                      <p className="text-xs text-muted-foreground">{p.category}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground text-center py-8">No products yet. Start by importing from lumibright.co.uk</p>
            )}
          </CardContent>
        </Card>

        {/* Recent Import Jobs */}
        <Card className="border-border">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-display">Recent Import Jobs</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-3">
                {Array.from({ length: 3 }).map((_, i) => (
                  <Skeleton key={i} className="h-12 w-full" />
                ))}
              </div>
            ) : activity?.recent_jobs?.length > 0 ? (
              <div className="space-y-2">
                {activity.recent_jobs.map((j, i) => (
                  <div key={i} className="flex items-center gap-3 p-3 rounded-lg border border-border">
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-mono text-muted-foreground">#{j.job_id}</span>
                        <StatusPill status={j.status} />
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        {j.products_found || 0} products found
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground text-center py-8">No import jobs yet. Run your first import.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
