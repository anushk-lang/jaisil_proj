import React, { useState } from 'react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Textarea } from '../../components/ui/textarea';
import { Card, CardContent } from '../../components/ui/card';
import { Mail, Phone, MapPin, Clock, Send } from 'lucide-react';
import { toast } from 'sonner';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function Contact() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    phone: '',
    subject: '',
    message: ''
  });
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);

    // Simulate form submission
    setTimeout(() => {
      toast.success('Message sent successfully! We\'ll respond within 24 hours.');
      setFormData({ name: '', email: '', company: '', phone: '', subject: '', message: '' });
      setSubmitting(false);
    }, 1000);
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const contactInfo = [
    {
      icon: MapPin,
      title: 'HEAD OFFICE',
      details: ['LUMIBRIGHT UK Limited', 'Innovation Centre', 'London, United Kingdom']
    },
    {
      icon: Phone,
      title: 'TELEPHONE',
      details: ['+44 (0) 20 1234 5678', '+44 (0) 20 1234 5679 (Sales)']
    },
    {
      icon: Mail,
      title: 'EMAIL',
      details: ['info@lumibright.co.uk', 'sales@lumibright.co.uk', 'support@lumibright.co.uk']
    },
    {
      icon: Clock,
      title: 'BUSINESS HOURS',
      details: ['Monday - Friday: 9:00 - 18:00 GMT', 'Saturday: 10:00 - 14:00 GMT', 'Sunday: Closed']
    }
  ];

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Contact', url: 'https://flipbook-gallery-1.preview.emergentagent.com/contact' }
  ]);

  return (
    <>
      <SEO 
        title="Contact Us | Get in Touch with LUMIBRIGHT Lighting Specialists"
        description="Contact LUMIBRIGHT for lighting project enquiries, technical support, or product information. Speak with our specification team. Phone: +44 (0) 20 1234 5678 | Email: info@lumibright.co.uk"
        keywords="contact lumibright, lighting enquiry, technical support, sales contact, UK lighting supplier contact, specification team"
        schema={breadcrumbSchema}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="contact-page">
      {/* Hero Section */}
      <section 
        className="relative py-32 text-white text-center overflow-hidden"
        style={{
          backgroundImage: 'url(/hero-banner-3.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        <div className="absolute inset-0 bg-black/65"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            GET IN TOUCH
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-8xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em'}}>
            <span style={{fontWeight: 300}}>CONTACT </span>
            <span style={{fontWeight: 700}}>US</span>
          </h1>
          <p className="text-lg text-white/90 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            Speak with our specification team about your lighting project requirements
          </p>
        </div>
      </section>

      {/* Contact Info Cards */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {contactInfo.map((info, index) => {
              const Icon = info.icon;
              return (
                <Card key={index} className="border border-gray-200">
                  <CardContent className="p-6 text-center">
                    <Icon className="w-6 h-6 mx-auto mb-4 text-black" />
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-gray-500 mb-3" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>
                      {info.title}
                    </h3>
                    <div className="space-y-1">
                      {info.details.map((detail, i) => (
                        <p key={i} className="text-sm text-gray-700" style={{fontFamily: 'Inter, system-ui'}}>
                          {detail}
                        </p>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Contact Form */}
      <section className="py-16 md:py-20">
        <div className="max-w-4xl mx-auto px-6">
          <div className="mb-10 text-center">
            <h2 className="text-3xl md:text-4xl font-semibold mb-3 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
              <span style={{fontWeight: 300}}>SEND US A </span>
              <span style={{fontWeight: 700}}>MESSAGE</span>
            </h2>
            <p className="text-sm text-gray-600 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>
              WE'LL RESPOND WITHIN 24 HOURS
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                  FULL NAME *
                </label>
                <Input
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  required
                  placeholder="John Smith"
                  className="h-12"
                  data-testid="contact-name-input"
                />
              </div>
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                  EMAIL ADDRESS *
                </label>
                <Input
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  placeholder="john@company.com"
                  className="h-12"
                  data-testid="contact-email-input"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                  COMPANY / ORGANIZATION
                </label>
                <Input
                  name="company"
                  value={formData.company}
                  onChange={handleChange}
                  placeholder="Company Name"
                  className="h-12"
                  data-testid="contact-company-input"
                />
              </div>
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                  PHONE NUMBER
                </label>
                <Input
                  name="phone"
                  type="tel"
                  value={formData.phone}
                  onChange={handleChange}
                  placeholder="+44 20 1234 5678"
                  className="h-12"
                  data-testid="contact-phone-input"
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                SUBJECT *
              </label>
              <Input
                name="subject"
                value={formData.subject}
                onChange={handleChange}
                required
                placeholder="Project Enquiry / Technical Support / General Question"
                className="h-12"
                data-testid="contact-subject-input"
              />
            </div>

            <div>
              <label className="text-xs font-semibold uppercase tracking-wider text-gray-700 mb-2 block" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.1em'}}>
                MESSAGE *
              </label>
              <Textarea
                name="message"
                value={formData.message}
                onChange={handleChange}
                required
                placeholder="Tell us about your project requirements, technical questions, or how we can help..."
                rows={6}
                className="resize-none"
                data-testid="contact-message-input"
              />
            </div>

            <div className="text-center pt-4">
              <Button 
                type="submit" 
                size="lg"
                disabled={submitting}
                className="uppercase tracking-wider font-semibold min-w-[200px]"
                data-testid="contact-submit-btn"
              >
                {submitting ? 'SENDING...' : (
                  <>
                    SEND MESSAGE
                    <Send className="w-4 h-4 ml-2" />
                  </>
                )}
              </Button>
            </div>

            <p className="text-xs text-center text-gray-500 mt-4" style={{fontFamily: 'Inter, system-ui'}}>
              By submitting this form, you agree to our privacy policy and terms of service.
            </p>
          </form>
        </div>
      </section>

      {/* Map or Additional Info Section */}
      <section className="py-16 bg-gray-50 border-t border-gray-200">
        <div className="max-w-5xl mx-auto px-6 text-center">
          <h3 className="text-2xl font-semibold mb-4 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em'}}>
            <span style={{fontWeight: 300}}>DISTRIBUTION </span>
            <span style={{fontWeight: 700}}>NETWORK</span>
          </h3>
          <p className="text-base text-gray-700 leading-relaxed max-w-3xl mx-auto" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.7}}>
            With distribution partners across Europe, Middle East, Asia, and Americas, <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span> ensures rapid delivery and local technical support for projects worldwide. Contact us to find your nearest distributor or discuss direct procurement for large-scale installations.
          </p>
        </div>
      </section>
    </div>
    </>
  );
}
