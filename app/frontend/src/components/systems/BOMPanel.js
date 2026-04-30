/**
 * BOM Panel — Right sidebar (Light Swiss-Grid theme)
 */
import React from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Input } from '@/components/ui/input';
import { Trash2, AlertTriangle, Zap, Cable, Plug2, Link, Box } from 'lucide-react';

const TYPE_META = {
  fixtures: { icon: Zap, label: 'Fixture' },
  tracks: { icon: Cable, label: 'Track' },
  drivers: { icon: Plug2, label: 'Driver' },
  connectors: { icon: Link, label: 'Connector' },
  accessories: { icon: Box, label: 'Accessory' },
};

export default function BOMPanel({ configuration, validation, onUpdateQuantity, onRemoveItem }) {
  const allItems = [
    ...configuration.fixtures.map(item => ({ ...item, type: 'fixtures' })),
    ...configuration.tracks.map(item => ({ ...item, type: 'tracks' })),
    ...configuration.drivers.map(item => ({ ...item, type: 'drivers' })),
    ...configuration.connectors.map(item => ({ ...item, type: 'connectors' })),
    ...configuration.accessories.map(item => ({ ...item, type: 'accessories' }))
  ];

  const totalItems = allItems.reduce((sum, item) => sum + (item.quantity || 1), 0);

  return (
    <div className="h-full flex flex-col" data-testid="bom-panel">
      {/* Header */}
      <div className="flex-shrink-0 p-4 border-b border-border">
        <h3 className="text-xs font-bold uppercase tracking-[0.12em]" style={{ fontFamily: 'var(--font-display)' }}>
          Bill of Materials
        </h3>
        <div className="flex items-center justify-between text-[11px] text-muted-foreground mt-1" style={{ fontFamily: 'var(--font-body)' }}>
          <span>{allItems.length} line items</span>
          <span>{totalItems} total units</span>
        </div>
      </div>

      {/* Metrics */}
      <div className="flex-shrink-0 p-4 border-b border-border bg-white">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <div className="text-[10px] uppercase tracking-wider text-muted-foreground mb-0.5" style={{ fontFamily: 'var(--font-display)' }}>Total Power</div>
            <div className="text-xl font-bold tracking-tight font-mono">
              {configuration.metadata.total_wattage.toFixed(1)}W
            </div>
          </div>
          <div>
            <div className="text-[10px] uppercase tracking-wider text-muted-foreground mb-0.5" style={{ fontFamily: 'var(--font-display)' }}>Track Length</div>
            <div className="text-xl font-bold tracking-tight font-mono">
              {configuration.metadata.total_length.toFixed(1)}m
            </div>
          </div>
        </div>
        
        {/* Validation */}
        {validation.errors.length > 0 && (
          <div className="mt-3 p-2 border border-red-200 bg-red-50 text-red-700 text-xs flex items-start gap-2">
            <AlertTriangle className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
            <div>{validation.errors.map((err, i) => <div key={i}>{err}</div>)}</div>
          </div>
        )}
        {validation.warnings.length > 0 && validation.errors.length === 0 && (
          <div className="mt-3 p-2 border border-amber-200 bg-amber-50 text-amber-700 text-xs flex items-start gap-2">
            <AlertTriangle className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
            <div>{validation.warnings.map((w, i) => <div key={i}>{w}</div>)}</div>
          </div>
        )}
      </div>

      {/* Items */}
      <ScrollArea className="flex-1">
        <div className="p-4 space-y-1">
          {allItems.length === 0 ? (
            <div className="text-center py-16 text-muted-foreground">
              <p className="text-sm font-medium" style={{ fontFamily: 'var(--font-display)' }}>No items added yet</p>
              <p className="text-xs mt-1">Start by selecting fixtures</p>
            </div>
          ) : (
            allItems.map((item) => {
              const meta = TYPE_META[item.type] || TYPE_META.accessories;
              const Icon = meta.icon;
              return (
                <div key={item.config_id} className="flex items-start gap-2.5 py-2.5 border-b border-border last:border-0"
                  data-testid={`bom-item-${item.base_code}`}>
                  <Icon className="w-3.5 h-3.5 mt-1 text-muted-foreground flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-medium truncate leading-tight">{item.name}</p>
                    <p className="text-[10px] text-muted-foreground font-mono">{item.base_code}</p>
                    {item.selected_options && Object.keys(item.selected_options).length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-1">
                        {Object.entries(item.selected_options).map(([k, v]) => (
                          <Badge key={k} variant="outline" className="text-[9px] px-1 py-0 h-4">{v}</Badge>
                        ))}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-1.5 flex-shrink-0">
                    <Input
                      type="number" min="1"
                      value={item.quantity || 1}
                      onChange={(e) => onUpdateQuantity(item.type, item.config_id, parseInt(e.target.value) || 1)}
                      className="h-7 w-14 text-xs text-center font-mono"
                      data-testid={`qty-input-${item.base_code}`}
                    />
                    <Button variant="ghost" size="sm" onClick={() => onRemoveItem(item.type, item.config_id)}
                      className="h-7 w-7 p-0 text-muted-foreground hover:text-red-500"
                      data-testid={`remove-item-${item.base_code}-btn`}>
                      <Trash2 className="w-3 h-3" />
                    </Button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </ScrollArea>
    </div>
  );
}
