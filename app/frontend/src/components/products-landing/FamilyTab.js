import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { ArrowRight, FolderTree, Search, X } from 'lucide-react';
import { getFamilyUrl } from '../../utils/productUrl';

export function FamilyTab({ families, familySearch, setFamilySearch, loading }) {
  const filteredFamilies = families.filter(family => {
    if (!family || !family.name) return false;
    if (familySearch && !family.name.toLowerCase().includes(familySearch.toLowerCase())) return false;
    return true;
  });

  return (
    <>
      <div className="text-center mb-12">
        <h2 className="text-4xl md:text-5xl lg:text-6xl heading-mixed mb-4 leading-tight">
          <span className="thin">BROWSE BY</span><br/>
          <span className="bold">FAMILY / SERIES</span>
        </h2>
        <p className="caption-two-word text-lg mt-4">PRODUCT GROUPS</p>
      </div>

      <div className="max-w-2xl mx-auto mb-12">
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
          <Input type="text" placeholder="Search families by name (e.g., COCO, BUDDY, REFLEXO, REC)..." value={familySearch} onChange={(e) => setFamilySearch(e.target.value)} className="pl-12 h-14 text-base" data-testid="family-search-input" />
          {familySearch && (
            <button onClick={() => setFamilySearch('')} className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors">
              <X className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      <div className="text-center mb-8">
        <p className="text-sm text-muted-foreground">
          {familySearch ? <>Showing {filteredFamilies.length} of {families.length} families</> : <>{families.length} product families available</>}
        </p>
      </div>

      {filteredFamilies.length === 0 && !loading && (
        <div className="text-center py-20">
          <FolderTree className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
          <h3 className="text-lg heading-mixed mb-2">
            <span className="thin">NO</span> <span className="bold">FAMILIES FOUND</span>
          </h3>
          <p className="text-sm text-muted-foreground mb-6">No families match "{familySearch}"</p>
          <Button variant="outline" onClick={() => setFamilySearch('')}>Clear Search</Button>
        </div>
      )}

      {filteredFamilies.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {filteredFamilies.map(family => {
            const rawImageUrl = family.image_url || '';
            let imageUrl;
            if (!rawImageUrl) {
              imageUrl = null;
            } else if (rawImageUrl.startsWith('/product-images/')) {
              imageUrl = `${rawImageUrl}?v2`;
            } else if (rawImageUrl.startsWith('/files/')) {
              imageUrl = rawImageUrl.replace('/files/', '/product-images/');
            } else if (rawImageUrl.startsWith('http') && rawImageUrl.includes('erp.ihgind.com') && rawImageUrl.includes('/files/')) {
              const filename = rawImageUrl.split('/files/').pop();
              imageUrl = `/product-images/${filename}`;
            } else if (rawImageUrl.startsWith('http')) {
              const backendUrl = process.env.REACT_APP_BACKEND_URL;
              imageUrl = `${backendUrl}/api/proxy-image?url=${encodeURIComponent(rawImageUrl)}`;
            } else {
              imageUrl = null;
            }

            return (
              <Link key={family.slug} to={getFamilyUrl(family.collection_slug || 'lumi-arc', family.name)} className="group" data-testid={`family-card-${family.slug}`}>
                <Card className="overflow-hidden hover:shadow-2xl transition-all duration-500 border-2 hover:border-[hsl(var(--accent))] group-hover:-translate-y-1" style={{ minHeight: '360px', padding: '0' }}>
                  <div className="relative overflow-hidden flex items-center justify-center p-6" style={{ height: '280px', background: 'linear-gradient(to bottom, hsl(var(--muted)/0.3), hsl(var(--muted)/0.5))' }}>
                    {imageUrl ? (
                      <>
                        <img src={imageUrl} alt={`${family.name} product family`} className="max-w-full max-h-full transition-all duration-700 object-contain" style={{ filter: 'grayscale(100%) brightness(0.9) contrast(1.1)' }} loading="lazy" onError={(e) => { e.target.style.display = 'none'; e.target.parentElement.querySelector('.fallback-icon').style.display = 'flex'; }} />
                        <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none" style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255, 235, 180, 0.85) 0%, rgba(255, 220, 120, 0.45) 25%, transparent 60%)', mixBlendMode: 'screen', filter: 'blur(35px)' }} />
                        <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none" style={{ background: 'radial-gradient(circle at 50% 45%, rgba(255, 255, 255, 0.6) 0%, transparent 35%)', mixBlendMode: 'overlay', filter: 'blur(18px)' }} />
                      </>
                    ) : null}
                    <div className={`fallback-icon w-full h-full items-center justify-center bg-gradient-to-b from-gray-50 to-gray-100 ${imageUrl ? 'hidden' : 'flex'}`}>
                      <FolderTree className="w-16 h-16 text-muted-foreground" />
                    </div>
                  </div>
                  <div className="p-6 space-y-3" style={{ background: 'white' }}>
                    <h4 className="text-lg heading-mixed group-hover:text-[hsl(var(--accent))] transition-colors leading-tight">
                      {family.name.split(' ').map((word, i) => (
                        <React.Fragment key={i}>{i > 0 && ' '}<span className={i % 2 === 0 ? 'thin' : 'bold'}>{word}</span></React.Fragment>
                      ))}
                    </h4>
                    <div className="flex items-baseline gap-2 text-sm">
                      <span className="text-2xl font-bold text-[hsl(var(--accent))]">{family.total_products || family.product_count || 0}</span>
                      <span className="text-muted-foreground">Products</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-[hsl(var(--accent))] font-medium group-hover:gap-3 transition-all">
                      <span>BROWSE</span><ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </Card>
              </Link>
            );
          })}
        </div>
      )}
    </>
  );
}
