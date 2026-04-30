import React from 'react';
import { Button } from '../ui/button';
import { Card } from '../ui/card';
import { Download, Mail } from 'lucide-react';

/**
 * B2B conversion module for downloading guides and contacting consultants
 * Per design guidelines: Primary conversion element for professional buyers
 */
export const DownloadLightingGuideCTA = ({ applicationName, applicationSlug }) => {
  const handleDownload = () => {
    // TODO: Implement actual PDF download when available
    console.log(`Requesting spec pack for ${applicationSlug}`);
    alert(`Lighting guide for ${applicationName} - Contact sales@lumibright.com to receive the complete specification package.`);
  };

  const handleContact = () => {
    // TODO: Open contact form or mailto
    window.location.href = 'mailto:sales@lumibright.com?subject=Lighting Consultation Request - ' + applicationName;
  };

  return (
    <Card 
      className="p-8 bg-gradient-to-br from-gray-50 to-white border-gray-200/60"
      data-testid="download-guide-cta"
    >
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
        <div className="space-y-2">
          <h3 
            className="text-xl font-semibold"
            style={{fontFamily: 'Satoshi, system-ui'}}
          >
            Need Technical Specifications?
          </h3>
          <p 
            className="text-sm text-gray-600 max-w-xl"
            style={{fontFamily: 'Inter, system-ui', lineHeight: 1.6}}
          >
            Download our comprehensive lighting guide with photometric data, recommended layouts, and specification sheets for {applicationName.toLowerCase()} applications.
          </p>
        </div>
        
        <div className="flex flex-wrap gap-3">
          <Button 
            onClick={handleDownload}
            variant="default"
            size="lg"
            className="bg-gray-900 text-white hover:bg-gray-800"
            data-testid="download-guide-btn"
          >
            <Download className="mr-2 h-4 w-4" />
            Request Spec Pack
          </Button>
          <Button 
            onClick={handleContact}
            variant="outline"
            size="lg"
            data-testid="contact-consultant-btn"
          >
            <Mail className="mr-2 h-4 w-4" />
            Contact Consultant
          </Button>
        </div>
      </div>
    </Card>
  );
};
