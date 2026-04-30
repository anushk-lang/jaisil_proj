/**
 * Finish Selector - Body finish / color selection
 */
import React from 'react';
import { Card } from '@/components/ui/card';
import { Check } from 'lucide-react';
import { Badge } from '@/components/ui/badge';

const FINISH_OPTIONS = [
  {
    id: 'black',
    title: 'Black With Sand',
    color: '#1a1a1a',
    textColor: '#fff',
    accent: '#333',
  },
  {
    id: 'white',
    title: 'White With Sand',
    color: '#f5f5f0',
    textColor: '#333',
    accent: '#ddd',
  }
];

export default function FinishSelector({ configuration, onSelect }) {
  const selected = configuration.bodyFinish;

  return (
    <div className="space-y-4" data-testid="finish-selector">
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground mb-1">Body Finish</h3>
        <p className="text-lg font-medium">Choose Color</p>
        <p className="text-sm text-muted-foreground">Select the finish for your track and modules</p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {FINISH_OPTIONS.map((option) => {
          const isSelected = selected === option.id;
          return (
            <Card
              key={option.id}
              onClick={() => onSelect(option.id)}
              className={`
                relative cursor-pointer transition-all duration-200 overflow-hidden
                ${isSelected 
                  ? 'ring-2 ring-foreground' 
                  : 'hover:shadow-md'
                }
              `}
              data-testid={`finish-${option.id}`}
            >
              <div
                className="h-32 flex items-center justify-center"
                style={{ backgroundColor: option.color }}
              >
                <div className="w-24 h-3 rounded-full" style={{ backgroundColor: option.accent }} />
                {/* Fixture dots */}
                <div className="absolute" style={{ top: '55%' }}>
                  <div className="flex gap-6">
                    {[0,1,2].map(i => (
                      <div key={i} className="w-2 h-2 rounded-full" style={{ backgroundColor: '#d4a44a', opacity: 0.7 }} />
                    ))}
                  </div>
                </div>
              </div>
              <div className="p-3 text-center">
                <div className="flex items-center justify-center gap-2">
                  <div className="w-4 h-4 rounded-full border-2" style={{ backgroundColor: option.color, borderColor: option.accent }} />
                  <span className="text-sm font-medium">{option.title}</span>
                  {isSelected && <Check className="w-4 h-4 text-foreground" />}
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
