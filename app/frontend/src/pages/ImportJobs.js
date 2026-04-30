import React, { useState, useEffect, useRef } from 'react';
import api from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Progress } from '../components/ui/progress';
import { ScrollArea } from '../components/ui/scroll-area';
import { Separator } from '../components/ui/separator';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogClose } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Switch } from '../components/ui/switch';
import { Skeleton } from '../components/ui/skeleton';
import StatusPill from '../components/StatusPill';
import { toast } from 'sonner';
import { Upload, Play, RefreshCw, Eye, Clock, Package, Tags, Loader2, ChevronDown, ChevronUp } from 'lucide-react';

export default function ImportJobs() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [starting, setStarting] = useState(false);
  const [expandedJob, setExpandedJob] = useState(null);
  const [config, setConfig] = useState({
    max_products_per_subcategory: 60,
    fetch_details: true,
    max_detail_products: 20,
  });
  const pollRef = useRef(null);

  const fetchJobs = async () => {
    try {
      const data = await api.get('/import/jobs');
      setJobs(data);
    } catch (err) {
      console.error('Failed to fetch jobs:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
    // Poll for updates
    pollRef.current = setInterval(fetchJobs, 5000);
    return () => clearInterval(pollRef.current);
  }, []);

  const startImport = async () => {
    setStarting(true);
    try {
      const result = await api.post('/import/start', config);
      toast.success(`Import job #${result.job_id} started`);
      setExpandedJob(result.job_id);
      fetchJobs();
    } catch (err) {
      toast.error('Failed to start import: ' + err.message);
    } finally {
      setStarting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="admin-gradient-header -mx-4 md:-mx-6 -mt-4 md:-mt-6 px-4 md:px-6 pt-6 pb-8 mb-2">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-display font-bold tracking-tight">Import Jobs</h1>
            <p className="text-muted-foreground mt-1">Scrape and import products from lumibright.co.uk</p>
          </div>
          <Dialog>
            <DialogTrigger asChild>
              <Button data-testid="import-start-button">
                <Upload className="w-4 h-4 mr-2" /> New Import
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-md">
              <DialogHeader>
                <DialogTitle>Start New Import</DialogTitle>
              </DialogHeader>
              <div className="space-y-4 py-4">
                <div className="space-y-2">
                  <Label>Max products per subcategory</Label>
                  <Input
                    type="number"
                    value={config.max_products_per_subcategory}
                    onChange={e => setConfig(c => ({ ...c, max_products_per_subcategory: parseInt(e.target.value) || 60 }))}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <Label>Fetch product details</Label>
                  <Switch
                    checked={config.fetch_details}
                    onCheckedChange={v => setConfig(c => ({ ...c, fetch_details: v }))}
                  />
                </div>
                {config.fetch_details && (
                  <div className="space-y-2">
                    <Label>Max products to fetch details for</Label>
                    <Input
                      type="number"
                      value={config.max_detail_products}
                      onChange={e => setConfig(c => ({ ...c, max_detail_products: parseInt(e.target.value) || 20 }))}
                    />
                  </div>
                )}
                <DialogClose asChild>
                  <Button onClick={startImport} disabled={starting} className="w-full">
                    {starting ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Play className="w-4 h-4 mr-2" />}
                    Start Import
                  </Button>
                </DialogClose>
              </div>
            </DialogContent>
          </Dialog>
        </div>
      </div>

      {/* Jobs List */}
      <div className="space-y-4">
        {loading ? (
          Array.from({ length: 3 }).map((_, i) => (
            <Card key={i} className="border-border">
              <CardContent className="p-6">
                <Skeleton className="h-6 w-full" />
                <Skeleton className="h-4 w-3/4 mt-3" />
              </CardContent>
            </Card>
          ))
        ) : jobs.length > 0 ? (
          jobs.map(job => (
            <Card key={job.job_id} className="border-border" data-testid="import-job-card">
              <CardContent className="p-6">
                <div className="flex items-center gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-sm font-medium">#{job.job_id}</span>
                      <StatusPill status={job.status} />
                    </div>
                    <div className="flex items-center gap-4 mt-2 text-xs text-muted-foreground">
                      <span className="flex items-center gap-1"><Clock className="w-3 h-3" /> {new Date(job.created_at).toLocaleString()}</span>
                      <span className="flex items-center gap-1"><Tags className="w-3 h-3" /> {job.categories_found || 0} categories</span>
                      <span className="flex items-center gap-1"><Package className="w-3 h-3" /> {job.products_found || 0} products</span>
                    </div>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setExpandedJob(expandedJob === job.job_id ? null : job.job_id)}
                    data-testid="import-job-view-logs-button"
                  >
                    {expandedJob === job.job_id ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    Logs
                  </Button>
                </div>

                {/* Progress */}
                {(job.status === 'running' || job.status === 'pending') && (
                  <div className="mt-4" data-testid="import-job-progress">
                    <Progress value={job.progress || 0} className="h-2" />
                    <p className="text-xs text-muted-foreground mt-1">{job.progress || 0}% complete</p>
                  </div>
                )}

                {/* Logs */}
                {expandedJob === job.job_id && job.logs && (
                  <div className="mt-4">
                    <Separator className="mb-4" />
                    <ScrollArea className="h-64 rounded-lg border border-border bg-[hsl(var(--sidebar))] p-4">
                      <div className="space-y-1">
                        {job.logs.map((log, i) => (
                          <p key={i} className="font-mono text-xs text-[hsl(var(--sidebar-foreground))] leading-relaxed">
                            {log}
                          </p>
                        ))}
                      </div>
                    </ScrollArea>
                  </div>
                )}
              </CardContent>
            </Card>
          ))
        ) : (
          <Card className="border-border">
            <CardContent className="p-12 text-center">
              <Upload className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-lg font-medium mb-2">No import jobs yet</h3>
              <p className="text-sm text-muted-foreground mb-4">
                Start your first import to scrape products from lumibright.co.uk
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
