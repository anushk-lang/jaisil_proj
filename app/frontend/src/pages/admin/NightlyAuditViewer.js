import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { toast } from 'sonner';
import { RefreshCw, CheckCircle, AlertTriangle, XCircle, Clock, Shield } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const STATUS_ICONS = {
  PASS: <CheckCircle className="w-4 h-4 text-green-500" />,
  WARN: <AlertTriangle className="w-4 h-4 text-amber-500" />,
  CRITICAL: <XCircle className="w-4 h-4 text-red-500" />,
  INFO: <Shield className="w-4 h-4 text-blue-500" />,
};
const STATUS_COLORS = {
  PASS: 'bg-green-500/10 border-green-500/30',
  WARN: 'bg-amber-500/10 border-amber-500/30',
  CRITICAL: 'bg-red-500/10 border-red-500/30',
  INFO: 'bg-blue-500/10 border-blue-500/30',
  HEALTHY: 'text-green-500',
  WARNING: 'text-amber-500',
};

export default function NightlyAuditViewer() {
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);
  const [running, setRunning] = useState(false);

  const fetchLatest = useCallback(() => {
    fetch(`${BACKEND_URL}/api/pim-admin/audit/latest`).then(r => r.json()).then(setReport).catch(() => {});
    fetch(`${BACKEND_URL}/api/pim-admin/audit/history?limit=5`).then(r => r.json()).then(d => setHistory(d.reports || [])).catch(() => {});
  }, []);

  useEffect(() => { fetchLatest(); }, [fetchLatest]);

  const triggerAudit = async () => {
    setRunning(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/audit/run`, { method: 'POST' });
      const data = await res.json();
      setReport(data);
      toast.success(`Audit complete: ${data.overall_status}`);
      fetchLatest();
    } catch (err) {
      toast.error('Audit failed');
    } finally {
      setRunning(false);
    }
  };

  if (!report || report.message) {
    return (
      <div className="text-center py-12" data-testid="audit-empty">
        <Clock className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
        <p className="text-muted-foreground mb-4">No audits have been run yet</p>
        <Button onClick={triggerAudit} disabled={running}>{running ? 'Running...' : 'Run First Audit'}</Button>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="audit-viewer">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-bold">Latest Audit Report</h2>
            <Badge className={`${STATUS_COLORS[report.overall_status] || ''}`}>
              {report.overall_status}
            </Badge>
          </div>
          <p className="text-xs text-muted-foreground mt-1">
            {new Date(report.generated_at).toLocaleString()} · {report.total_checks} checks · {report.passed} passed · {report.warnings} warnings · {report.critical} critical
          </p>
        </div>
        <Button onClick={triggerAudit} disabled={running} variant="outline" data-testid="run-audit-btn">
          <RefreshCw className={`w-4 h-4 mr-2 ${running ? 'animate-spin' : ''}`} /> {running ? 'Running...' : 'Run Audit'}
        </Button>
      </div>

      {/* Overview cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {report.totals && Object.entries(report.totals).map(([k, v]) => (
          <Card key={k}>
            <CardContent className="p-4 text-center">
              <p className="text-xs uppercase tracking-wider text-muted-foreground">{k.replace(/_/g, ' ')}</p>
              <p className="text-xl font-bold mt-1">{typeof v === 'number' ? v.toLocaleString() : v}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Individual checks */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {Object.entries(report.checks).map(([key, check]) => (
          <Card key={key} className={`border ${STATUS_COLORS[check.status] || ''}`} data-testid={`audit-check-${key}`}>
            <CardContent className="p-4">
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2">
                  {STATUS_ICONS[check.status]}
                  <h3 className="text-sm font-semibold">{key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</h3>
                </div>
                <Badge variant={check.status === 'PASS' ? 'secondary' : 'destructive'} className="text-xs">
                  {check.count !== undefined ? check.count : `${check.missing_from_search || 0} / ${check.extra_in_search || 0}`}
                </Badge>
              </div>
              <p className="text-xs text-muted-foreground">{check.description}</p>
              {check.samples && check.samples.length > 0 && (
                <div className="mt-2 text-xs font-mono bg-muted/30 p-2 rounded max-h-24 overflow-y-auto">
                  {check.samples.map((s, i) => (
                    <div key={i} className="truncate">{typeof s === 'string' ? s : JSON.stringify(s)}</div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Audit History */}
      {history.length > 1 && (
        <div>
          <Separator className="my-4" />
          <h3 className="text-sm font-bold uppercase tracking-wider mb-3">Recent Audit History</h3>
          <div className="space-y-2">
            {history.map((h, i) => (
              <div key={h.audit_id || i} className="flex items-center justify-between text-sm p-2 rounded bg-muted/20">
                <span className="text-xs font-mono text-muted-foreground">{new Date(h.generated_at).toLocaleString()}</span>
                <div className="flex items-center gap-3">
                  <span className="text-xs">{h.passed}/{h.total_checks} passed</span>
                  <Badge variant={h.overall_status === 'HEALTHY' ? 'secondary' : 'outline'} className="text-[10px]">{h.overall_status}</Badge>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
