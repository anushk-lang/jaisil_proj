/**
 * Track Selection Step
 */

import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Plus, Cable } from 'lucide-react';

export default function TrackSelector({ familyData, configuration, onAdd }) {
  const tracksComponent = familyData.components.find(c => c.component_type === 'tracks');
  const allTracks = tracksComponent?.options || [];
  
  // Filter tracks by selected mounting type
  const mountingFilter = configuration.mountingFilter;
  const tracks = mountingFilter
    ? allTracks.filter(t => {
        const mt = (t.specs?.mounting_type || '').toLowerCase().replace(/\s+/g, '-');
        return mt.includes(mountingFilter.replace('magnetic-', ''));
      })
    : allTracks;
  
  const [selectedTrack, setSelectedTrack] = useState(null);

  const handleAddTrack = () => {
    if (!selectedTrack) return;
    onAdd(selectedTrack);
    setSelectedTrack(null);
  };

  return (
    <div className="space-y-6" data-testid="track-selector-panel">
      <div>
        <h3 className="text-lg font-medium mb-2">{tracksComponent?.title}</h3>
        <p className="text-sm text-muted-foreground">
          {tracksComponent?.description}
        </p>
      </div>

      {tracks.length === 0 ? (
        <Card className="p-8 text-center">
          <Cable className="w-8 h-8 mx-auto mb-3 text-muted-foreground" />
          <p className="text-sm text-muted-foreground">
            No tracks available for this family. Your backend team can tag compatible tracks.
          </p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 gap-3">
          {tracks.map((track) => (
            <Card
              key={track.product_id}
              className={`p-4 cursor-pointer transition-all ${
                selectedTrack?.product_id === track.product_id
                  ? 'ring-2 ring-foreground bg-muted/50'
                  : 'hover:border-foreground/30'
              }`}
              onClick={() => setSelectedTrack(track)}
              data-testid={`track-option-${track.base_code}`}
            >
              <div className="flex items-start gap-3">
                <div className="w-16 h-16 bg-muted rounded flex-shrink-0 flex items-center justify-center p-2">
                  {track.image ? (
                    <img
                      src={track.image}
                      alt={track.name}
                      className="max-w-full max-h-full object-contain"
                    />
                  ) : (
                    <Cable className="w-6 h-6 text-muted-foreground" />
                  )}
                </div>

                <div className="flex-1">
                  <div className="font-medium text-sm mb-1">{track.name}</div>
                  <div className="text-xs text-muted-foreground">{track.base_code}</div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {selectedTrack && (
        <Button
          onClick={handleAddTrack}
          className="w-full bg-foreground text-white hover:bg-foreground/90"
          data-testid="add-track-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Track
        </Button>
      )}
    </div>
  );
}
