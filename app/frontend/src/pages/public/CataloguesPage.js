import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FileText, Download, Eye, Send } from 'lucide-react';
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import SEO, { generateWebPageSchema } from '../../components/SEO';
import { Label } from '@/components/ui/label';
import { toast } from 'sonner';
import { cataloguesData } from '@/data/cataloguesData';

const CataloguesPage = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('catalogues');
  const [dialogOpen, setDialogOpen] = useState(false);
  const [selectedBrochure, setSelectedBrochure] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    phone: '',
    message: ''
  });

  const handleView = (item, type) => {
    // Navigate to flipbook viewer
    navigate(`/catalogues/${type}/${item.id}`);
  };

  const handleRequestDetails = (item, type) => {
    setSelectedBrochure({ ...item, type });
    setDialogOpen(true);
  };

  const handleFormChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.name.trim() || !formData.email.trim()) {
      toast.error('Please fill in all required fields');
      return;
    }

    setIsSubmitting(true);

    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/brochure-requests`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          brochure_id: selectedBrochure.id,
          brochure_title: selectedBrochure.title,
          brochure_type: selectedBrochure.type,
          name: formData.name,
          email: formData.email,
          company: formData.company || null,
          phone: formData.phone || null,
          message: formData.message || null,
          source_url: window.location.href
        })
      });

      if (!response.ok) {
        throw new Error('Failed to submit request');
      }

      const result = await response.json();

      toast.success('Request submitted successfully!', {
        description: "We'll get back to you shortly with the brochure details."
      });

      // Reset form and close dialog
      setFormData({ name: '', email: '', company: '', phone: '', message: '' });
      setDialogOpen(false);
      setSelectedBrochure(null);

    } catch (error) {
      console.error('Error submitting request:', error);
      toast.error('Failed to submit request', {
        description: 'Please try again or contact us directly.'
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const CatalogueCard = ({ item, type }) => {
    return (
    <Card className="group overflow-hidden hover:shadow-xl transition-all duration-300" data-testid="brochure-card">
      {/* Thumbnail */}
      <div className="relative aspect-[4/5] overflow-hidden bg-slate-50">
        <img
          src={item.thumbnail}
          alt={item.title}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          data-testid="brochure-thumbnail"
          onError={(e) => {
            e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="300" height="400"%3E%3Crect fill="%23f1f5f9" width="300" height="400"/%3E%3Ctext x="50%25" y="50%25" text-anchor="middle" dy=".3em" fill="%2394a3b8" font-size="14"%3ECatalogue%3C/text%3E%3C/svg%3E';
          }}
        />
        {item.featured && (
          <Badge 
            className="absolute top-3 right-3 bg-[hsl(var(--accent))] text-white"
            data-testid="featured-badge"
          >
            Featured
          </Badge>
        )}
      </div>

      {/* Content */}
      <div className="p-4">
        <h3 className="text-sm font-semibold mb-1 line-clamp-2 group-hover:text-[hsl(var(--accent))] transition-colors" data-testid="brochure-title">
          {item.title}
        </h3>
        
        <p className="text-xs text-muted-foreground line-clamp-2 mb-3" data-testid="brochure-description">
          {item.description}
        </p>

        {/* Actions */}
        <div className="flex gap-2">
          <Button
            onClick={() => handleRequestDetails(item, type)}
            className="flex-1 bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90 text-xs h-8"
            variant="default"
            size="sm"
            data-testid="request-details-btn"
          >
            <Send className="w-3 h-3 mr-1" />
            Request Details
          </Button>
          <Button
            onClick={() => handleView(item, type)}
            variant="outline"
            size="sm"
            className="h-8 w-8 p-0"
            data-testid="view-brochure-btn"
          >
            <Eye className="w-3.5 h-3.5" />
          </Button>
        </div>
      </div>
    </Card>
    );
  };

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-background">
      <SEO
        title="Catalogues & Brochures"
        description="Download LUMIBRIGHT product catalogues and technical brochures. Complete lighting specifications, product ranges and application guides."
        type="website"
        schema={generateWebPageSchema('Catalogues', 'Product catalogues and brochures by LUMIBRIGHT', BASE_URL, '/catalogues')}
      />
      {/* Hero Section */}
      <div 
        className="relative pt-24 pb-10 bg-gradient-to-br from-[hsl(184,64%,96%)] via-[hsl(40,33%,98%)] to-[hsl(34,100%,96%)] overflow-hidden"
      >
        <div 
          className="absolute inset-0 opacity-[0.05]"
          style={{
            backgroundImage: 'radial-gradient(circle at 2px 2px, hsl(var(--foreground)) 1px, transparent 0)',
            backgroundSize: '48px 48px'
          }}
        />
        
        <div className="relative max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col items-center text-center">
          <FileText className="w-10 h-10 text-[hsl(var(--accent))] mb-3" />
          <h1 
            className="heading-mixed text-3xl sm:text-4xl lg:text-5xl mb-2"
            style={{ letterSpacing: '0.02em' }}
            data-testid="page-title"
          >
            <span className="thin">PRODUCT</span>{' '}
            <span className="bold">BROCHURES</span>
          </h1>
          <p className="text-muted-foreground text-sm uppercase tracking-wide max-w-2xl">
            Browse our complete lighting brochures and technical guides
          </p>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full max-w-md mx-auto grid-cols-3 mb-8" data-testid="brochure-tabs">
            <TabsTrigger value="catalogues" data-testid="catalogues-tab">
              Catalogues
            </TabsTrigger>
            <TabsTrigger value="quickbooks" data-testid="quickbooks-tab">
              Quick Books
            </TabsTrigger>
            <TabsTrigger value="publications" data-testid="publications-tab">
              Publications
            </TabsTrigger>
          </TabsList>

          <TabsContent value="catalogues" className="mt-0">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
              {cataloguesData.catalogues.map((item) => (
                <CatalogueCard key={item.id} item={item} type="catalogues" />
              ))}
            </div>
          </TabsContent>

          <TabsContent value="quickbooks" className="mt-0">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
              {cataloguesData.quickbooks.map((item) => (
                <CatalogueCard key={item.id} item={item} type="quickbooks" />
              ))}
            </div>
          </TabsContent>

          <TabsContent value="publications" className="mt-0">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
              {cataloguesData.publications.map((item) => (
                <CatalogueCard key={item.id} item={item} type="publications" />
              ))}
            </div>
          </TabsContent>
        </Tabs>
      </div>

      {/* Request Dialog */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-[500px]" data-testid="request-dialog">
          <DialogHeader>
            <DialogTitle data-testid="dialog-title">Request Brochure Details</DialogTitle>
            <DialogDescription data-testid="dialog-description">
              {selectedBrochure && (
                <span className="text-sm">
                  <strong className="text-foreground">{selectedBrochure.title}</strong>
                  <br />
                  <span className="text-xs uppercase text-muted-foreground mt-1 inline-block">
                    {selectedBrochure.type}
                  </span>
                </span>
              )}
            </DialogDescription>
          </DialogHeader>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="name" data-testid="name-label">
                Name <span className="text-red-500">*</span>
              </Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) => handleFormChange('name', e.target.value)}
                placeholder="Your full name"
                required
                data-testid="name-input"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="email" data-testid="email-label">
                Email <span className="text-red-500">*</span>
              </Label>
              <Input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => handleFormChange('email', e.target.value)}
                placeholder="your@email.com"
                required
                data-testid="email-input"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="company" data-testid="company-label">
                Company
              </Label>
              <Input
                id="company"
                value={formData.company}
                onChange={(e) => handleFormChange('company', e.target.value)}
                placeholder="Your company name"
                data-testid="company-input"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="phone" data-testid="phone-label">
                Phone
              </Label>
              <Input
                id="phone"
                value={formData.phone}
                onChange={(e) => handleFormChange('phone', e.target.value)}
                placeholder="+971-50-1234567"
                data-testid="phone-input"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="message" data-testid="message-label">
                Message
              </Label>
              <Textarea
                id="message"
                value={formData.message}
                onChange={(e) => handleFormChange('message', e.target.value)}
                placeholder="Any specific details you'd like to know..."
                rows={3}
                data-testid="message-textarea"
              />
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setDialogOpen(false)}
                disabled={isSubmitting}
                data-testid="cancel-btn"
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={isSubmitting}
                className="bg-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))]/90"
                data-testid="submit-btn"
              >
                {isSubmitting ? 'Submitting...' : 'Submit Request'}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default CataloguesPage;