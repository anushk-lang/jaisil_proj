import React from 'react';
import { Card, CardContent } from '../ui/card';
import { Clock, Shield, Smartphone, Droplet, Sunrise, Wifi, Leaf, Volume2 } from 'lucide-react';

const iconMap = {
  Clock,
  Shield,
  Smartphone,
  Droplet,
  Sunrise,
  Wifi,
  Leaf,
  Volume2
};

export const TrendCards = ({ trends }) => {
  return (
    <section 
      className="py-16 md:py-24 bg-gray-50 border-y border-gray-200"
      data-testid="application-trends-section"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Section Header */}
        <div className="mb-12 text-center">
          <h2 
            className="text-3xl sm:text-4xl font-semibold uppercase mb-3"
            style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.01em' }}
          >
            <span className="font-light">Innovation & </span>
            <span className="font-bold">Trends</span>
          </h2>
          <p 
            className="text-sm text-gray-600 uppercase tracking-wider"
            style={{ fontFamily: 'Inter, system-ui', letterSpacing: '0.15em' }}
          >
            What's new in lighting design
          </p>
        </div>

        {/* Trends Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {trends.map((trend) => {
            const IconComponent = iconMap[trend.icon] || Clock;
            return (
              <Card 
                key={trend.id}
                className="border-gray-200 hover:border-black transition-colors duration-300 bg-white"
                data-testid={`trend-card-${trend.id}`}
              >
                <CardContent className="p-6">
                  <div className="w-10 h-10 bg-black rounded-lg flex items-center justify-center mb-4">
                    <IconComponent className="w-5 h-5 text-white" />
                  </div>
                  <h3 
                    className="text-base font-semibold uppercase mb-2"
                    style={{ fontFamily: 'Satoshi, system-ui', letterSpacing: '0.02em' }}
                  >
                    {trend.title}
                  </h3>
                  <p 
                    className="text-sm text-gray-600 leading-relaxed"
                    style={{ fontFamily: 'Inter, system-ui', lineHeight: '1.6' }}
                  >
                    {trend.description}
                  </p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>
    </section>
  );
};
