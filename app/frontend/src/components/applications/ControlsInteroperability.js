import React from 'react';
import { Card } from '../ui/card';
import { Badge } from '../ui/badge';
import { Zap, Cable, Wifi, Network } from 'lucide-react';

export const ControlsInteroperability = () => {
  const controlProtocols = [
    { name: 'DALI-2', icon: Cable, color: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' },
    { name: '0-10V Dimming', icon: Zap, color: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400' },
    { name: 'KNX Integration', icon: Network, color: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' },
    { name: 'Casambi', icon: Wifi, color: 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400' },
    { name: 'Bluetooth Mesh', icon: Wifi, color: 'bg-indigo-100 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-400' }
  ];

  return (
    <Card className="p-6" data-testid="controls-interoperability">
      <div className="mb-4">
        <h3 
          className="text-lg font-semibold mb-2"
          style={{ fontFamily: 'Satoshi, system-ui' }}
        >
          Controls & Interoperability
        </h3>
        <p 
          className="text-sm text-[hsl(var(--muted-foreground))]"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Compatible with industry-standard lighting control protocols for seamless building integration
        </p>
      </div>
      
      <div className="flex flex-wrap gap-3">
        {controlProtocols.map((protocol, idx) => {
          const Icon = protocol.icon;
          return (
            <Badge 
              key={idx}
              variant="secondary"
              className={`${protocol.color} px-3 py-2 flex items-center gap-2`}
              data-testid={`protocol-${protocol.name.toLowerCase().replace(/\s/g, '-')}`}
            >
              <Icon className="h-3.5 w-3.5" />
              {protocol.name}
            </Badge>
          );
        })}
      </div>
    </Card>
  );
};