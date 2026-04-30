/**
 * Shared Configuration Viewer
 * Loads a saved config by share code and renders read-only view
 */
import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import {
  ArrowRight, Copy, Loader2, ExternalLink,
  Zap, Ruler, Layers, Share2
} from 'lucide-react';
import { toast } from 'sonner';
import PlanView2D from '@/components/systems/PlanView2D';

const API_URL = process.env.REACT_APP_BACKEND_URL;

export default function SharedConfigViewer() {
  const { shareCode } = useParams();
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function load() {
      try {
        const res = await fetch(`${API_URL}/api/systems/configurations/${shareCode}`);
        if (!res.ok) throw new Error('Configuration not found');
        const data = await res.json();
        setConfig(data);
      } catch (e) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [shareCode]);

  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    toast.success('Link copied to clipboard');
  };

  const shareWhatsApp = () => {
    const text = `Check out this ${config?.family || ''} lighting configuration: ${window.location.href}`;
    window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, '_blank');
  };

  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-3 text-muted-foreground" />
          <p className="text-sm text-muted-foreground">Loading configuration...</p>
        </div>
      </div>
    );
  }

  if (error || !config) {
    return (
      <div className="h-screen flex items-center justify-center bg-background" data-testid="shared-config-error">
        <Card className="p-8 max-w-md text-center">
          <h1 className="text-xl font-semibold mb-2">Configuration Not Found</h1>
          <p className="text-sm text-muted-foreground mb-4">
            This configuration link may be expired or invalid.
          </p>
          <Button asChild>
            <Link to="/systems">Browse Systems</Link>
          </Button>
        </Card>
      </div>
    );
  }

  const totalWattage = config.metadata?.total_wattage || 0;
  const totalLength = config.metadata?.total_length || 0;
  const allItems = [
    ...(config.tracks || []),
    ...(config.fixtures || []),
    ...(config.drivers || []),
    ...(config.connectors || []),
    ...(config.accessories || []),
  ];

  return (
    <div className="h-screen flex flex-col bg-background" data-testid="shared-config-viewer">
      {/* Header */}
      <div className="flex-shrink-0 border-b px-6 py-4 bg-card">
        <div className="flex items-center justify-between max-w-screen-2xl mx-auto">
          <div>
            <h1 className="text-xl font-semibold" style={{ fontFamily: 'var(--font-heading)' }}>
              {config.family} <span className="font-light">Configuration</span>
            </h1>
            <div className="flex items-center gap-3 mt-1 text-xs text-muted-foreground">
              <Badge variant="outline" className="capitalize text-[10px]">{config.mounting_type} mount</Badge>
              <Badge variant="outline" className="capitalize text-[10px]">{config.layout} layout</Badge>
              <Badge variant="outline" className="capitalize text-[10px]">{config.body_finish} finish</Badge>
              <span>Shared: {new Date(config.created_at).toLocaleDateString()}</span>
              <span>{config.views || 0} view{config.views !== 1 ? 's' : ''}</span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={copyLink} data-testid="copy-link-btn">
              <Copy className="w-4 h-4 mr-2" /> Copy Link
            </Button>
            <Button size="sm" onClick={shareWhatsApp} className="bg-green-600 hover:bg-green-700 text-white" data-testid="share-whatsapp-btn">
              <Share2 className="w-4 h-4 mr-2" /> WhatsApp
            </Button>
            <Button variant="outline" size="sm" asChild>
              <Link to={`/systems/${config.family}`}>
                Open in Builder <ExternalLink className="w-3.5 h-3.5 ml-1.5" />
              </Link>
            </Button>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Visual canvas */}
        <div className="flex-1 flex items-center justify-center p-8 bg-white dark:bg-neutral-950">
          <PlanView2D
            configuration={{
              mountingType: config.mounting_type,
              layout: config.layout,
              bodyFinish: config.body_finish,
              fixtures: config.fixtures || [],
              tracks: config.tracks || [],
              drivers: config.drivers || [],
              metadata: config.metadata || {},
            }}
            familyData={{ family_name: config.family }}
          />
        </div>

        {/* BOM sidebar */}
        <div className="w-[360px] border-l bg-card overflow-auto">
          <div className="p-5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground mb-4">Bill of Materials</h2>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-3 mb-6">
              <div className="p-3 bg-muted/50 rounded-lg text-center">
                <Zap className="w-4 h-4 mx-auto mb-1 text-amber-500" />
                <p className="text-lg font-mono font-semibold">{totalWattage.toFixed(0)}</p>
                <p className="text-[10px] text-muted-foreground uppercase">Watts</p>
              </div>
              <div className="p-3 bg-muted/50 rounded-lg text-center">
                <Ruler className="w-4 h-4 mx-auto mb-1 text-blue-500" />
                <p className="text-lg font-mono font-semibold">{totalLength.toFixed(1)}</p>
                <p className="text-[10px] text-muted-foreground uppercase">Meters</p>
              </div>
              <div className="p-3 bg-muted/50 rounded-lg text-center">
                <Layers className="w-4 h-4 mx-auto mb-1 text-green-500" />
                <p className="text-lg font-mono font-semibold">{allItems.length}</p>
                <p className="text-[10px] text-muted-foreground uppercase">Items</p>
              </div>
            </div>

            <Separator className="mb-4" />

            {/* Items grouped by category */}
            {[
              { key: 'tracks', label: 'Tracks' },
              { key: 'fixtures', label: 'Light Modules' },
              { key: 'drivers', label: 'Drivers' },
              { key: 'connectors', label: 'Connectors' },
              { key: 'accessories', label: 'Accessories' },
            ].map(({ key, label }) => {
              const items = config[key] || [];
              if (items.length === 0) return null;
              return (
                <div key={key} className="mb-4">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">{label}</h3>
                  {items.map((item, idx) => (
                    <div key={idx} className="flex items-center justify-between py-1.5 text-sm">
                      <span className="truncate pr-2">{item.name?.substring(0, 35) || item.base_code}</span>
                      <Badge variant="secondary" className="text-[10px] flex-shrink-0">
                        x{item.quantity || 1}
                      </Badge>
                    </div>
                  ))}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
