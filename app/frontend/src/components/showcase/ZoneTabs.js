import React, { useState } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../ui/table';
import { Card, CardContent } from '../ui/card';
import { Button } from '../ui/button';
import { CheckCircle, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const ZoneTabs = ({ zones, applicationSlug }) => {
  const [activeZone, setActiveZone] = useState(zones[0]?.id || '');
  const navigate = useNavigate();

  const handleCategoryClick = (categorySlug) => {
    navigate(`/products/catalog?application=${applicationSlug}&category=${categorySlug}`);
  };

  return (
    <section 
      className="py-16 md:py-24"
      id="zones-section"
      data-testid="application-zones-section"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Section Header */}
        <div className="mb-12 text-center">
          <h2 
            className="text-3xl sm:text-4xl font-semibold uppercase mb-3"
            style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
          >
            <span className="font-light">Solutions by </span>
            <span className="font-bold">Zone</span>
          </h2>
          <p 
            className="text-sm text-gray-600 uppercase tracking-wider"
            style={{ fontFamily: 'Inter, system-ui', letterSpacing: '0.15em' }}
          >
            Tailored lighting for every space
          </p>
        </div>

        <Tabs value={activeZone} onValueChange={setActiveZone} data-testid="application-zones-tabs">
          {/* Zone Navigation */}
          <TabsList className="w-full justify-start mb-8 h-auto p-1 bg-gray-100 rounded-lg flex-wrap">
            {zones.map((zone) => (
              <TabsTrigger
                key={zone.id}
                value={zone.id}
                className="px-6 py-3 text-sm font-semibold uppercase tracking-wider data-[state=active]:bg-black data-[state=active]:text-white"
                data-testid={`zone-tab-${zone.id}`}
              >
                {zone.title}
              </TabsTrigger>
            ))}
          </TabsList>

          {/* Zone Content */}
          {zones.map((zone) => (
            <TabsContent key={zone.id} value={zone.id} className="space-y-8">
              {/* Zone Intent */}
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                <p 
                  className="text-base text-gray-700 italic leading-relaxed"
                  style={{ fontFamily: 'Inter, system-ui' }}
                >
                  {zone.intent}
                </p>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Requirements */}
                <div>
                  <h3 
                    className="text-lg font-semibold uppercase mb-4"
                    style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                  >
                    Key Requirements
                  </h3>
                  <div className="space-y-3">
                    {zone.requirements.map((req, idx) => (
                      <div key={idx} className="flex items-start gap-3">
                        <CheckCircle className="w-5 h-5 text-black flex-shrink-0 mt-0.5" />
                        <span 
                          className="text-sm text-gray-700"
                          style={{ fontFamily: 'Inter, system-ui' }}
                        >
                          {req}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Specifications Table */}
                <div>
                  <h3 
                    className="text-lg font-semibold uppercase mb-4"
                    style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                  >
                    Example Specifications
                  </h3>
                  <Card className="border-gray-200">
                    <CardContent className="p-0">
                      <Table>
                        <TableHeader>
                          <TableRow className="bg-gray-50">
                            <TableHead className="font-semibold text-black uppercase text-xs">
                              Parameter
                            </TableHead>
                            <TableHead className="font-semibold text-black uppercase text-xs">
                              Target Value
                            </TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {zone.specs.map((spec, idx) => (
                            <TableRow key={idx}>
                              <TableCell 
                                className="font-medium text-sm"
                                style={{ fontFamily: 'Inter, system-ui' }}
                              >
                                {spec.label}
                              </TableCell>
                              <TableCell 
                                className="text-sm font-mono text-gray-700"
                                style={{ fontFamily: 'IBM Plex Mono, monospace' }}
                              >
                                {spec.value}
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </CardContent>
                  </Card>
                </div>
              </div>

              {/* Recommended Categories */}
              <div>
                <h3 
                  className="text-lg font-semibold uppercase mb-4"
                  style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                >
                  Recommended Product Categories
                </h3>
                <div className="flex flex-wrap gap-3">
                  {zone.categorySlugs.map((catSlug) => (
                    <Button
                      key={catSlug}
                      variant="outline"
                      onClick={() => handleCategoryClick(catSlug)}
                      className="group"
                      data-testid={`category-cta-${catSlug}`}
                    >
                      <span className="uppercase tracking-wider font-medium">
                        {catSlug.replace(/-/g, ' ')}
                      </span>
                      <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
                    </Button>
                  ))}
                </div>
              </div>
            </TabsContent>
          ))}
        </Tabs>
      </div>
    </section>
  );
};
