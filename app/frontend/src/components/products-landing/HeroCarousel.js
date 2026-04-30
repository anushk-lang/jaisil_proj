import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../ui/button';
import { Carousel, CarouselContent, CarouselItem, CarouselNext, CarouselPrevious } from '../ui/carousel';
import { ArrowRight } from 'lucide-react';
import Autoplay from 'embla-carousel-autoplay';
import BrandName from '../BrandName';
import { heroImages } from '../../data/productsLandingData';

export function HeroCarousel() {
  const navigate = useNavigate();
  const plugin = React.useRef(
    Autoplay({ delay: 5000, stopOnInteraction: true })
  );

  return (
    <section className="relative" data-testid="products-hero">
      <Carousel plugins={[plugin.current]} className="w-full" opts={{ align: 'start', loop: true }}>
        <CarouselContent>
          {heroImages.map((hero, idx) => (
            <CarouselItem key={idx}>
              <div className="relative h-[50vh] md:h-[55vh] lg:h-[55vh] overflow-hidden">
                <img src={hero.url} alt={`${hero.title} - ${hero.subtitle}`} className="w-full h-full object-cover" loading={idx === 0 ? 'eager' : 'lazy'} style={{ filter: 'brightness(0.5) contrast(1.15)' }} />
                <div className="absolute inset-0 flex flex-col items-center justify-center text-center px-4">
                  <p className="text-xs md:text-sm tracking-[0.3em] text-white/60 mb-3">{hero.subtitle}</p>
                  <h1 className="text-4xl md:text-6xl lg:text-7xl heading-mixed text-white/95 mb-4" style={{ lineHeight: 1.1 }}>
                    {hero.title.split(' ').map((word, i) => (
                      <React.Fragment key={i}>{i > 0 && ' '}<span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span></React.Fragment>
                    ))}
                  </h1>
                  <div className="h-[1px] w-24 bg-[hsl(var(--accent))] mb-4"></div>
                  <p className="text-sm md:text-base text-white/50 font-light tracking-wide max-w-md" style={{ fontFamily: 'var(--font-body)' }}>
                    <BrandName name="LUMIBRIGHT" /> Professional LED Solutions
                  </p>
                </div>
              </div>
            </CarouselItem>
          ))}
        </CarouselContent>
        <CarouselPrevious className="absolute left-4 top-1/2 -translate-y-1/2 z-10 bg-white/10 hover:bg-white/20 text-white border-none" />
        <CarouselNext className="absolute right-4 top-1/2 -translate-y-1/2 z-10 bg-white/10 hover:bg-white/20 text-white border-none" />
      </Carousel>

      <div className="bg-gradient-to-b from-muted/30 to-transparent py-8 border-b border-border">
        <div className="max-w-[1600px] mx-auto px-5 sm:px-8 lg:px-12 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm text-muted-foreground font-light tracking-wide" style={{ fontFamily: 'var(--font-body)' }}>Explore our complete range of specification-grade LED lighting</p>
          </div>
          <Button variant="outline" className="border-[hsl(var(--accent))] text-[hsl(var(--accent))] hover:bg-[hsl(var(--accent))] hover:text-foreground" onClick={() => navigate('/products/catalog')} data-testid="products-browse-all-btn">
            BROWSE ALL PRODUCTS <ArrowRight className="w-4 h-4 ml-2" />
          </Button>
        </div>
      </div>
    </section>
  );
}
