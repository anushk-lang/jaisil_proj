import React from 'react';
import { Badge } from './ui/badge';

const variants = {
  success: 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/25',
  warning: 'bg-amber-500/15 text-amber-600 border border-amber-500/25',
  info: 'bg-blue-500/15 text-blue-600 border border-blue-500/25',
  pending: 'bg-gray-500/12 text-gray-500 border border-gray-500/20',
  destructive: 'bg-red-500/15 text-red-600 border border-red-500/25',
  running: 'bg-blue-500/15 text-blue-600 border border-blue-500/25',
  completed: 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/25',
  failed: 'bg-red-500/15 text-red-600 border border-red-500/25',
  draft: 'bg-gray-500/12 text-gray-500 border border-gray-500/20',
  published: 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/25',
  archived: 'bg-amber-500/15 text-amber-600 border border-amber-500/25',
};

export default function StatusPill({ status, className = '' }) {
  const variant = variants[status?.toLowerCase()] || variants.pending;
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium ${variant} ${className}`}
      data-testid={`status-pill-${status}`}
    >
      {(status === 'running' || status === 'pending') && (
        <span className="w-1.5 h-1.5 rounded-full bg-current animate-pulse-dot" />
      )}
      {status?.charAt(0).toUpperCase() + status?.slice(1)}
    </span>
  );
}
