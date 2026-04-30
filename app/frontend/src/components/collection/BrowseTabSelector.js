import React from 'react';
import { Card } from '../ui/card';
import { Tabs, TabsList, TabsTrigger } from '../ui/tabs';
import { Columns3, Cpu, Layers, Anchor, Shapes, Home } from 'lucide-react';

const TAB_CONFIG = {
  families: { icon: Columns3, label: 'FAMILY', sub: 'Product Series' },
  tronix:   { icon: Cpu,      label: 'PRODUCT TYPE', sub: 'Drivers & Controllers' },
  flex:     { icon: Layers,   label: 'STRIP TYPE', sub: 'LED Strips & Neon' },
  mounting: { icon: Anchor,   label: 'MOUNTING', sub: 'Installation Method' },
  category: { icon: Shapes,   label: 'TYPE', sub: 'Product Type' },
  application: { icon: Home,  label: 'APPLICATION', sub: 'Space Type' },
};

export function BrowseTabSelector({ activeTab, setActiveTab, isTronix, isFlex }) {
  // Build visible tabs based on collection type
  const visibleTabs = [];
  if (isTronix) {
    visibleTabs.push('tronix');
  } else {
    if (!isFlex) visibleTabs.push('families');
    if (isFlex) visibleTabs.push('flex', 'families');
    if (!isFlex) visibleTabs.push('mounting', 'category', 'application');
  }

  return (
    <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 py-8">
      <Card className="p-8 shadow-xl border-2 border-border bg-card/95 backdrop-blur-sm">
        <h2 className="caption-two-word text-center mb-6 text-muted-foreground">BROWSE THIS COLLECTION</h2>
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className={`grid w-full grid-cols-${visibleTabs.length} h-auto p-2 bg-muted/50`}>
            {visibleTabs.map(key => {
              const cfg = TAB_CONFIG[key];
              const Icon = cfg.icon;
              return (
                <TabsTrigger
                  key={key}
                  value={key}
                  className="flex flex-col items-center gap-3 py-5 data-[state=active]:bg-[hsl(var(--accent))] data-[state=active]:text-foreground rounded-md transition-all"
                  data-testid={`collection-tab-${key}`}
                >
                  <Icon className="w-6 h-6" />
                  <div className="text-center">
                    <div className="heading-mixed text-xs">
                      <span className="thin">BY</span> <span className="bold">{cfg.label}</span>
                    </div>
                    <div className="text-[0.65rem] text-muted-foreground mt-1">{cfg.sub}</div>
                  </div>
                </TabsTrigger>
              );
            })}
          </TabsList>
        </Tabs>
      </Card>
    </div>
  );
}
