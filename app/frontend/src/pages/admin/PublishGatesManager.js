import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { Checkbox } from '../../components/ui/checkbox';
import { toast } from 'sonner';
import {
  Globe, EyeOff, CheckCircle, XCircle, AlertTriangle,
  ChevronLeft, ChevronRight, RefreshCw, Search, Loader2
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

function PublishChecklist({ checks }) {
  if (!checks) return null;
  return (
    <div className="space-y-1.5 mt-2">
      {Object.entries(checks).map(([key, check]) => (
        <div key={key} className="flex items-center gap-2 text-xs">
          {check.pass ? (
            <CheckCircle className="w-3.5 h-3.5 text-green-500 flex-shrink-0" />
          ) : (
            <XCircle className="w-3.5 h-3.5 text-red-500 flex-shrink-0" />
          )}
          <span className={check.pass ? 'text-muted-foreground' : 'text-red-600 font-medium'}>
            {key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
            {!check.pass && check.reason && ` — ${check.reason}`}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function PublishGatesManager() {
  const [families, setFamilies] = useState([]);
  const [total, setTotal] = useState(0);
  const [publishedCount, setPublishedCount] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selected, setSelected] = useState(new Set());
  const [expandedSlug, setExpandedSlug] = useState(null);
  const [checkResults, setCheckResults] = useState({});
  const [publishing, setPublishing] = useState(new Set());

  const fetchFamilies = useCallback(() => {
    const params = new URLSearchParams({ page, page_size: 25 });
    if (search) params.set('q', search);
    if (statusFilter) params.set('status_filter', statusFilter);
    fetch(`${BACKEND_URL}/api/pim-admin/publish-overview?${params}`)
      .then(r => r.json())
      .then(d => {
        setFamilies(d.families || []);
        setTotal(d.total || 0);
        setPublishedCount(d.published_count || 0);
      })
      .catch(() => toast.error('Failed to load publish overview'));
  }, [page, search, statusFilter]);

  useEffect(() => { fetchFamilies(); }, [fetchFamilies]);

  const handlePublish = async (slug) => {
    setPublishing(prev => new Set(prev).add(slug));
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/publish/${slug}`, { method: 'POST' });
      const data = await res.json();
      if (data.published) {
        toast.success(`Published: ${slug}`);
      } else {
        toast.error(`Cannot publish: ${data.blocking_reasons?.join(', ')}`);
        setCheckResults(prev => ({ ...prev, [slug]: data.checks }));
        setExpandedSlug(slug);
      }
      fetchFamilies();
    } catch { toast.error('Publish failed'); }
    finally { setPublishing(prev => { const n = new Set(prev); n.delete(slug); return n; }); }
  };

  const handleUnpublish = async (slug) => {
    setPublishing(prev => new Set(prev).add(slug));
    try {
      await fetch(`${BACKEND_URL}/api/pim-admin/unpublish/${slug}`, { method: 'POST' });
      toast.success(`Unpublished: ${slug}`);
      fetchFamilies();
    } catch { toast.error('Unpublish failed'); }
    finally { setPublishing(prev => { const n = new Set(prev); n.delete(slug); return n; }); }
  };

  const handleBulk = async (action) => {
    if (selected.size === 0) return toast.error('Select families first');
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/bulk-publish`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ slugs: Array.from(selected), action }),
      });
      const data = await res.json();
      toast.success(`Bulk ${action}: ${data.successful}/${data.total} successful`);
      setSelected(new Set());
      fetchFamilies();
    } catch { toast.error('Bulk action failed'); }
  };

  const toggleSelect = (slug) => {
    setSelected(prev => {
      const n = new Set(prev);
      n.has(slug) ? n.delete(slug) : n.add(slug);
      return n;
    });
  };

  const toggleSelectAll = () => {
    if (selected.size === families.length) {
      setSelected(new Set());
    } else {
      setSelected(new Set(families.map(f => f.canonical_slug)));
    }
  };

  const totalPages = Math.ceil(total / 25);
  const draftCount = total - publishedCount;

  return (
    <div className="space-y-6" data-testid="publish-gates-manager">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Publish Gates</h1>
          <p className="text-sm text-muted-foreground mt-1">Manage family publishing status and readiness checks</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <Card className="cursor-pointer hover:border-foreground/20" onClick={() => { setStatusFilter(''); setPage(1); }}>
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Total Families</p>
            <p className="text-2xl font-bold mt-1">{total.toLocaleString()}</p>
          </CardContent>
        </Card>
        <Card className="cursor-pointer hover:border-green-500/40" onClick={() => { setStatusFilter('published'); setPage(1); }}>
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Published</p>
            <p className="text-2xl font-bold mt-1 text-green-500">{publishedCount}</p>
          </CardContent>
        </Card>
        <Card className="cursor-pointer hover:border-amber-500/40" onClick={() => { setStatusFilter('draft'); setPage(1); }}>
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Draft</p>
            <p className="text-2xl font-bold mt-1 text-amber-500">{draftCount}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Ready to Publish</p>
            <p className="text-2xl font-bold mt-1 text-blue-500">
              {families.filter(f => f.is_ready && !f.published).length}+
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 max-w-sm">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search families..."
            value={search}
            onChange={e => { setSearch(e.target.value); setPage(1); }}
            className="pl-10"
            data-testid="publish-search"
          />
        </div>
        {statusFilter && (
          <Badge variant="outline" className="cursor-pointer" onClick={() => setStatusFilter('')}>
            {statusFilter} <XCircle className="w-3 h-3 ml-1" />
          </Badge>
        )}
        <div className="flex-1" />
        {selected.size > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-muted-foreground">{selected.size} selected</span>
            <Button size="sm" onClick={() => handleBulk('publish')} data-testid="bulk-publish-btn">
              <Globe className="w-3.5 h-3.5 mr-1.5" /> Publish Selected
            </Button>
            <Button size="sm" variant="outline" onClick={() => handleBulk('unpublish')} data-testid="bulk-unpublish-btn">
              <EyeOff className="w-3.5 h-3.5 mr-1.5" /> Unpublish Selected
            </Button>
          </div>
        )}
        <Button variant="ghost" size="sm" onClick={fetchFamilies}>
          <RefreshCw className="w-4 h-4" />
        </Button>
      </div>

      {/* Table */}
      <Card>
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/30">
                <TableHead className="w-10">
                  <Checkbox checked={selected.size === families.length && families.length > 0} onCheckedChange={toggleSelectAll} data-testid="select-all-checkbox" />
                </TableHead>
                <TableHead className="font-bold text-xs uppercase">Family</TableHead>
                <TableHead className="font-bold text-xs uppercase">Collection</TableHead>
                <TableHead className="font-bold text-xs uppercase">Variants</TableHead>
                <TableHead className="font-bold text-xs uppercase">Readiness</TableHead>
                <TableHead className="font-bold text-xs uppercase">Status</TableHead>
                <TableHead className="font-bold text-xs uppercase text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {families.length === 0 ? (
                <TableRow><TableCell colSpan={7} className="text-center py-12 text-muted-foreground">No families found</TableCell></TableRow>
              ) : families.map(f => (
                <React.Fragment key={f.canonical_slug}>
                  <TableRow
                    className={`${selected.has(f.canonical_slug) ? 'bg-accent/5' : ''} ${expandedSlug === f.canonical_slug ? 'border-b-0' : ''}`}
                    data-testid={`publish-row-${f.canonical_slug}`}
                  >
                    <TableCell>
                      <Checkbox checked={selected.has(f.canonical_slug)} onCheckedChange={() => toggleSelect(f.canonical_slug)} />
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded bg-muted/30 flex items-center justify-center overflow-hidden flex-shrink-0">
                          {f.primary_image ? <img src={f.primary_image} alt="" className="w-full h-full object-cover" /> : <Globe className="w-4 h-4 text-muted-foreground" />}
                        </div>
                        <div>
                          <p className="text-sm font-semibold">{f.family || '—'}</p>
                          <p className="text-xs text-muted-foreground font-mono">{f.canonical_slug}</p>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell className="text-sm">{f.primary_collection || '—'}</TableCell>
                    <TableCell className="text-sm">{f.variant_count || 0}</TableCell>
                    <TableCell>
                      <button
                        className="flex items-center gap-1.5 cursor-pointer"
                        onClick={() => setExpandedSlug(expandedSlug === f.canonical_slug ? null : f.canonical_slug)}
                        data-testid={`readiness-${f.canonical_slug}`}
                      >
                        <Badge variant={f.is_ready ? 'secondary' : 'destructive'} className="text-[10px]">
                          {f.readiness_score}
                        </Badge>
                        {f.is_ready ? (
                          <CheckCircle className="w-3.5 h-3.5 text-green-500" />
                        ) : (
                          <AlertTriangle className="w-3.5 h-3.5 text-amber-500" />
                        )}
                      </button>
                    </TableCell>
                    <TableCell>
                      {f.published ? (
                        <Badge className="bg-green-500 text-white text-[10px]">Published</Badge>
                      ) : (
                        <Badge variant="outline" className="text-[10px]">Draft</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      {f.published ? (
                        <Button variant="ghost" size="sm" className="h-7 text-xs" onClick={() => handleUnpublish(f.canonical_slug)} disabled={publishing.has(f.canonical_slug)} data-testid={`unpublish-${f.canonical_slug}`}>
                          {publishing.has(f.canonical_slug) ? <Loader2 className="w-3 h-3 animate-spin" /> : <EyeOff className="w-3 h-3 mr-1" />} Unpublish
                        </Button>
                      ) : (
                        <Button size="sm" className="h-7 text-xs" onClick={() => handlePublish(f.canonical_slug)} disabled={publishing.has(f.canonical_slug) || !f.is_ready} data-testid={`publish-${f.canonical_slug}`}>
                          {publishing.has(f.canonical_slug) ? <Loader2 className="w-3 h-3 animate-spin" /> : <Globe className="w-3 h-3 mr-1" />} Publish
                        </Button>
                      )}
                    </TableCell>
                  </TableRow>
                  {expandedSlug === f.canonical_slug && (
                    <TableRow className="bg-muted/10">
                      <TableCell colSpan={7} className="px-6 py-3">
                        <p className="text-xs font-bold uppercase tracking-wider mb-2">Publish Readiness Checks</p>
                        {checkResults[f.canonical_slug] ? (
                          <PublishChecklist checks={checkResults[f.canonical_slug]} />
                        ) : (
                          <p className="text-xs text-muted-foreground">Click "Publish" to run detailed checks, or expand to view status.</p>
                        )}
                      </TableCell>
                    </TableRow>
                  )}
                </React.Fragment>
              ))}
            </TableBody>
          </Table>
        </div>
      </Card>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-xs text-muted-foreground">Page {page} of {totalPages} ({total} families)</p>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}><ChevronLeft className="w-4 h-4" /></Button>
            <Button variant="outline" size="sm" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}><ChevronRight className="w-4 h-4" /></Button>
          </div>
        </div>
      )}
    </div>
  );
}
