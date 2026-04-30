/**
 * Accessory Selection Step
 */

import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Plus, Layers } from 'lucide-react';

export default function AccessorySelector({ familyData, configuration, onAdd }) {
  const accessoriesComponent = familyData.components.find(c => c.component_type === 'accessories');
  const accessories = accessoriesComponent?.options || [];
  
  const [selectedAccessory, setSelectedAccessory] = useState(null);

  const handleAddAccessory = () => {
    if (!selectedAccessory) return;
    onAdd(selectedAccessory);
    setSelectedAccessory(null);
  };

  return (
    <div className="space-y-6" data-testid="accessory-selector-panel">
      <div>
        <h3 className="text-lg font-medium mb-2">{accessoriesComponent?.title}</h3>
        <p className="text-sm text-muted-foreground">
          {accessoriesComponent?.description || 'Optional accessories for your system'}
        </p>
      </div>

      {accessories.length === 0 ? (
        <Card className="p-8 text-center">
          <Layers className="w-8 h-8 mx-auto mb-3 text-muted-foreground" />
          <p className="text-sm text-muted-foreground">
            No accessories currently tagged for this family. Click Next to continue.
          </p>
        </Card>
      ) : (
        <div className="space-y-3">
          {accessories.map((accessory) => (
            <Card
              key={accessory.product_id}
              className={`p-4 cursor-pointer transition-all ${
                selectedAccessory?.product_id === accessory.product_id
                  ? 'ring-2 ring-foreground bg-muted/50'
                  : 'hover:border-foreground/30'
              }`}
              onClick={() => setSelectedAccessory(accessory)}
              data-testid={`accessory-option-${accessory.base_code}`}
            >
              <div className="font-medium text-sm mb-1">{accessory.name}</div>
              <div className="text-xs text-muted-foreground">{accessory.base_code}</div>
            </Card>
          ))}
        </div>
      )}

      {selectedAccessory && (
        <Button
          onClick={handleAddAccessory}
          className="w-full bg-foreground text-white hover:bg-foreground/90"
          data-testid="add-accessory-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Accessory
        </Button>
      )}
    </div>
  );
}
