/**
 * Data Audit Download Page
 * Comprehensive Excel audit of the entire product database
 */

import React from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { 
  Download, 
  FileSpreadsheet, 
  CheckCircle2,
  Database,
  Layers,
  Route,
  Shield
} from 'lucide-react';

const API_BASE = process.env.REACT_APP_BACKEND_URL || '';

export default function DataAuditDownload() {
  const handleDownload = () => {
    window.location.href = `${API_BASE}/api/download-audit`;
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Hero */}
      <div className="border-b border-border bg-card">
        <div className="max-w-4xl mx-auto px-6 py-12">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-muted text-xs uppercase tracking-wider mb-4">
            <Database className="w-3 h-3" />
            Full Database Audit
          </div>
          
          <h1 className="text-4xl mb-4" style={{fontFamily: 'var(--font-heading)'}}>
            <span className="font-light">Lumibright</span>{' '}
            <span className="font-semibold">Comprehensive Database Audit</span>
          </h1>
          
          <p className="text-muted-foreground max-w-2xl leading-relaxed">
            Complete analysis of 53,679 products across 11 collections, 1,132 families, with URL mapping, 
            data schema analysis, ILUME-DIM system breakdown, and data quality checks.
          </p>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-6 py-12">
        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-12">
          <StatCard label="Total Products" value="53,679" icon={<Database />} />
          <StatCard label="Parent Products" value="3,229" icon={<Layers />} />
          <StatCard label="Excel Sheets" value="11" icon={<FileSpreadsheet />} />
          <StatCard label="Families" value="1,132" icon={<Route />} />
        </div>

        {/* Download Card */}
        <Card className="p-8 mb-12" data-testid="download-card">
          <div className="flex items-start gap-6">
            <div className="p-4 rounded-lg bg-green-50 dark:bg-green-950/20 text-green-600 dark:text-green-400">
              <FileSpreadsheet className="w-12 h-12" />
            </div>
            
            <div className="flex-1">
              <h2 className="text-2xl mb-2" style={{fontFamily: 'var(--font-heading)'}}>
                <span className="font-semibold">11-Sheet Full Database Audit</span>
              </h2>
              
              <p className="text-muted-foreground mb-4">
                ~500KB Excel file with complete product data, URL logic, schema analysis, and quality checks
              </p>
              
              <div className="flex flex-wrap gap-2 mb-6">
                <Badge>Summary</Badge>
                <Badge>Collections x Categories</Badge>
                <Badge>Product Families</Badge>
                <Badge>Parent Products</Badge>
                <Badge>URL Routing Logic</Badge>
                <Badge>Data Schema</Badge>
                <Badge>ILUME-DIM Components</Badge>
                <Badge>Brands</Badge>
                <Badge>Mounting Types</Badge>
                <Badge>Applications</Badge>
                <Badge variant="destructive">Data Quality Checks</Badge>
              </div>
              
              <Button
                size="lg"
                className="bg-[var(--warm-accent)] hover:bg-[var(--warm-accent-hover)] text-white"
                onClick={handleDownload}
                data-testid="download-audit-btn"
              >
                <Download className="w-5 h-5 mr-2" />
                Download Full Audit Excel
              </Button>
            </div>
          </div>
        </Card>

        {/* Sheet Details */}
        <div className="space-y-4 mb-12">
          <h3 className="text-xl font-semibold mb-6" style={{fontFamily: 'var(--font-heading)'}}>
            What's Inside:
          </h3>
          
          <SheetCard number={1} title="Summary" rows={30}
            description="High-level overview: all MongoDB collections with document counts, parent vs variant breakdown, products by collection slug"
          />
          <SheetCard number={2} title="Collections x Categories" rows={175}
            description="Every collection + category combination with total products, parent count, variant count, and family names"
          />
          <SheetCard number={3} title="Product Families" rows={1132}
            description="All 1,132 product families with product counts, associated collections, categories, and sample base codes"
          />
          <SheetCard number={4} title="Parent Products" rows={3229}
            description="All 3,229 parent products with ID, base code, name, family, category, collection, mounting type, application, image status"
          />
          <SheetCard number={5} title="URL Routing Logic" rows={27}
            description="Complete frontend URL mapping: route pattern, React component, description, and example URLs for every page"
            badge="Reference"
          />
          <SheetCard number={6} title="Data Schema (Fields)" rows={137}
            description="All 137 database fields found across products: completeness %, data type, and field purpose notes"
            badge="Schema"
          />
          <SheetCard number={7} title="ILUME-DIM Components" rows={273}
            description="Full breakdown of the ILUME-DIM magnetic system: 273 components by type (fixtures, tracks, drivers, connectors, accessories)"
            badge="System"
          />
          <SheetCard number={8} title="Brands" rows={13}
            description="All 13 brands with product counts and parent counts per brand"
          />
          <SheetCard number={9} title="Mounting Types" rows={28}
            description="All 28 mounting types with product counts"
          />
          <SheetCard number={10} title="Applications" rows={9}
            description="All 9 application categories with recommended categories and featured collections"
          />
          <SheetCard number={11} title="Data Quality Checks" rows={8}
            description="Automated quality checks: missing collections, missing families, missing images, duplicate base codes, and severity ratings"
            badge="Quality"
            badgeColor="red"
          />
        </div>

        <Separator className="my-12" />

        {/* Info */}
        <Card className="p-6 bg-muted/30">
          <div className="flex items-start gap-3">
            <Shield className="w-5 h-5 text-muted-foreground mt-0.5" />
            <div>
              <h3 className="font-semibold mb-2">About This Audit</h3>
              <p className="text-sm text-muted-foreground">
                Generated from the live MongoDB database. The "Parent Products" sheet contains the 3,229 primary products 
                (excluding variant SKUs) for a manageable review. The "Data Quality Checks" sheet highlights areas 
                that need attention. Use the "URL Routing Logic" sheet to understand how every page maps to data.
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}


function StatCard({ label, value, icon }) {
  return (
    <Card className="p-4" data-testid={`stat-${label.toLowerCase().replace(/\s/g, '-')}`}>
      <div className="flex items-center gap-3">
        <div className="text-muted-foreground">{icon}</div>
        <div>
          <div className="text-2xl font-semibold">{value}</div>
          <div className="text-xs text-muted-foreground">{label}</div>
        </div>
      </div>
    </Card>
  );
}


function SheetCard({ number, title, rows, description, badge, badgeColor = 'default' }) {
  return (
    <Card className="p-5 hover:shadow-md transition-shadow">
      <div className="flex items-start gap-4">
        <div className="flex-shrink-0 w-10 h-10 rounded-lg bg-[var(--warm-accent)]/10 text-[var(--warm-accent)] flex items-center justify-center text-base font-bold">
          {number}
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <h4 className="font-semibold">{title}</h4>
            {badge && (
              <Badge 
                variant={badgeColor === 'red' ? 'destructive' : 'secondary'} 
                className="text-[10px]"
              >
                {badge}
              </Badge>
            )}
            <span className="text-xs text-muted-foreground ml-auto">
              {rows.toLocaleString()} rows
            </span>
          </div>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {description}
          </p>
        </div>
      </div>
    </Card>
  );
}
