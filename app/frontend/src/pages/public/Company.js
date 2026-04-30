import React from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import { Card, CardContent } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { ArrowRight, Award, Globe, Zap, Shield, Users, TrendingUp, Lightbulb } from 'lucide-react';
import SEO, { organizationSchema, generateBreadcrumbSchema } from '../../components/SEO';

export default function Company() {
  const stats = [
    { value: '25+', label: 'Years Experience', icon: TrendingUp },
    { value: '50+', label: 'Countries Served', icon: Globe },
    { value: '10,000+', label: 'Projects Delivered', icon: Award },
    { value: '500+', label: 'Product SKUs', icon: Zap }
  ];

  const values = [
    {
      icon: Lightbulb,
      title: 'INNOVATION',
      description: 'Pioneering LED technology and intelligent control systems that push the boundaries of what\'s possible in architectural lighting.'
    },
    {
      icon: Shield,
      title: 'QUALITY',
      description: 'Uncompromising commitment to specification-grade components, rigorous testing, and industry-leading warranties.'
    },
    {
      icon: Users,
      title: 'PARTNERSHIP',
      description: 'Collaborative approach with architects, designers, and specifiers from concept through installation and beyond.'
    },
    {
      icon: Globe,
      title: 'SUSTAINABILITY',
      description: 'Energy-efficient solutions, responsible manufacturing, and circular economy principles driving every decision.'
    }
  ];

  const certifications = [
    'CE Certified',
    'RoHS Compliant',
    'ENEC Approved',
    'LM-80 Tested',
    'IP65-IP68 Rated',
    'IK08-IK10 Impact Resistant',
    'ISO 9001 Quality Management',
    'ISO 14001 Environmental'
  ];

  const timeline = [
    { year: '1998', milestone: 'Founded in the UK', description: 'Established as a specialist LED lighting manufacturer' },
    { year: '2005', milestone: 'European Expansion', description: 'Opened distribution centers across Europe' },
    { year: '2012', milestone: 'Innovation Lab', description: 'Launched R&D facility for next-generation LED systems' },
    { year: '2018', milestone: 'Smart Lighting', description: 'Introduced IoT-enabled intelligent control platforms' },
    { year: '2024', milestone: 'Global Presence', description: 'Serving 50+ countries with 10,000+ completed projects' }
  ];

  const breadcrumbSchema = generateBreadcrumbSchema([
    { name: 'Home', url: 'https://flipbook-gallery-1.preview.emergentagent.com/' },
    { name: 'Company', url: 'https://flipbook-gallery-1.preview.emergentagent.com/company' }
  ]);

  return (
    <>
      <SEO 
        title="About LUMIBRIGHT | UK LED Lighting Manufacturer Since 1998"
        description="LUMIBRIGHT is a leading UK manufacturer of professional LED lighting solutions. 25+ years of innovation, 10,000+ projects delivered, serving architects and designers in 50+ countries. ISO certified, CE approved."
        keywords="about lumibright, LED lighting manufacturer UK, professional lighting company, architectural lighting supplier, commercial lighting manufacturer, lighting company history"
        schema={[organizationSchema, breadcrumbSchema]}
      />
      
      <div className="min-h-screen bg-white pt-[72px]" data-testid="company-page">
      {/* Hero Section */}
      <section 
        className="relative py-32 md:py-40 text-white overflow-hidden"
        style={{
          backgroundImage: 'url(/hero-banner-5.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center'
        }}
      >
        <div className="absolute inset-0 bg-black/65"></div>
        
        <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
          <p className="text-xs uppercase tracking-widest text-white/70 mb-6" style={{fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em'}}>
            ABOUT <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span>
          </p>
          <h1 className="text-5xl sm:text-6xl lg:text-8xl leading-tight uppercase mb-6" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em'}}>
            <span style={{fontWeight: 300}}>INSPIRED BY </span>
            <span style={{fontWeight: 700}}>LIGHT</span>
          </h1>
          <p className="text-lg md:text-xl text-white/90 max-w-3xl mx-auto leading-relaxed" style={{fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7}}>
            A quarter-century of innovation in architectural LED lighting, serving specifiers worldwide
          </p>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="py-12 bg-black text-white">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <div key={index} className="text-center">
                  <Icon className="w-6 h-6 mx-auto mb-3 text-white/70" />
                  <div className="text-3xl md:text-4xl font-bold mb-1" style={{fontFamily: 'Satoshi, system-ui'}}>
                    {stat.value}
                  </div>
                  <div className="text-xs uppercase tracking-wider text-white/70" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>
                    {stat.label}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Company Story */}
      <section className="py-16 md:py-20">
        <div className="max-w-5xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-semibold mb-6 uppercase text-center" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
            <span style={{fontWeight: 300}}>OUR </span>
            <span style={{fontWeight: 700}}>STORY</span>
          </h2>
          <div className="space-y-6 text-base leading-relaxed text-gray-700" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.8}}>
            <p>
              Since 1998, <span style={{fontWeight: 300}}>LUMI</span><span style={{fontWeight: 700}}>BRIGHT</span> has been at the forefront of architectural LED lighting innovation. What began as a vision to revolutionize commercial lighting has evolved into a comprehensive portfolio of specification-grade solutions trusted by architects, designers, and lighting consultants across the globe.
            </p>
            <p>
              Our commitment to excellence is reflected in every product we manufacture. From initial concept through to installation and beyond, we work in close partnership with the design community to develop lighting solutions that meet the most demanding aesthetic and technical requirements. Our in-house R&D team continuously pushes the boundaries of LED technology, delivering innovations in efficacy, color rendering, control integration, and sustainable manufacturing.
            </p>
            <p>
              Headquartered in the United Kingdom with distribution partners worldwide, LUMIBRIGHT combines British design heritage with global manufacturing excellence. Our vertically integrated approach ensures quality control at every stage, from component selection through final testing. Every fixture leaving our facilities carries certifications from leading international standards bodies and is backed by comprehensive warranties that reflect our confidence in long-term performance.
            </p>
          </div>
        </div>
      </section>

      {/* Core Values */}
      <section className="py-16 md:py-20 bg-gray-50">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-semibold mb-12 uppercase text-center" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
            <span style={{fontWeight: 300}}>CORE </span>
            <span style={{fontWeight: 700}}>VALUES</span>
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {values.map((value, index) => {
              const Icon = value.icon;
              return (
                <Card key={index} className="border border-gray-200 hover:border-black transition-all duration-300">
                  <CardContent className="p-8">
                    <Icon className="w-8 h-8 mb-4 text-black" />
                    <h3 className="text-xl font-semibold mb-3 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em', fontWeight: 700}}>
                      {value.title}
                    </h3>
                    <p className="text-sm leading-relaxed text-gray-700" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.7}}>
                      {value.description}
                    </p>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Timeline */}
      <section className="py-16 md:py-20">
        <div className="max-w-5xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-semibold mb-12 uppercase text-center" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
            <span style={{fontWeight: 300}}>OUR </span>
            <span style={{fontWeight: 700}}>JOURNEY</span>
          </h2>
          <div className="space-y-8">
            {timeline.map((item, index) => (
              <div key={index} className="flex gap-8 items-start">
                <div className="flex-shrink-0 w-24 text-right">
                  <span className="text-3xl font-bold" style={{fontFamily: 'Satoshi, system-ui', fontWeight: 700}}>
                    {item.year}
                  </span>
                </div>
                <div className="flex-1 border-l-2 border-black pl-8 pb-8">
                  <h3 className="text-xl font-semibold mb-2 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em'}}>
                    {item.milestone}
                  </h3>
                  <p className="text-sm text-gray-600" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.6}}>
                    {item.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Certifications */}
      <section className="py-16 md:py-20 bg-gray-50">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-semibold mb-4 uppercase text-center" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
            <span style={{fontWeight: 300}}>CERTIFICATIONS & </span>
            <span style={{fontWeight: 700}}>COMPLIANCE</span>
          </h2>
          <p className="text-center text-sm text-gray-600 mb-10 uppercase tracking-wider" style={{fontFamily: 'Inter, system-ui', letterSpacing: '0.15em'}}>
            INTERNATIONALLY RECOGNIZED STANDARDS
          </p>
          <div className="flex flex-wrap justify-center gap-4">
            {certifications.map((cert, index) => (
              <Badge 
                key={index}
                variant="outline" 
                className="px-6 py-3 text-xs uppercase tracking-wider font-semibold border-black/20 hover:border-black transition-colors"
              >
                <Shield className="w-3 h-3 mr-2" />
                {cert}
              </Badge>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 md:py-20 text-center">
        <div className="max-w-4xl mx-auto px-6">
          <h2 className="text-3xl md:text-4xl font-semibold mb-6 uppercase" style={{fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em'}}>
            <span style={{fontWeight: 300}}>READY TO </span>
            <span style={{fontWeight: 700}}>ILLUMINATE?</span>
          </h2>
          <p className="text-base text-gray-600 mb-8 leading-relaxed" style={{fontFamily: 'Inter, system-ui', lineHeight: 1.7}}>
            Discover our complete range of architectural lighting solutions or speak with our specification team
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/products/catalog">
              <Button size="lg" className="uppercase tracking-wider font-semibold">
                BROWSE PRODUCTS
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
            <Link to="/configurator">
              <Button size="lg" variant="outline" className="uppercase tracking-wider font-semibold">
                TRY CONFIGURATOR
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
    </>
  );
}
