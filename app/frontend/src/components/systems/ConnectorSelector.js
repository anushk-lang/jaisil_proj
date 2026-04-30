/**
 * Connector Selection Step
 */

import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Plus, Box } from 'lucide-react';

export default function ConnectorSelector({ familyData, configuration, onAdd }) {
  const connectorsComponent = familyData.components.find(c => c.component_type === 'connectors');
  const allConnectors = connectorsComponent?.options || [];
  const mountingType = configuration.mountingType || '';
  const connectors = allConnectors.filter(c => {
    const name = (c.name || '').toLowerCase();
    if (mountingType === 'recessed') return !name.includes('surface');
    if (mountingType === 'surface') return !name.includes('recessed');
    return true;
  });
  const [selectedConnector, setSelectedConnector] = useState(null);

  const handleAddConnector = () => {
    if (!selectedConnector) return;
    onAdd(selectedConnector);
    setSelectedConnector(null);
  };

  return (
    <div className="space-y-6" data-testid="connector-selector-panel">
      <div>
        <h3 className="text-lg font-medium mb-2">{connectorsComponent?.title}</h3>
        <p className="text-sm text-muted-foreground">
          {connectorsComponent?.description}
        </p>
      </div>

      {connectors.length === 0 ? (
        <Card className="p-8 text-center">
          <Box className="w-8 h-8 mx-auto mb-3 text-muted-foreground" />
          <p className="text-sm text-muted-foreground">
            No connectors required or available. Click Next to continue.
          </p>
        </Card>
      ) : (
        <div className="space-y-3">
          {connectors.map((connector) => (
            <Card
              key={connector.product_id}
              className={`p-4 cursor-pointer transition-all ${
                selectedConnector?.product_id === connector.product_id
                  ? 'ring-2 ring-foreground bg-muted/50'
                  : 'hover:border-foreground/30'
              }`}
              onClick={() => setSelectedConnector(connector)}
              data-testid={`connector-option-${connector.base_code}`}
            >
              <div className="font-medium text-sm mb-1">{connector.name}</div>
              <div className="text-xs text-muted-foreground">{connector.base_code}</div>
            </Card>
          ))}
        </div>
      )}

      {selectedConnector && (
        <Button
          onClick={handleAddConnector}
          className="w-full bg-foreground text-white hover:bg-foreground/90"
          data-testid="add-connector-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Connector
        </Button>
      )}
    </div>
  );
}
