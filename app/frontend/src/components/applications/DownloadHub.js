import React from 'react';
import { Card } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import { Download, FileText, Boxes, BookOpen, Wrench } from 'lucide-react';
import { toast } from 'sonner';

export const DownloadHub = ({ applicationName, applicationSlug }) => {
  const downloadOptions = [
    { 
      icon: FileText, 
      label: 'IES/LDT Files', 
      description: 'Photometric data for lighting calculations',
      format: 'IES, LDT'
    },
    { 
      icon: Boxes, 
      label: 'Revit Families', 
      description: 'BIM objects for architectural integration',
      format: 'RFA, RVT'
    },
    { 
      icon: BookOpen, 
      label: 'Datasheets & Cut Sheets', 
      description: 'Complete product specifications and dimensions',
      format: 'PDF'
    },
    { 
      icon: Wrench, 
      label: 'Installation Guides', 
      description: 'Technical installation and commissioning instructions',
      format: 'PDF'
    }
  ];

  const handleDownload = (type) => {
    toast.info(`${type} download requested`, {
      description: `We'll prepare the ${applicationName} ${type.toLowerCase()} package and send it to your registered email.`
    });
  };

  return (
    <Card className="p-6 md:p-8" data-testid="download-hub">
      <div className="text-center mb-8">
        <h3 
          className="text-2xl font-semibold mb-3"
          style={{ fontFamily: 'Satoshi, system-ui' }}
        >
          Technical Documentation Hub
        </h3>
        <p 
          className="text-sm text-[hsl(var(--muted-foreground))] max-w-2xl mx-auto"
          style={{ fontFamily: 'Inter, system-ui' }}
        >
          Download complete technical packages for {applicationName} lighting specification
        </p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {downloadOptions.map((option, idx) => {
          const Icon = option.icon;
          return (
            <div 
              key={idx}
              className="flex flex-col items-center text-center p-4 rounded-lg bg-[hsl(var(--muted))] hover:bg-[hsl(var(--accent))]/10 transition-colors group"
              data-testid={`download-option-${option.label.toLowerCase().replace(/\s/g, '-')}`}
            >
              <div className="p-3 rounded-full bg-[hsl(var(--accent))]/10 mb-3 group-hover:bg-[hsl(var(--accent))]/20 transition-colors">
                <Icon className="h-6 w-6 text-[hsl(var(--accent))]" />
              </div>
              <p 
                className="text-sm font-medium mb-1"
                style={{ fontFamily: 'Inter, system-ui' }}
              >
                {option.label}
              </p>
              <p className="text-xs text-[hsl(var(--muted-foreground))] mb-3 min-h-[32px]">
                {option.description}
              </p>
              <Badge variant="outline" className="text-xs mb-3">
                {option.format}
              </Badge>
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => handleDownload(option.label)}
                className="w-full"
                data-testid={`download-btn-${option.label.toLowerCase().replace(/\s/g, '-')}`}
              >
                <Download className="h-3.5 w-3.5 mr-1.5" />
                Download
              </Button>
            </div>
          );
        })}
      </div>
    </Card>
  );
};