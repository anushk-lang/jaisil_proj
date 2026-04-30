import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Badge } from '../../components/ui/badge';
import { Separator } from '../../components/ui/separator';
import { toast } from 'sonner';
import {
  CheckCircle, XCircle, AlertTriangle, RefreshCw, Shield,
  Link2, GitBranch, FileSearch, Loader2
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const SEVERITY_CONFIG = {
  critical: { icon: XCircle, color: 'text-red-500', bg: 'bg-red-500/10 border-red-500/30' },
  warning: { icon: AlertTriangle, color: 'text-amber-500', bg: 'bg-amber-500/10 border-amber-500/30' },
};

const TYPE_ICONS = {
  duplicate_slug: Link2,
  empty_slug: XCircle,
  bad_slug_format: FileSearch,
  orphan_search_entry: GitBranch,
  missing_from_search: GitBranch,
  variant_in_search_index: AlertTriangle,
};

export default function CanonicalValidation() {
  const [report, setReport] = useState(null);
  const [running, setRunning] = useState(false);

  const runValidation = useCallback(async () => {
    setRunning(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/pim-admin/canonical-validation`);
      const data = await res.json();
      setReport(data);
      if (data.status === 'CLEAN') toast.success('Canonical validation: CLEAN');
      else if (data.status === 'CRITICAL') toast.error(`${data.critical} critical issues found`);
      else toast.warning(`${data.warnings} warnings found`);
    } catch { toast.error('Validation failed'); }
    finally { setRunning(false); }
  }, []);

  useEffect(() => { runValidation(); }, [runValidation]);

  return (
    <div className="space-y-6" data-testid="canonical-validation">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Canonical Validation</h1>
          <p className="text-sm text-muted-foreground mt-1">Route integrity, duplicate detection, and slug validation</p>
        </div>
        <Button onClick={runValidation} disabled={running} variant="outline" data-testid="run-validation-btn">
          {running ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <RefreshCw className="w-4 h-4 mr-2" />}
          {running ? 'Validating...' : 'Run Validation'}
        </Button>
      </div>

      {!report ? (
        <div className="text-center py-12">
          <Loader2 className="w-8 h-8 mx-auto mb-3 animate-spin text-muted-foreground" />
          <p className="text-muted-foreground">Running canonical validation...</p>
        </div>
      ) : (
        <>
          {/* Status Overview */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <Card className={report.status === 'CLEAN' ? 'border-green-500/30' : report.status === 'CRITICAL' ? 'border-red-500/30' : 'border-amber-500/30'}>
              <CardContent className="p-4 text-center">
                <p className="text-xs uppercase tracking-wider text-muted-foreground">Status</p>
                <div className="flex items-center justify-center gap-2 mt-2">
                  {report.status === 'CLEAN' ? (
                    <CheckCircle className="w-5 h-5 text-green-500" />
                  ) : report.status === 'CRITICAL' ? (
                    <XCircle className="w-5 h-5 text-red-500" />
                  ) : (
                    <AlertTriangle className="w-5 h-5 text-amber-500" />
                  )}
                  <span className={`text-lg font-bold ${report.status === 'CLEAN' ? 'text-green-500' : report.status === 'CRITICAL' ? 'text-red-500' : 'text-amber-500'}`}>
                    {report.status}
                  </span>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4 text-center">
                <p className="text-xs uppercase tracking-wider text-muted-foreground">Search Documents</p>
                <p className="text-2xl font-bold mt-1">{report.total_search_documents?.toLocaleString()}</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4 text-center">
                <p className="text-xs uppercase tracking-wider text-muted-foreground">Parent Products</p>
                <p className="text-2xl font-bold mt-1">{report.total_parent_products?.toLocaleString()}</p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4 text-center">
                <p className="text-xs uppercase tracking-wider text-muted-foreground">Issues Found</p>
                <p className={`text-2xl font-bold mt-1 ${report.total_issues === 0 ? 'text-green-500' : 'text-amber-500'}`}>
                  {report.total_issues}
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Clean state */}
          {report.status === 'CLEAN' && (
            <Card className="border-green-500/20 bg-green-500/5">
              <CardContent className="p-6 flex items-center gap-4">
                <Shield className="w-8 h-8 text-green-500" />
                <div>
                  <p className="font-semibold">All canonical validations pass</p>
                  <p className="text-sm text-muted-foreground">No duplicate slugs, no orphaned entries, no format issues. Routes are clean.</p>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Issues */}
          {report.issues?.length > 0 && (
            <div className="space-y-3">
              <Separator />
              <h2 className="text-sm font-bold uppercase tracking-wider">Issues Detected</h2>
              {report.issues.map((issue, i) => {
                const severity = SEVERITY_CONFIG[issue.severity] || SEVERITY_CONFIG.warning;
                const TypeIcon = TYPE_ICONS[issue.type] || AlertTriangle;
                return (
                  <Card key={i} className={`border ${severity.bg}`} data-testid={`issue-${issue.type}`}>
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <severity.icon className={`w-5 h-5 ${severity.color} flex-shrink-0 mt-0.5`} />
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <TypeIcon className="w-3.5 h-3.5 text-muted-foreground" />
                            <span className="text-sm font-semibold">
                              {issue.type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                            </span>
                            <Badge variant={issue.severity === 'critical' ? 'destructive' : 'outline'} className="text-[10px]">
                              {issue.severity}
                            </Badge>
                            {issue.count !== undefined && (
                              <Badge variant="secondary" className="text-[10px]">{issue.count}</Badge>
                            )}
                          </div>
                          <p className="text-sm text-muted-foreground">{issue.message}</p>
                          {issue.samples && issue.samples.length > 0 && (
                            <div className="mt-2 text-xs font-mono bg-muted/30 p-2 rounded max-h-20 overflow-y-auto">
                              {issue.samples.map((s, j) => (
                                <div key={j} className="truncate">{typeof s === 'string' ? s : JSON.stringify(s)}</div>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}

          <p className="text-xs text-muted-foreground text-right">
            Last validated: {new Date(report.generated_at).toLocaleString()}
          </p>
        </>
      )}
    </div>
  );
}
