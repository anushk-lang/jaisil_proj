import React from 'react';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '../ui/accordion';
import { Card, CardContent } from '../ui/card';
import { Button } from '../ui/button';
import { CheckCircle, ArrowRight, FileText } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const ResourcesAndFAQ = ({ resources, faqs, applicationSlug }) => {
  const navigate = useNavigate();

  return (
    <section 
      className="py-16 md:py-24 bg-gray-50 border-t border-gray-200"
      data-testid="application-resources-section"
    >
      <div className="max-w-5xl mx-auto px-6">
        {/* Resources Section */}
        <div className="mb-16">
          <div className="mb-8 text-center">
            <h2 
              className="text-3xl sm:text-4xl font-semibold uppercase mb-3"
              style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
            >
              <span className="font-light">Design </span>
              <span className="font-bold">Resources</span>
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            {resources.map((resource, idx) => (
              <Card key={idx} className="border-gray-200 bg-white">
                <CardContent className="p-6">
                  <div className="flex items-start gap-3 mb-4">
                    <FileText className="w-5 h-5 text-black flex-shrink-0 mt-0.5" />
                    <h3 
                      className="text-lg font-semibold uppercase"
                      style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                    >
                      {resource.title}
                    </h3>
                  </div>
                  <ul className="space-y-2">
                    {resource.items.map((item, iIdx) => (
                      <li key={iIdx} className="flex items-start gap-2">
                        <CheckCircle className="w-4 h-4 text-black flex-shrink-0 mt-0.5" />
                        <span 
                          className="text-sm text-gray-700"
                          style={{ fontFamily: 'Inter, system-ui' }}
                        >
                          {item}
                        </span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* CTA to Full Catalog */}
          <div className="text-center">
            <Button
              size="lg"
              onClick={() => navigate(`/products/catalog?application=${applicationSlug}`)}
              className="uppercase tracking-wider font-semibold"
              data-testid="resources-catalog-cta"
            >
              Browse All Products
              <ArrowRight className="w-4 h-4 ml-2" />
            </Button>
          </div>
        </div>

        {/* FAQ Section */}
        <div data-testid="application-faq-section">
          <div className="mb-8 text-center">
            <h2 
              className="text-3xl sm:text-4xl font-semibold uppercase mb-3"
              style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
            >
              <span className="font-light">Frequently Asked </span>
              <span className="font-bold">Questions</span>
            </h2>
          </div>

          <Accordion type="single" collapsible className="space-y-4">
            {faqs.map((faq, idx) => (
              <AccordionItem 
                key={idx} 
                value={`faq-${idx}`}
                className="border border-gray-200 rounded-lg px-6 bg-white"
                data-testid={`faq-item-${idx}`}
              >
                <AccordionTrigger 
                  className="text-left font-semibold hover:no-underline"
                  style={{ fontFamily: 'Satoshi, system-ui' }}
                >
                  {faq.question}
                </AccordionTrigger>
                <AccordionContent 
                  className="text-sm text-gray-700 leading-relaxed pt-2"
                  style={{ fontFamily: 'Inter, system-ui', lineHeight: '1.7' }}
                >
                  {faq.answer}
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </div>
    </section>
  );
};
