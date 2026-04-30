/**
 * Driver Selection Step
 * Shows family-tagged drivers first, with wattage guidance
 */

import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Plus, Plug2, Info } from 'lucide-react';

export default function DriverSelector({ familyData, configuration, onAdd }) {
  const driversComponent = familyData.components.find(c => c.component_type === 'drivers');
  const drivers = driversComponent?.options || [];
  const [selectedDriver, setSelectedDriver] = useState(null);
  
  const totalWattage = configuration.metadata.total_wattage || 0;

  const handleAddDriver = () => {
    if (!selectedDriver) return;
    onAdd(selectedDriver);
    setSelectedDriver(null);
  };

  // Parse driver capacity from specs
  const getCapacity = (driver) => {
    const powerStr = driver.specs?.power || driver.power || '';
    const match = powerStr.match(/(\d+)/);
    return match ? parseInt(match[1]) : 0;
  };

  return (
    <div className="space-y-6" data-testid="driver-selector-panel">
      <div>
        <h3 className="text-lg font-medium mb-2">Drivers & Power</h3>
        <p className="text-sm text-muted-foreground">
          Select compatible LED drivers for your system
        </p>
      </div>

      {/* Wattage Info */}
      <Alert>
        <Info className="w-4 h-4" />
        <AlertDescription className="text-sm">
          <strong>System requires:</strong> {totalWattage.toFixed(1)}W total power
          <br />
          <span className="text-xs text-muted-foreground">
            Recommended driver capacity: {(totalWattage * 1.3).toFixed(1)}W (30% headroom)
          </span>
        </AlertDescription>
      </Alert>

      {/* Family-specific Driver Options */}
      {drivers.length === 0 ? (
        <Card className="p-8 text-center">
          <Plug2 className="w-8 h-8 mx-auto mb-3 text-muted-foreground" />
          <p className="text-sm text-muted-foreground mb-2">
            No drivers tagged for this family.
          </p>
        </Card>
      ) : (
        <div className="space-y-3">
          {drivers.map((driver) => {
            const capacity = getCapacity(driver);
            const isUnderpowered = totalWattage > 0 && capacity > 0 && capacity < totalWattage;
            const headroom = totalWattage > 0 && capacity > 0
              ? ((capacity - totalWattage) / totalWattage * 100).toFixed(0)
              : null;

            return (
              <Card
                key={driver.product_id}
                className={`p-4 cursor-pointer transition-all ${
                  selectedDriver?.product_id === driver.product_id
                    ? 'ring-2 ring-foreground bg-muted/50'
                    : 'hover:border-foreground/30'
                }`}
                onClick={() => setSelectedDriver(driver)}
                data-testid={`driver-option-${driver.base_code}`}
              >
                <div className="flex items-start gap-3">
                  <div className="w-14 h-14 bg-muted rounded flex-shrink-0 flex items-center justify-center p-1">
                    {driver.image ? (
                      <img src={driver.image} alt={driver.name} className="max-w-full max-h-full object-contain" />
                    ) : (
                      <Plug2 className="w-5 h-5 text-muted-foreground" />
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="font-medium text-sm mb-1">{driver.name}</div>
                    <div className="text-xs text-muted-foreground mb-2">{driver.base_code}</div>
                    <div className="flex flex-wrap gap-1">
                      {driver.specs?.power && (
                        <Badge variant="secondary" className="text-[10px]">{driver.specs.power}</Badge>
                      )}
                      {headroom !== null && !isUnderpowered && (
                        <Badge variant="outline" className="text-[10px] text-green-600">{headroom}% headroom</Badge>
                      )}
                      {isUnderpowered && (
                        <Badge variant="outline" className="text-[10px] text-red-500">Underpowered</Badge>
                      )}
                    </div>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      {selectedDriver && (
        <Button
          onClick={handleAddDriver}
          className="w-full bg-foreground text-white hover:bg-foreground/90"
          data-testid="add-driver-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Driver
        </Button>
      )}
    </div>
  );
}
