import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { toast } from 'sonner';
import { FileText, Plus, Trash2, Upload, AlertTriangle, ChevronLeft, ChevronRight } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export default function DatasheetManager() {
  const [datasheets, setDatasheets] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [missing, setMissing] = useState(null);

  // New datasheet form
  const [showForm, setShowForm] = useState(false);
  const [formSlug, setFormSlug] = useState('');
  const [formType, setFormType] = useState('datasheet');
  const [formUrl, setFormUrl] = useState('');
  const [formName, setFormName] = useState('');
  const [formDesc, setFormDesc] = useState('');

  const fetchDatasheets = useCallback(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/datasheets?page=${page}&page_size=25`)
      .then(r => r.json())
      .then(d => { setDatasheets(d.results || []); setTotal(d.total || 0); })
      .catch(() => toast.error('Failed to load datasheets'));
  }, [page]);

  const fetchMissing = useCallback(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/datasheets/missing?limit=10`)
      .then(r => r.json())
      .then(setMissing)
      .catch(() => {});
  }, []);

  useEffect(() => { fetchDatasheets(); fetchMissing(); }, [fetchDatasheets, fetchMissing]);

  const handleCreate = async () => {
    if (!formSlug || !formUrl || !formName) {
      toast.error('Canonical slug, URL, and file name are required');
      return;
    }
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/datasheets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          canonical_slug: formSlug,
          file_type: formType,
          file_url: formUrl,
          file_name: formName,
          description: formDesc,
        }),
      });
      if (!res.ok) throw new Error('Failed to create');
      toast.success('Datasheet created');
      setShowForm(false);
      setFormSlug(''); setFormUrl(''); setFormName(''); setFormDesc('');
      fetchDatasheets();
      fetchMissing();
    } catch (err) {
      toast.error(err.message);
    }
  };

  const handleDelete = async (id) => {
    try {
      await fetch(`${BACKEND_URL}/api/pim-admin/datasheets/${id}`, { method: 'DELETE' });
      toast.success('Deleted');
      fetchDatasheets();
      fetchMissing();
    } catch (err) {
      toast.error('Failed to delete');
    }
  };

  const totalPages = Math.ceil(total / 25);

  return (
    <div className="space-y-6" data-testid="datasheet-manager">
      {/* Stats */}
      {missing && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-xs uppercase tracking-wider text-muted-foreground">Total Datasheets</p>
              <p className="text-2xl font-bold mt-1">{total}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-xs uppercase tracking-wider text-muted-foreground">Families with Datasheets</p>
              <p className="text-2xl font-bold mt-1 text-green-500">{missing.families_with_datasheets}</p>
            </CardContent>
          </Card>
          <Card className="border-amber-500/30">
            <CardContent className="p-4 text-center">
              <p className="text-xs uppercase tracking-wider text-muted-foreground">Families Missing</p>
              <p className="text-2xl font-bold mt-1 text-amber-500">{missing.families_missing_datasheets}</p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold uppercase tracking-wider">All Datasheets</h2>
        <Button onClick={() => setShowForm(!showForm)} data-testid="add-datasheet-btn">
          <Plus className="w-4 h-4 mr-2" /> Add Datasheet
        </Button>
      </div>

      {/* Add form */}
      {showForm && (
        <Card className="p-5 border-[hsl(var(--accent))]/30" data-testid="datasheet-form">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-3">
            <Input placeholder="Canonical slug (e.g., aiken)" value={formSlug} onChange={e => setFormSlug(e.target.value)} data-testid="ds-form-slug" />
            <Select value={formType} onValueChange={setFormType}>
              <SelectTrigger data-testid="ds-form-type"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="datasheet">Datasheet</SelectItem>
                <SelectItem value="spec_sheet">Spec Sheet</SelectItem>
                <SelectItem value="ies">IES File</SelectItem>
                <SelectItem value="ldt">LDT File</SelectItem>
                <SelectItem value="certificate">Certificate</SelectItem>
              </SelectContent>
            </Select>
            <Input placeholder="File URL (e.g., /datasheets/aiken.pdf)" value={formUrl} onChange={e => setFormUrl(e.target.value)} data-testid="ds-form-url" />
            <Input placeholder="File name (display)" value={formName} onChange={e => setFormName(e.target.value)} data-testid="ds-form-name" />
          </div>
          <Input placeholder="Description (optional)" value={formDesc} onChange={e => setFormDesc(e.target.value)} className="mb-3" data-testid="ds-form-desc" />
          <div className="flex gap-2">
            <Button onClick={handleCreate} data-testid="ds-form-submit">Create</Button>
            <Button variant="ghost" onClick={() => setShowForm(false)}>Cancel</Button>
          </div>
        </Card>
      )}

      {/* Datasheets table */}
      <Card>
        <Table>
          <TableHeader>
            <TableRow className="bg-muted/30">
              <TableHead className="font-bold text-xs uppercase">Family</TableHead>
              <TableHead className="font-bold text-xs uppercase">Type</TableHead>
              <TableHead className="font-bold text-xs uppercase">File Name</TableHead>
              <TableHead className="font-bold text-xs uppercase">URL</TableHead>
              <TableHead className="font-bold text-xs uppercase">Created</TableHead>
              <TableHead className="font-bold text-xs uppercase text-right">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {datasheets.length === 0 ? (
              <TableRow><TableCell colSpan={6} className="text-center py-12 text-muted-foreground">No datasheets yet</TableCell></TableRow>
            ) : datasheets.map(ds => (
              <TableRow key={ds.datasheet_id} data-testid={`ds-row-${ds.datasheet_id}`}>
                <TableCell className="font-mono text-xs">{ds.canonical_slug || ds.product_id || '—'}</TableCell>
                <TableCell><Badge variant="outline" className="text-[10px]">{ds.file_type}</Badge></TableCell>
                <TableCell className="text-sm max-w-[200px] truncate">{ds.file_name}</TableCell>
                <TableCell className="text-xs font-mono text-muted-foreground max-w-[150px] truncate">{ds.file_url}</TableCell>
                <TableCell className="text-xs text-muted-foreground">{new Date(ds.created_at).toLocaleDateString()}</TableCell>
                <TableCell className="text-right">
                  <Button variant="ghost" size="sm" className="h-7 text-red-500" onClick={() => handleDelete(ds.datasheet_id)} data-testid={`ds-delete-${ds.datasheet_id}`}>
                    <Trash2 className="w-3 h-3" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </Card>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-xs text-muted-foreground">Page {page} of {totalPages}</p>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}><ChevronLeft className="w-4 h-4" /></Button>
            <Button variant="outline" size="sm" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}><ChevronRight className="w-4 h-4" /></Button>
          </div>
        </div>
      )}

      {/* Missing datasheets preview */}
      {missing && missing.missing.length > 0 && (
        <div>
          <h3 className="text-sm font-bold uppercase tracking-wider mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-500" /> Top Families Missing Datasheets
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
            {missing.missing.map(f => (
              <Card key={f.canonical_slug} className="p-3 cursor-pointer hover:border-[hsl(var(--accent))]/50" onClick={() => { setFormSlug(f.canonical_slug); setShowForm(true); }} data-testid={`missing-ds-${f.canonical_slug}`}>
                <p className="text-sm font-semibold">{f.family}</p>
                <p className="text-xs text-muted-foreground">{f.primary_collection} · {f.variant_count} variants</p>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
