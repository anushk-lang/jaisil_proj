import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { Separator } from '../../components/ui/separator';
import { toast } from 'sonner';
import { Lock, Unlock, Shield, Clock, FileText, ChevronDown, ChevronUp } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

function AuditLogViewer({ collection }) {
  const [logs, setLogs] = useState([]);
  useEffect(() => {
    const params = collection ? `?collection=${collection}&limit=30` : '?limit=30';
    fetch(`${BACKEND_URL}/api/pim-admin/taxonomy/audit-log${params}`)
      .then(r => r.json())
      .then(d => setLogs(d.logs || []))
      .catch(() => {});
  }, [collection]);

  if (logs.length === 0) return <p className="text-xs text-muted-foreground py-4">No changes recorded yet.</p>;

  return (
    <div className="space-y-2 max-h-64 overflow-y-auto">
      {logs.map(log => (
        <div key={log.log_id} className="flex items-start gap-3 p-2 rounded bg-muted/20 text-xs">
          <Clock className="w-3.5 h-3.5 text-muted-foreground mt-0.5 flex-shrink-0" />
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <Badge variant="outline" className="text-[9px]">{log.action}</Badge>
              <span className="font-mono text-muted-foreground">{log.collection}</span>
              {log.key_value && <span className="font-medium">{log.key_value}</span>}
            </div>
            {log.notes && <p className="text-muted-foreground mt-0.5">{log.notes}</p>}
            <p className="text-muted-foreground mt-0.5">{new Date(log.timestamp).toLocaleString()}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

function TaxonomyEntries({ collection, keyField }) {
  const [entries, setEntries] = useState([]);
  const [expanded, setExpanded] = useState(false);

  useEffect(() => {
    if (!expanded) return;
    fetch(`${BACKEND_URL}/api/pim-admin/taxonomy/${collection}/entries`)
      .then(r => r.json())
      .then(d => setEntries(d.entries || []))
      .catch(() => {});
  }, [collection, expanded]);

  return (
    <div>
      <button
        className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
        onClick={() => setExpanded(!expanded)}
        data-testid={`expand-${collection}`}
      >
        {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
        {expanded ? 'Hide' : 'View'} entries
      </button>
      {expanded && entries.length > 0 && (
        <div className="mt-2 max-h-48 overflow-y-auto rounded border border-border/50">
          <Table>
            <TableBody>
              {entries.map((e, i) => (
                <TableRow key={i} className="text-xs">
                  <TableCell className="font-mono font-medium py-1.5">{e[keyField] || '—'}</TableCell>
                  <TableCell className="text-muted-foreground py-1.5">
                    {Object.entries(e).filter(([k]) => k !== keyField && k !== '_id').slice(0, 3).map(([k, v]) => (
                      <span key={k} className="mr-3">{k}: <strong>{String(v).substring(0, 30)}</strong></span>
                    ))}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  );
}

export default function TaxonomyProtection() {
  const [collections, setCollections] = useState([]);
  const [locking, setLocking] = useState(new Set());
  const [auditCollection, setAuditCollection] = useState(null);

  const fetchCollections = useCallback(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/taxonomy`)
      .then(r => r.json())
      .then(d => setCollections(d.collections || []))
      .catch(() => toast.error('Failed to load taxonomy'));
  }, []);

  useEffect(() => { fetchCollections(); }, [fetchCollections]);

  const handleToggleLock = async (collection, currentlyLocked) => {
    setLocking(prev => new Set(prev).add(collection));
    try {
      const action = currentlyLocked ? 'unlock' : 'lock';
      await fetch(`${BACKEND_URL}/api/pim-admin/taxonomy/${collection}/${action}`, { method: 'POST' });
      toast.success(`${collection} ${action}ed`);
      fetchCollections();
    } catch { toast.error('Action failed'); }
    finally { setLocking(prev => { const n = new Set(prev); n.delete(collection); return n; }); }
  };

  const lockedCount = collections.filter(c => c.locked).length;

  return (
    <div className="space-y-6" data-testid="taxonomy-protection">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Taxonomy Protection</h1>
        <p className="text-sm text-muted-foreground mt-1">Lock controlled vocabularies to prevent unauthorized changes</p>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Total Taxonomies</p>
            <p className="text-2xl font-bold mt-1">{collections.length}</p>
          </CardContent>
        </Card>
        <Card className="border-green-500/20">
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Locked</p>
            <p className="text-2xl font-bold mt-1 text-green-500">{lockedCount}</p>
          </CardContent>
        </Card>
        <Card className="border-amber-500/20">
          <CardContent className="p-4 text-center">
            <p className="text-xs uppercase tracking-wider text-muted-foreground">Unlocked</p>
            <p className="text-2xl font-bold mt-1 text-amber-500">{collections.length - lockedCount}</p>
          </CardContent>
        </Card>
      </div>

      {/* Taxonomy List */}
      <Card>
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/30">
                <TableHead className="font-bold text-xs uppercase">Taxonomy</TableHead>
                <TableHead className="font-bold text-xs uppercase">Collection</TableHead>
                <TableHead className="font-bold text-xs uppercase">Entries</TableHead>
                <TableHead className="font-bold text-xs uppercase">Status</TableHead>
                <TableHead className="font-bold text-xs uppercase">Locked At</TableHead>
                <TableHead className="font-bold text-xs uppercase text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {collections.map(c => (
                <TableRow key={c.collection} data-testid={`taxonomy-row-${c.collection}`}>
                  <TableCell>
                    <div>
                      <p className="text-sm font-semibold">{c.label}</p>
                      <TaxonomyEntries collection={c.collection} keyField={c.key_field} />
                    </div>
                  </TableCell>
                  <TableCell className="font-mono text-xs text-muted-foreground">{c.collection}</TableCell>
                  <TableCell className="text-sm font-medium">{c.count}</TableCell>
                  <TableCell>
                    {c.locked ? (
                      <Badge className="bg-green-500/10 text-green-600 border-green-500/30">
                        <Lock className="w-3 h-3 mr-1" /> Locked
                      </Badge>
                    ) : (
                      <Badge variant="outline" className="text-amber-600 border-amber-500/30">
                        <Unlock className="w-3 h-3 mr-1" /> Unlocked
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">
                    {c.locked_at ? new Date(c.locked_at).toLocaleString() : '—'}
                  </TableCell>
                  <TableCell className="text-right">
                    <Button
                      variant={c.locked ? 'outline' : 'default'}
                      size="sm"
                      className="h-7 text-xs"
                      disabled={locking.has(c.collection)}
                      onClick={() => handleToggleLock(c.collection, c.locked)}
                      data-testid={`toggle-lock-${c.collection}`}
                    >
                      {c.locked ? (
                        <><Unlock className="w-3 h-3 mr-1" /> Unlock</>
                      ) : (
                        <><Lock className="w-3 h-3 mr-1" /> Lock</>
                      )}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </Card>

      {/* Audit Log */}
      <div>
        <Separator className="mb-6" />
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-bold uppercase tracking-wider flex items-center gap-2">
            <FileText className="w-4 h-4" /> Taxonomy Change Audit Log
          </h2>
          {auditCollection && (
            <Badge variant="outline" className="cursor-pointer text-xs" onClick={() => setAuditCollection(null)}>
              {auditCollection} <span className="ml-1">x</span>
            </Badge>
          )}
        </div>
        <div className="flex gap-2 mb-3 flex-wrap">
          {collections.map(c => (
            <Button
              key={c.collection}
              variant={auditCollection === c.collection ? 'default' : 'outline'}
              size="sm"
              className="h-6 text-[10px]"
              onClick={() => setAuditCollection(auditCollection === c.collection ? null : c.collection)}
            >
              {c.label}
            </Button>
          ))}
        </div>
        <Card className="p-4">
          <AuditLogViewer collection={auditCollection} />
        </Card>
      </div>
    </div>
  );
}
