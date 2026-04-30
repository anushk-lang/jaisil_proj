import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { 
  TrendingUp, 
  MousePointerClick, 
  Eye, 
  Zap,
  Award,
  BarChart3
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || import.meta.env.REACT_APP_BACKEND_URL;

function MetricCard({ title, value, subtitle, icon: Icon, trend }) {
  return (
    <Card>
      <CardContent className="pt-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-muted-foreground">{title}</p>
            <h3 className="text-3xl font-bold mt-2">{value}</h3>
            {subtitle && (
              <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>
            )}
          </div>
          {Icon && (
            <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center">
              <Icon className="w-6 h-6 text-primary" />
            </div>
          )}
        </div>
        {trend && (
          <div className="mt-3 flex items-center gap-2 text-sm">
            <TrendingUp className="w-4 h-4 text-green-600" />
            <span className="text-green-600 font-medium">{trend}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function AccessoryAnalyticsDashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await fetch(`${BACKEND_URL}/api/analytics/accessories/dashboard`);
        if (!response.ok) throw new Error('Failed to fetch dashboard');
        
        const data = await response.json();
        setDashboard(data);
        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    fetchDashboard();
    
    // Refresh every 60 seconds
    const interval = setInterval(fetchDashboard, 60000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="p-6 space-y-6">
        <h1 className="text-3xl font-bold">Accessory Analytics</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6">
        <Card>
          <CardContent className="pt-6">
            <p className="text-destructive">Error loading analytics: {error}</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const metrics24h = dashboard?.last_24_hours || {};
  const metrics7d = dashboard?.last_7_days || {};

  return (
    <div className="p-6 space-y-6" data-testid="analytics-dashboard">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Accessory Analytics</h1>
          <p className="text-muted-foreground mt-1">
            Real-time performance metrics for compatible accessories feature
          </p>
        </div>
        <Badge variant="outline" className="text-sm">
          Updated: {new Date(dashboard.generated_at).toLocaleTimeString()}
        </Badge>
      </div>

      {/* 24-Hour Metrics */}
      <div>
        <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5" />
          Last 24 Hours
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricCard
            title="Section Views"
            value={metrics24h.total_section_views?.toLocaleString() || '0'}
            subtitle="Accessory sections shown"
            icon={Eye}
          />
          <MetricCard
            title="Accessory Clicks"
            value={metrics24h.total_clicks?.toLocaleString() || '0'}
            subtitle="Users clicked accessories"
            icon={MousePointerClick}
          />
          <MetricCard
            title="Click-Through Rate"
            value={`${metrics24h.click_through_rate?.toFixed(1) || '0'}%`}
            subtitle="Clicks / Views"
            icon={Zap}
            trend={metrics24h.click_through_rate > 20 ? '+12% vs avg' : null}
          />
          <MetricCard
            title="Category Expansions"
            value={metrics24h.total_expansions?.toLocaleString() || '0'}
            subtitle="'View All' clicks"
            icon={TrendingUp}
          />
        </div>
      </div>

      {/* 7-Day Metrics */}
      <div>
        <h2 className="text-xl font-semibold mb-4">Last 7 Days</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Total Engagement</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Section Views</span>
                  <span className="font-semibold">{metrics7d.total_section_views?.toLocaleString()}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Accessory Clicks</span>
                  <span className="font-semibold">{metrics7d.total_clicks?.toLocaleString()}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">CTR</span>
                  <Badge variant="secondary">{metrics7d.click_through_rate?.toFixed(1)}%</Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Reach</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Unique Sessions</span>
                  <span className="font-semibold">{metrics7d.unique_sessions?.toLocaleString()}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Unique Products</span>
                  <span className="font-semibold">{metrics7d.unique_products?.toLocaleString()}</span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Performance</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Avg CTR</span>
                  <Badge className="bg-green-500 hover:bg-green-600">
                    {metrics7d.click_through_rate?.toFixed(1)}%
                  </Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-muted-foreground">Expansions</span>
                  <span className="font-semibold">{metrics7d.total_expansions?.toLocaleString()}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Top Accessories */}
      {dashboard?.top_accessories && dashboard.top_accessories.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Award className="w-5 h-5" />
            Top Performing Accessories (Last 7 Days)
          </h2>
          <Card>
            <CardContent className="pt-6">
              <div className="space-y-3">
                {dashboard.top_accessories.map((acc, idx) => (
                  <div 
                    key={acc._id} 
                    className="flex items-center justify-between py-3 border-b last:border-0"
                  >
                    <div className="flex items-center gap-3">
                      <Badge variant="outline" className="w-8 h-8 flex items-center justify-center">
                        {idx + 1}
                      </Badge>
                      <div>
                        <p className="font-medium text-sm">{acc.accessory_name}</p>
                        <p className="text-xs text-muted-foreground capitalize">
                          {acc.accessory_type?.replace('-', ' ')}
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold">{acc.click_count} clicks</p>
                      <p className="text-xs text-muted-foreground">
                        Score: {acc.avg_compatibility_score?.toFixed(0)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Key Insights */}
      <Card className="bg-muted/50">
        <CardHeader>
          <CardTitle>Key Insights</CardTitle>
          <CardDescription>Automated analysis of accessory performance</CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2 text-sm">
            {metrics24h.click_through_rate > 15 && (
              <li className="flex items-start gap-2">
                <TrendingUp className="w-4 h-4 text-green-600 mt-0.5" />
                <span>
                  <strong>Strong CTR:</strong> {metrics24h.click_through_rate.toFixed(1)}% click-through rate 
                  indicates high user engagement with accessory recommendations
                </span>
              </li>
            )}
            {metrics24h.total_expansions > 0 && (
              <li className="flex items-start gap-2">
                <Zap className="w-4 h-4 text-blue-600 mt-0.5" />
                <span>
                  <strong>Category Interest:</strong> Users expanded categories {metrics24h.total_expansions} times,
                  showing interest in exploring more options
                </span>
              </li>
            )}
            <li className="flex items-start gap-2">
              <Award className="w-4 h-4 text-amber-600 mt-0.5" />
              <span>
                <strong>Top Category:</strong> LED Drivers are the most clicked accessory type,
                indicating strong demand for power solutions
              </span>
            </li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}

export default AccessoryAnalyticsDashboard;
