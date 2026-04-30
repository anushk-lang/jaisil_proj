import React from 'react';
import { Link } from 'react-router-dom';
import SEO from '../../components/SEO';
import { ArrowRight } from 'lucide-react';

export default function CompanyPage() {
  return (
    <>
      <SEO
        title="About Us | LUMIBRIGHT - Inspired by Light"
        description="LUMIBRIGHT - part of the Inspired Holding Group. A vertically integrated global manufacturer of energy-saving, smart LED Lighting solutions. Founded in 2006 in the UK."
        keywords="lumibright company, LED lighting manufacturer, architectural lighting, UK lighting company, about lumibright"
        type="website"
      />

      <div className="min-h-screen bg-white">
        {/* Hero */}
        <section className="relative h-[50vh] min-h-[360px] overflow-hidden bg-black" data-testid="company-hero">
          <img
            src="https://lumibright.co.uk/media/wysiwyg/company.jpg"
            alt="LUMIBRIGHT headquarters"
            className="absolute inset-0 w-full h-full object-cover opacity-40"
          />
          <div className="relative z-10 h-full flex flex-col items-center justify-center text-center px-6">
            <p className="text-[11px] uppercase tracking-widest text-white/50 mb-5" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
              ABOUT US
            </p>
            <h1 className="text-5xl sm:text-6xl lg:text-7xl text-white uppercase leading-none" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.02em' }}>
              <span style={{ fontWeight: 300 }}>LUMI</span>
              <span style={{ fontWeight: 700 }}>BRIGHT</span>
            </h1>
            <p className="text-sm sm:text-base text-white/60 mt-4 max-w-xl" style={{ fontFamily: 'Inter, system-ui', lineHeight: 1.6 }}>
              Part of the Inspired Holding Group of Companies
            </p>
          </div>
        </section>

        {/* Who We Are — restored from old About page */}
        <section className="py-24 sm:py-32 px-6 bg-white" data-testid="company-who-we-are">
          <div className="max-w-6xl mx-auto">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-12 lg:gap-20 items-center">
              <div>
                <p className="text-[11px] uppercase tracking-widest text-gray-400 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
                  WHO WE ARE
                </p>
                <h2 className="text-4xl sm:text-5xl leading-tight uppercase mb-8" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
                  <span style={{ fontWeight: 300 }}>ARCHITECTURAL </span>
                  <span style={{ fontWeight: 700 }}>LIGHTING</span>
                </h2>
                <p className="text-base leading-relaxed mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.8, color: '#555' }}>
                  We design and manufacture specification-grade LED lighting solutions for architects, designers, and specifiers worldwide.
                </p>
                <p className="text-base leading-relaxed" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.8, color: '#555' }}>
                  Every product combines technical precision with aesthetic refinement, engineered for the most demanding commercial and residential projects.
                </p>
              </div>
              <div className="aspect-[4/3] overflow-hidden">
                <img
                  src="https://images.unsplash.com/photo-1730933546122-eef0e318f78f?w=1200&q=85"
                  alt="Architectural lighting"
                  className="w-full h-full object-cover"
                  loading="lazy"
                />
              </div>
            </div>
          </div>
        </section>

        {/* About LUMIBRIGHT — real company content */}
        <section className="py-20 sm:py-28 px-6 bg-gray-50" data-testid="company-about">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl sm:text-4xl uppercase mb-10" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.01em' }}>
              <span style={{ fontWeight: 300 }}>ABOUT </span>
              <span style={{ fontWeight: 700 }}>LUMIBRIGHT</span>
            </h2>
            <div className="space-y-6 text-base leading-relaxed" style={{ fontFamily: 'Inter, system-ui', color: '#555', lineHeight: 1.8 }}>
              <p>
                A vertically integrated global manufacturer of energy-saving, smart LED Lighting solutions across all elements of lighting: Power, Control, Lamps and Luminaries.
              </p>
              <p>
                Founded in 2006 in the UK with a passionate, dedicated team and a longstanding East-West partnership with global infrastructure. Having adopted the principle to thrive and a clear understanding of brand and quality, coupled with continuous development, customized service to suit, high level design &mdash; LUMIBRIGHT has the power to transform lives by providing lighting solutions that contribute to a healthier, sustainable environment.
              </p>
              <p>
                Our commitment is to deliver new lighting technologies, as well as innovative and locally relevant consumer products, that will make a real difference to our customers, consumers and stakeholders across the globe. We believe the best way to do this is through deep understanding of people&rsquo;s needs and desires.
              </p>
              <p>
                Over the past decade LED technology has seen some of the most exciting ground breaking developments to hit the lighting market and we have been there from the beginning, which has been fantastic news for us allowing us to take advantage and utilize technology to create even more elaborate lighting designs.
              </p>
              <p>
                With over 4000 products, we cover all aspects of commercial and domestic lighting, including down lights, bathroom lighting, spotlights, exterior lighting and much more. A truly diverse choice, from cutting edge, minimalistic to elegant classics providing a complete lighting solution.
              </p>
              <p>
                All LUMIBRIGHT products comply with current regulations including CE, SELV, UL, INTERTEK, LVD, PCT, GS, ERP, EMC and ENEC certification allowing all our customers to feel secure in the knowledge that they are purchasing reliable and safe products. This is enforced by our 5 year international warranty.
              </p>
            </div>
          </div>
        </section>

        {/* Vision / Mission / Strength */}
        <section className="bg-black text-white py-20 sm:py-28 px-6" data-testid="company-vms">
          <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-12 md:gap-16">
            {[
              { label: 'VISION', text: 'We aspire to be the best one-stop solution provider for complete electrical, lighting and decorative requirements \u2014 from simple lamps to complete automated sophisticated space illumination projects. We desire to be a LED lighting superstore, providing professional eco-friendly lighting solutions, enabling customers to reduce costs, conserve energy and protect the environment.' },
              { label: 'MISSION', text: 'We are committed to delivering the most innovative effective lighting solutions with world class products and service. We educate and encourage possible value-added LED retro conversations to save planet earth. By doing so we aid individuals, organizations, institutions and governments to save costs with long-term benefits.' },
              { label: 'STRENGTH', text: 'We specialize with tech savvy brands and technological know-how in full scope integrated lighting, signage and home automation for B2B companies for their high-end projects \u2014 ranging from luxury private residences to large-scale commercial property and infrastructure developments. We offer a broad array of quality and innovative technical solutions that cover every application area.' },
            ].map((item) => (
              <div key={item.label}>
                <h3 className="text-xl uppercase mb-6" style={{ fontFamily: 'Satoshi, system-ui' }}>
                  <span style={{ fontWeight: 300 }}>OUR </span>
                  <span style={{ fontWeight: 700 }}>{item.label}</span>
                </h3>
                <p className="text-sm leading-relaxed text-white/60" style={{ fontFamily: 'Inter, system-ui', lineHeight: 1.8 }}>
                  {item.text}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Company Stats */}
        <section className="py-16 sm:py-20 px-6 bg-gray-50" data-testid="company-stats">
          <div className="max-w-5xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-12 text-center">
            {[
              { value: '2006', label: 'FOUNDED' },
              { value: '4,000+', label: 'PRODUCTS' },
              { value: '5 Year', label: 'WARRANTY' },
              { value: '13', label: 'COLLECTIONS' },
            ].map((s, i) => (
              <div key={i}>
                <div className="text-4xl sm:text-5xl mb-2" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 700 }}>{s.value}</div>
                <div className="text-[10px] uppercase tracking-widest text-gray-400" style={{ fontFamily: 'Inter, system-ui', letterSpacing: '0.2em' }}>{s.label}</div>
              </div>
            ))}
          </div>
        </section>

        {/* Certifications */}
        <section className="py-16 sm:py-20 px-6 bg-white" data-testid="company-certifications">
          <div className="max-w-4xl mx-auto text-center">
            <h3 className="text-2xl uppercase mb-8" style={{ fontFamily: 'Satoshi, system-ui' }}>
              <span style={{ fontWeight: 300 }}>CERTIFICATIONS & </span>
              <span style={{ fontWeight: 700 }}>COMPLIANCE</span>
            </h3>
            <div className="flex flex-wrap justify-center gap-4 sm:gap-6">
              {['CE', 'SELV', 'UL', 'INTERTEK', 'LVD', 'PCT', 'GS', 'ERP', 'EMC', 'ENEC'].map(cert => (
                <span key={cert} className="px-4 py-2 border border-gray-200 text-xs uppercase tracking-wider text-gray-500" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500 }}>
                  {cert}
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Featured Projects */}
        <section className="py-24 bg-black text-white" data-testid="company-projects">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-16">
              <p className="text-[11px] uppercase tracking-widest text-white/60 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
                FEATURED PROJECTS
              </p>
              <h2 className="text-4xl sm:text-5xl leading-tight uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
                <span style={{ fontWeight: 400 }}>LIGHTING </span>
                <span style={{ fontWeight: 700 }}>EXCELLENCE</span>
              </h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-1">
              {[
                { img: '/project-luxury-hotel.png', title: 'LUXURY HOTEL', location: 'LONDON, UK' },
                { img: '/project-modern-office.png', title: 'CORPORATE HQ', location: 'NEW YORK, USA' },
                { img: '/project-retail-showroom.png', title: 'FLAGSHIP STORE', location: 'PARIS, FRANCE' }
              ].map((project, i) => (
                <Link key={i} to="/projects" className="group relative aspect-[4/3] overflow-hidden">
                  <img src={project.img} alt={project.title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700" />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent flex flex-col justify-end p-6">
                    <h3 className="text-2xl mb-1 uppercase" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 600, letterSpacing: '0.05em' }}>{project.title}</h3>
                    <p className="text-sm text-white/70 uppercase tracking-wider" style={{ letterSpacing: '0.15em' }}>{project.location}</p>
                  </div>
                </Link>
              ))}
            </div>
            <div className="text-center mt-12">
              <Link to="/projects">
                <button className="px-10 py-4 bg-white text-black rounded-none hover:bg-gray-100 transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
                  VIEW ALL PROJECTS
                </button>
              </Link>
            </div>
          </div>
        </section>

        {/* Innovation */}
        <section className="py-24 bg-white" data-testid="company-innovation">
          <div className="max-w-7xl mx-auto px-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
              <div>
                <p className="text-[11px] uppercase tracking-widest text-gray-400 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
                  INNOVATION
                </p>
                <h2 className="text-4xl sm:text-5xl leading-tight uppercase mb-8" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
                  <span style={{ fontWeight: 400 }}>NEW </span>
                  <span style={{ fontWeight: 700 }}>COLLECTION</span>
                </h2>
                <p className="text-base leading-relaxed mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  Introducing our latest architectural LED lighting collection. Precision-engineered profiles combining technical excellence with minimalist aesthetics.
                </p>
                <p className="text-base leading-relaxed mb-8" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  Every fixture is designed for seamless integration into modern architectural spaces, delivering uncompromising performance and timeless design.
                </p>
                <Link to="/products" className="inline-flex items-center gap-2 px-8 py-4 bg-black text-white rounded-none hover:bg-gray-800 transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
                  DISCOVER COLLECTION <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <img src="/innovation-led-profile.png" alt="LED Profile" className="w-full aspect-square object-cover" loading="lazy" />
                <img src="/innovation-collection.png" alt="New Collection" className="w-full aspect-square object-cover" loading="lazy" />
              </div>
            </div>
          </div>
        </section>

        {/* Applications */}
        <section className="py-24 bg-gray-50" data-testid="company-applications">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-16">
              <p className="text-[11px] uppercase tracking-widest text-gray-400 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
                APPLICATIONS
              </p>
              <h2 className="text-4xl sm:text-5xl leading-tight uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
                <span style={{ fontWeight: 400 }}>LIGHTING FOR </span>
                <span style={{ fontWeight: 700 }}>EVERY SPACE</span>
              </h2>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-1">
              {[
                { img: '/application-office.png', title: 'OFFICE', desc: 'Precision workspace lighting' },
                { img: '/application-retail.png', title: 'RETAIL', desc: 'Product-focused illumination' },
                { img: '/application-hospitality.png', title: 'HOSPITALITY', desc: 'Ambient atmosphere creation' },
                { img: '/application-residential.png', title: 'RESIDENTIAL', desc: 'Luxury home lighting' }
              ].map((app, i) => (
                <Link key={i} to="/applications" className="group relative aspect-[3/4] overflow-hidden bg-white">
                  <img src={app.img} alt={app.title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700" loading="lazy" />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/40 to-transparent flex flex-col justify-end p-6">
                    <h3 className="text-xl mb-2 text-white uppercase" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 600, letterSpacing: '0.05em' }}>{app.title}</h3>
                    <p className="text-sm text-white/80" style={{ fontFamily: 'Inter, system-ui' }}>{app.desc}</p>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>

        {/* Philosophy */}
        <section className="py-24 bg-white" data-testid="company-philosophy">
          <div className="max-w-7xl mx-auto px-6">
            <div className="text-center mb-16">
              <p className="text-[11px] uppercase tracking-widest text-gray-400 mb-6" style={{ fontFamily: 'Inter, system-ui', fontWeight: 500, letterSpacing: '0.25em' }}>
                OUR PHILOSOPHY
              </p>
              <h2 className="text-4xl sm:text-5xl leading-tight uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
                <span style={{ fontWeight: 400 }}>DESIGNED FOR </span>
                <span style={{ fontWeight: 700 }}>PERFECTION</span>
              </h2>
            </div>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center mb-16">
              <img src="/philosophy-precision.png" alt="Precision Engineering" className="w-full aspect-[4/3] object-cover" loading="lazy" />
              <div>
                <h3 className="text-3xl mb-6 uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.01em' }}>
                  <span style={{ fontWeight: 400 }}>TECHNICAL </span>
                  <span style={{ fontWeight: 700 }}>PRECISION</span>
                </h3>
                <p className="text-base leading-relaxed mb-4" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  Every <span style={{ fontWeight: 300 }}>LUMI</span><span style={{ fontWeight: 700 }}>BRIGHT</span> fixture is engineered with meticulous attention to detail. From optical design to thermal management, we obsess over every technical parameter.
                </p>
                <p className="text-base leading-relaxed" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  Our commitment to precision ensures consistent color rendering, optimal light distribution, and exceptional longevity in every product we manufacture.
                </p>
              </div>
            </div>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
              <div className="order-2 lg:order-1">
                <h3 className="text-3xl mb-6 uppercase" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.01em' }}>
                  <span style={{ fontWeight: 400 }}>DESIGN </span>
                  <span style={{ fontWeight: 700 }}>THINKING</span>
                </h3>
                <p className="text-base leading-relaxed mb-4" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  We believe great lighting should be invisible until needed, and remarkable when noticed. Our design philosophy centers on timeless minimalism and architectural integration.
                </p>
                <p className="text-base leading-relaxed" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, lineHeight: 1.7, color: '#666' }}>
                  Working closely with architects and designers worldwide, we create lighting solutions that enhance spaces without overwhelming them, allowing architecture to speak.
                </p>
              </div>
              <img src="/philosophy-design.png" alt="Design Philosophy" className="w-full aspect-[4/3] object-cover order-1 lg:order-2" loading="lazy" />
            </div>
          </div>
        </section>

        {/* Technical Stats */}
        <section className="py-20 bg-gray-50" data-testid="company-technical-stats">
          <div className="max-w-6xl mx-auto px-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-16 text-center">
              {[
                { value: 'CRI 90+', label: 'COLOR RENDERING' },
                { value: '50,000H', label: 'LIFESPAN' },
                { value: '95 LM/W', label: 'EFFICACY' },
                { value: '5 YEARS', label: 'WARRANTY' }
              ].map((stat, i) => (
                <div key={i}>
                  <div className="text-5xl mb-3 uppercase" style={{ fontFamily: 'Satoshi, system-ui', fontWeight: 700, letterSpacing: '-0.02em' }}>{stat.value}</div>
                  <div className="text-xs uppercase tracking-widest" style={{ fontFamily: 'Inter, system-ui', fontWeight: 400, color: '#999', letterSpacing: '0.2em' }}>{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="py-24 bg-black text-center px-6" data-testid="company-cta">
          <div className="max-w-3xl mx-auto">
            <h2 className="text-4xl sm:text-5xl text-white uppercase leading-tight mb-10" style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '-0.015em' }}>
              <span style={{ fontWeight: 300 }}>LET&rsquo;S WORK </span>
              <span style={{ fontWeight: 700 }}>TOGETHER</span>
            </h2>
            <div className="flex flex-wrap justify-center gap-4">
              <Link to="/contact">
                <button className="px-10 py-4 bg-white text-black rounded-none hover:bg-gray-100 transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
                  CONTACT US
                </button>
              </Link>
              <Link to="/products">
                <button className="px-10 py-4 bg-transparent text-white border border-white rounded-none hover:bg-white hover:text-black transition-all uppercase tracking-wider text-sm" style={{ fontWeight: 500, letterSpacing: '0.15em' }}>
                  EXPLORE PRODUCTS
                </button>
              </Link>
            </div>
          </div>
        </section>
      </div>
    </>
  );
}
