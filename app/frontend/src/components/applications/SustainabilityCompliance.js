import React from 'react';
import { Card } from '../ui/card';
import { Badge } from '../ui/badge';
import { Leaf, Shield, FileCheck, Award } from 'lucide-react';

export const SustainabilityCompliance = () => {
  const complianceItems = [
    { 
      icon: Shield, 
      label: 'RoHS/REACH', 
      description: 'Compliant with EU chemical safety directives',
      color: 'text-green-600 dark:text-green-400'
    },
    { 
      icon: Award, 
      label: 'ISO 9001/14001', 
      description: 'Quality and environmental management certified',
      color: 'text-blue-600 dark:text-blue-400'
    },
    { 
      icon: Leaf, 
      label: 'LEED/WELL Aligned', 
      description: 'Contributes to green building certification points',
      color: 'text-emerald-600 dark:text-emerald-400'
    },
    { 
      icon: FileCheck, 
      label: 'EPD Available', 
      description: 'Environmental Product Declaration on request',
      color: 'text-teal-600 dark:text-teal-400'
    }
  ];

  return (
    <Card className="p-6" data-testid="sustainability-compliance">
      <div className="mb-6">
        <h3 
          className="text-lg font-semibold mb-2"
          style={{ fontFamily: 'Satoshi, system-ui' }}
        >
          Sustainability & Compliance
        </h3>
        <p 
          className="text-sm text-[hsl(var(--muted-foreground))]"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Environmental responsibility and regulatory compliance for responsible specification
        </p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {complianceItems.map((item, idx) => {
          const Icon = item.icon;
          return (
            <div 
              key={idx}
              className="flex items-start gap-3 p-3 rounded-md bg-[hsl(var(--muted))] hover:bg-[hsl(var(--muted))]/80 transition-colors"
              data-testid={`compliance-${item.label.toLowerCase().replace(/\s/g, '-')}`}
            >
              <Icon className={`h-5 w-5 mt-0.5 ${item.color}`} />
              <div>
                <p 
                  className="text-sm font-medium mb-0.5"
                  style={{ fontFamily: 'Inter, system-ui' }}
                >
                  {item.label}
                </p>
                <p className="text-xs text-[hsl(var(--muted-foreground))]">
                  {item.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </Card>
  );
};