import React from 'react';
import { Card } from '../ui/card';
import { Badge } from '../ui/badge';
import { Shield, Truck, Phone, Clock } from 'lucide-react';

export const WarrantyServiceBlock = () => {
  return (
    <Card className="p-6" data-testid="warranty-service-block">
      <div className="mb-6">
        <h3 
          className="text-lg font-semibold mb-2"
          style={{ fontFamily: 'Satoshi, system-ui' }}
        >
          Warranty & Service
        </h3>
        <p 
          className="text-sm text-[hsl(var(--muted-foreground))]"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Comprehensive support and local service for UAE projects
        </p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Warranty */}
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-md bg-[hsl(var(--accent))]/10">
            <Shield className="h-5 w-5 text-[hsl(var(--accent))]" />
          </div>
          <div>
            <p 
              className="text-sm font-medium mb-1"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              5-Year Warranty
            </p>
            <p className="text-xs text-[hsl(var(--muted-foreground))]">
              Comprehensive coverage on drivers, LEDs, and housing with local support
            </p>
          </div>
        </div>

        {/* UAE Delivery */}
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-md bg-[hsl(var(--accent))]/10">
            <Truck className="h-5 w-5 text-[hsl(var(--accent))]" />
          </div>
          <div>
            <p 
              className="text-sm font-medium mb-1"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              UAE Local Stock
            </p>
            <p className="text-xs text-[hsl(var(--muted-foreground))]">
              2-4 week lead time for standard items, Dubai warehouse available
            </p>
          </div>
        </div>

        {/* Support */}
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-md bg-[hsl(var(--accent))]/10">
            <Phone className="h-5 w-5 text-[hsl(var(--accent))]" />
          </div>
          <div>
            <p 
              className="text-sm font-medium mb-1"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              Technical Support
            </p>
            <p className="text-xs text-[hsl(var(--muted-foreground))]">
              UAE-based lighting consultants available for specification support
            </p>
          </div>
        </div>

        {/* Response Time */}
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-md bg-[hsl(var(--accent))]/10">
            <Clock className="h-5 w-5 text-[hsl(var(--accent))]" />
          </div>
          <div>
            <p 
              className="text-sm font-medium mb-1"
              style={{ fontFamily: 'Inter, system-ui' }}
            >
              24-Hour Response
            </p>
            <p className="text-xs text-[hsl(var(--muted-foreground))]">
              Priority support for specification inquiries and project RFIs
            </p>
          </div>
        </div>
      </div>
    </Card>
  );
};