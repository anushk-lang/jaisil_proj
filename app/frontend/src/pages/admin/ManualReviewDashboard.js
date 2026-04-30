import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Input } from '../../components/ui/input';
import { toast } from 'sonner';
import { AlertTriangle, CheckCircle, XCircle, FileText, ChevronLeft, ChevronRight, RefreshCw, Shield, BarChart3, Database } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const QUEUE_TABS = [
  { key: 'all', label: 'Overview', icon: BarChart3 },
  { key: 'familyless', label: 'Familyless', icon: AlertTriangle },
  { key: 'orphan', label: 'Orphan Variants', icon: XCircle },
  { key: 'auto_promoted', label: 'Auto-Promoted', icon: CheckCircle },
  { key: 'no_basecode', label: 'No Base Code', icon: FileText },
  { key: 'zero_sku', label: 'Zero SKU Parents', icon: Database },
];

function QueueOverview({ summary }) {
  const cards = [
    { label: 'Familyless Products', count: summary.familyless, color: 'text-red-500', desc: 'Products with no family assignment' },
    { label: 'Orphan Variants', count: summary.orphan, color: 'text-orange-500', desc: 'Variants with no parent link' },
    { label: 'Auto-Promoted Parents', count: summary.auto_promoted, color: 'text-yellow-500', desc: 'Promoted automatically, need validation' },
    { label: 'No Base Code', count: summary.no_basecode, color: 'text-purple-500', desc: 'Search index entries missing base code' },
    { label: 'Zero-SKU Parents', count: summary.zero_sku, color: 'text-blue-500', desc: 'Parents with no variants linked' },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4" data-testid="review-overview">
      {cards.map(c => (
        <Card key={c.label}>
          <CardContent className="p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-muted-foreground">{c.label}</span>
              <span className={`text-2xl font-bold ${c.color}`}>{c.count}</span>
            </div>
            <p className="text-xs text-muted-foreground">{c.desc}</p>
          </CardContent>
        </Card>
      ))}
      <Card className="sm:col-span-2 lg:col-span-3 border-amber-500/30 bg-amber-500/5">
        <CardContent className="p-5 flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-500 flex-shrink-0" />
          <div>
            <p className="text-sm font-semibold">Total Items Requiring Review: {summary.total}</p>
            <p className="text-xs text-muted-foreground">These items were flagged during the PIM migration and require manual validation before production publishing.</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function QueueTable({ queueType }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const pageSize = 25;

  const fetchItems = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/review-queue?queue_type=${queueType}&page=${page}&page_size=${pageSize}`);
      const data = await res.json();
      setItems(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      toast.error('Failed to load queue');
    } finally {
      setLoading(false);
    }
  }, [queueType, page]);

  useEffect(() => { fetchItems(); }, [fetchItems]);

  const handleAction = async (productId, action, extra = {}) => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/review-queue/action`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId, action, ...extra }),
      });
      if (!res.ok) throw new Error('Action failed');
      toast.success(`Action "${action}" applied`);
      fetchItems();
    } catch (err) {
      toast.error(err.message);
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  const columns = {
    familyless: ['Name', 'Base Code', 'Category', 'Object Class', 'Actions'],
    orphan: ['Name', 'Base Code', 'Family', 'Category', 'Actions'],
    auto_promoted: ['Name', 'Base Code', 'Family', 'Category', 'Actions'],
    no_basecode: ['Family', 'Canonical Slug', 'Collection', 'Variants'],
    zero_sku: ['Family', 'Canonical Slug', 'Collection', 'Variants'],
  };

  return (
    <div data-testid={`queue-table-${queueType}`}>
      <div className="flex items-center justify-between mb-4">
        <p className="text-sm text-muted-foreground">{total} items in queue</p>
        <Button variant="ghost" size="sm" onClick={fetchItems} data-testid="refresh-queue">
          <RefreshCw className={`w-4 h-4 mr-1 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </Button>
      </div>

      <Card>
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/30">
                {(columns[queueType] || columns.familyless).map(col => (
                  <TableHead key={col} className="font-bold text-xs uppercase">{col}</TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {items.length === 0 ? (
                <TableRow><TableCell colSpan={5} className="text-center py-12 text-muted-foreground">Queue is empty</TableCell></TableRow>
              ) : items.map(item => (
                <TableRow key={item.product_id} data-testid={`queue-item-${item.product_id}`}>
                  {queueType === 'no_basecode' || queueType === 'zero_sku' ? (
                    <>
                      <TableCell className="font-medium text-sm">{item.family || item.name || '—'}</TableCell>
                      <TableCell className="font-mono text-xs">{item.canonical_slug || '—'}</TableCell>
                      <TableCell className="text-sm">{item.primary_collection || '—'}</TableCell>
                      <TableCell className="text-sm">{item.variant_count ?? '—'}</TableCell>
                    </>
                  ) : (
                    <>
                      <TableCell className="font-medium text-sm max-w-[250px] truncate">{item.name || '—'}</TableCell>
                      <TableCell className="font-mono text-xs">{item.base_code || '—'}</TableCell>
                      <TableCell className="text-sm">{item.family || item.primary_category || '—'}</TableCell>
                      <TableCell className="text-sm">{item.object_class || item.primary_category || '—'}</TableCell>
                      <TableCell>
                        <div className="flex gap-1.5">
                          {queueType === 'familyless' && (
                            <Button variant="outline" size="sm" className="h-7 text-xs" onClick={() => handleAction(item.product_id, 'exclude', { notes: 'Excluded via admin review' })} data-testid="action-exclude">
                              Exclude
                            </Button>
                          )}
                          {queueType === 'orphan' && (
                            <Button variant="outline" size="sm" className="h-7 text-xs" onClick={() => handleAction(item.product_id, 'exclude', { notes: 'Orphan excluded' })} data-testid="action-exclude">
                              Exclude
                            </Button>
                          )}
                          {queueType === 'auto_promoted' && (
                            <>
                              <Button variant="outline" size="sm" className="h-7 text-xs text-green-600" onClick={() => handleAction(item.product_id, 'skip', { notes: 'Validated as parent' })} data-testid="action-validate">
                                Validate
                              </Button>
                              <Button variant="outline" size="sm" className="h-7 text-xs text-red-600" onClick={() => handleAction(item.product_id, 'exclude', { notes: 'Invalid auto-promote' })} data-testid="action-reject">
                                Reject
                              </Button>
                            </>
                          )}
                          <Button variant="ghost" size="sm" className="h-7 text-xs" onClick={() => handleAction(item.product_id, 'skip', { notes: 'Skipped for later' })} data-testid="action-skip">
                            Skip
                          </Button>
                        </div>
                      </TableCell>
                    </>
                  )}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </Card>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-4">
          <p className="text-xs text-muted-foreground">Page {page} of {totalPages}</p>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}><ChevronLeft className="w-4 h-4" /></Button>
            <Button variant="outline" size="sm" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}><ChevronRight className="w-4 h-4" /></Button>
          </div>
        </div>
      )}
    </div>
  );
}

function IntegrityReport() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/integrity-report`)
      .then(r => r.json())
      .then(setReport)
      .catch(() => toast.error('Failed to load integrity report'))
      .finally(() => setLoading(false));
  }, []);

  if (loading || !report) return <div className="py-12 text-center text-muted-foreground">Loading integrity report...</div>;

  return (
    <div className="space-y-6" data-testid="integrity-report">
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {Object.entries(report.totals).map(([k, v]) => (
          <Card key={k}>
            <CardContent className="p-4 text-center">
              <p className="text-xs uppercase tracking-wider text-muted-foreground mb-1">{k.replace(/_/g, ' ')}</p>
              <p className="text-2xl font-bold">{typeof v === 'number' ? v.toLocaleString() : v}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle className="text-sm uppercase tracking-wider">Data Quality Issues</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {Object.entries(report.data_quality).map(([k, v]) => (
              <div key={k} className="flex items-center justify-between p-3 rounded-lg bg-muted/30">
                <span className="text-xs text-muted-foreground">{k.replace(/_/g, ' ')}</span>
                <Badge variant={v === 0 ? 'secondary' : 'destructive'} className="text-xs">{v}</Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle className="text-sm uppercase tracking-wider">Object Class Distribution</CardTitle></CardHeader>
          <CardContent>
            {Object.entries(report.distributions.object_classes).map(([k, v]) => (
              <div key={k} className="flex items-center justify-between py-1.5 border-b border-border/50 last:border-0">
                <span className="text-sm">{k}</span>
                <span className="font-mono text-sm font-medium">{v}</span>
              </div>
            ))}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle className="text-sm uppercase tracking-wider">Collection Distribution</CardTitle></CardHeader>
          <CardContent>
            {Object.entries(report.distributions.collections).map(([k, v]) => (
              <div key={k} className="flex items-center justify-between py-1.5 border-b border-border/50 last:border-0">
                <span className="text-sm">{k || '(none)'}</span>
                <span className="font-mono text-sm font-medium">{v}</span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      <p className="text-xs text-muted-foreground text-right">Generated: {new Date(report.generated_at).toLocaleString()}</p>
    </div>
  );
}

export default function ManualReviewDashboard() {
  const [tab, setTab] = useState('all');
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/review-queue?queue_type=all`)
      .then(r => r.json())
      .then(d => setSummary(d.summary))
      .catch(() => {});
  }, [tab]);

  return (
    <div data-testid="manual-review-dashboard">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight" data-testid="admin-title">PIM Manual Review</h1>
            <p className="text-sm text-muted-foreground mt-1">Data quality management and governance dashboard</p>
          </div>
          <Badge variant="outline" className="text-sm px-3 py-1">
            <Shield className="w-4 h-4 mr-2" /> Admin
          </Badge>
        </div>
      </div>

        <Tabs value={tab} onValueChange={setTab}>
          <TabsList className="mb-6 flex-wrap h-auto gap-1">
            {QUEUE_TABS.map(t => (
              <TabsTrigger key={t.key} value={t.key} className="flex items-center gap-1.5 text-xs" data-testid={`tab-${t.key}`}>
                <t.icon className="w-3.5 h-3.5" />
                {t.label}
                {summary && t.key !== 'all' && summary[t.key] > 0 && (
                  <Badge variant="destructive" className="h-4 w-auto min-w-[18px] text-[10px] px-1">{summary[t.key]}</Badge>
                )}
              </TabsTrigger>
            ))}
            <TabsTrigger value="integrity" className="flex items-center gap-1.5 text-xs" data-testid="tab-integrity">
              <Database className="w-3.5 h-3.5" /> Integrity Report
            </TabsTrigger>
          </TabsList>

          <TabsContent value="all">{summary && <QueueOverview summary={summary} />}</TabsContent>
          {QUEUE_TABS.filter(t => t.key !== 'all').map(t => (
            <TabsContent key={t.key} value={t.key}><QueueTable queueType={t.key} /></TabsContent>
          ))}
          <TabsContent value="integrity"><IntegrityReport /></TabsContent>
        </Tabs>
    </div>
  );
}
