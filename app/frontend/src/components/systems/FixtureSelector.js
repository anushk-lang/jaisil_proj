/**
 * Fixture Selection Step
 * Select luminaires with configurator options
 */

import React, { useState, useMemo } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Label } from '@/components/ui/label';
import { Plus, Zap, Search } from 'lucide-react';
import { useDebounce } from '../../hooks/useDebounce';

export default function FixtureSelector({ familyData, configuration, onAdd }) {
  const fixturesComponent = familyData.components.find(c => c.component_type === 'fixtures');
  const allFixtures = fixturesComponent?.options || [];
  
  const [selectedFixture, setSelectedFixture] = useState(null);
  const [selectedOptions, setSelectedOptions] = useState({});
  const [searchTerm, setSearchTerm] = useState('');
  const debouncedSearch = useDebounce(searchTerm, 250);
  const [powerFilter, setPowerFilter] = useState('all');

  // Extract unique power ratings for filter
  const powerOptions = useMemo(() =>
    [...new Set(allFixtures.map(f => f.specs?.power).filter(Boolean))].sort(),
    [allFixtures]
  );

  // Apply filters with debounced search
  const fixtures = useMemo(() =>
    allFixtures.filter(f => {
      const matchesSearch = !debouncedSearch || 
        (f.name || '').toLowerCase().includes(debouncedSearch.toLowerCase()) ||
        (f.base_code || '').toLowerCase().includes(debouncedSearch.toLowerCase());
      const matchesPower = powerFilter === 'all' || f.specs?.power === powerFilter;
      return matchesSearch && matchesPower;
    }),
    [allFixtures, debouncedSearch, powerFilter]
  );

  const handleAddFixture = () => {
    if (!selectedFixture) return;
    
    // Extract wattage from specs for calculation
    const powerStr = selectedFixture.specs?.power || '0W';
    const watts = parseFloat(powerStr.replace(/[^\d.]/g, '')) || 0;
    
    onAdd({
      ...selectedFixture,
      selected_options: selectedOptions,
      calculated_watts: watts  // Add for BOM calculation
    });
    
    // Reset selection
    setSelectedFixture(null);
    setSelectedOptions({});
  };

  return (
    <div className="space-y-6" data-testid="fixture-selector-panel">
      <div>
        <h3 className="text-lg font-medium mb-2">{fixturesComponent?.title}</h3>
        <p className="text-sm text-muted-foreground">
          {fixturesComponent?.description}
        </p>
      </div>

      {/* Search & Filters */}
      <div className="space-y-2">
        <div className="relative">
          <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search fixtures..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-9 h-8 text-xs"
            data-testid="fixture-search-input"
          />
        </div>
        {powerOptions.length > 1 && (
          <div className="flex flex-wrap gap-1">
            <Badge
              variant={powerFilter === 'all' ? 'default' : 'outline'}
              className="cursor-pointer text-[10px]"
              onClick={() => setPowerFilter('all')}
            >All</Badge>
            {powerOptions.map(pw => (
              <Badge
                key={pw}
                variant={powerFilter === pw ? 'default' : 'outline'}
                className="cursor-pointer text-[10px]"
                onClick={() => setPowerFilter(pw)}
              >{pw}</Badge>
            ))}
          </div>
        )}
        <p className="text-[10px] text-muted-foreground">{fixtures.length} of {allFixtures.length} fixtures</p>
      </div>

      {/* Fixture Grid */}
      <div className="grid grid-cols-1 gap-3">
        {fixtures.slice(0, 20).map((fixture) => (
          <Card
            key={fixture.product_id}
            className={`p-4 cursor-pointer transition-all ${
              selectedFixture?.product_id === fixture.product_id
                ? 'ring-2 ring-foreground bg-muted/50'
                : 'hover:border-foreground/30'
            }`}
            onClick={() => setSelectedFixture(fixture)}
            data-testid={`fixture-option-${fixture.base_code}`}
          >
            <div className="flex items-start gap-3">
              {/* Image */}
              <div className="w-16 h-16 bg-muted rounded flex-shrink-0 flex items-center justify-center p-2">
                {fixture.image ? (
                  <img
                    src={fixture.image}
                    alt={fixture.name}
                    className="max-w-full max-h-full object-contain"
                  />
                ) : (
                  <Zap className="w-6 h-6 text-muted-foreground" />
                )}
              </div>

              {/* Details */}
              <div className="flex-1 min-w-0">
                <div className="font-medium text-sm mb-1">{fixture.name}</div>
                <div className="text-xs text-muted-foreground mb-2">
                  {fixture.base_code}
                </div>
                
                {/* Quick Specs */}
                <div className="flex flex-wrap gap-1">
                  {fixture.specs?.power && (
                    <Badge variant="secondary" className="text-[10px]">
                      {fixture.specs.power}
                    </Badge>
                  )}
                  {fixture.specs?.lumens && (
                    <Badge variant="secondary" className="text-[10px]">
                      {fixture.specs.lumens}
                    </Badge>
                  )}
                </div>
              </div>
            </div>
          </Card>
        ))}
        {fixtures.length > 20 && (
          <p className="text-center text-xs text-muted-foreground py-2">
            Showing 20 of {fixtures.length}. Use search to narrow down.
          </p>
        )}
      </div>

      {/* Configurator Options (if fixture selected) */}
      {selectedFixture && Object.keys(selectedFixture.configurator_options || {}).length > 0 && (
        <Card className="p-4 bg-muted/50">
          <h4 className="text-sm font-medium mb-4">Configure Options</h4>
          
          {Object.entries(selectedFixture.configurator_options).map(([optionKey, optionValues]) => (
            <div key={optionKey} className="mb-4">
              <Label className="text-xs uppercase tracking-wide mb-2 block">
                {optionKey.replace(/_/g, ' ')}
              </Label>
              <RadioGroup
                value={selectedOptions[optionKey] || optionValues[0]}
                onValueChange={(value) => setSelectedOptions(prev => ({ ...prev, [optionKey]: value }))}
              >
                {optionValues.map((value) => (
                  <div key={value} className="flex items-center space-x-2">
                    <RadioGroupItem value={value} id={`${optionKey}-${value}`} />
                    <Label htmlFor={`${optionKey}-${value}`} className="text-sm font-normal cursor-pointer">
                      {value}
                    </Label>
                  </div>
                ))}
              </RadioGroup>
            </div>
          ))}
        </Card>
      )}

      {/* Add Button */}
      {selectedFixture && (
        <Button
          onClick={handleAddFixture}
          className="w-full bg-foreground text-white hover:bg-foreground/90"
          data-testid="add-fixture-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add to Configuration
        </Button>
      )}
    </div>
  );
}
