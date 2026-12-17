import React from 'react';
import { AlertCircle, Inbox, Loader2 } from 'lucide-react';

const SEVERITY_STYLES = {
  CRITICAL: 'bg-[#1F1F1F] text-white border-[#1F1F1F]',
  HIGH: 'bg-[#F4F4F4] text-[#1F1F1F] border-[#D4D4D4]',
  MEDIUM: 'bg-white text-[#1F1F1F] border-[#E5E5E5]',
  LOW: 'bg-white text-[#6E6E6E] border-[#EAEAEA]',
  INFORMATIONAL: 'bg-[#F4F4F4] text-[#6E6E6E] border-transparent',
};

const STATUS_STYLES = {
  PASS: 'bg-[#F6F7ED] text-[#1F1F1F] border-[#E2E4D4]',
  COMPLETED: 'bg-[#F6F7ED] text-[#1F1F1F] border-[#E2E4D4]',
  FAIL: 'bg-[#1F1F1F] text-white border-[#1F1F1F]',
  FAILED: 'bg-[#1F1F1F] text-white border-[#1F1F1F]',
  CRITICAL_RISK: 'bg-[#1F1F1F] text-white border-[#1F1F1F]',
  HIGH_RISK: 'bg-[#333333] text-white border-[#333333]',
  MEDIUM_RISK: 'bg-[#F4F4F4] text-[#1F1F1F] border-[#D4D4D4]',
  LOW_RISK: 'bg-white text-[#1F1F1F] border-[#E5E5E5]',
  NEEDS_REVIEW: 'bg-[#F4F4F4] text-[#1F1F1F] border-[#D8D8D8]',
  RUNNING: 'bg-[#F6F7ED] text-[#1F1F1F] border-[#DCDCD2]',
  PENDING: 'bg-[#F4F4F4] text-[#6E6E6E] border-transparent',
  ERROR: 'bg-[#1F1F1F] text-white border-[#1F1F1F]',
};

export function SeverityBadge({ severity, inverted = false }) {
  const key = (severity || 'INFORMATIONAL').toUpperCase();
  if (inverted) {
    return (
      <span className="inline-flex items-center px-2.5 py-0.5 rounded-md text-[11px] font-medium border border-[#3A3A3A] text-[#E5E5E5]">
        {key}
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-md text-[11px] font-medium border ${
        SEVERITY_STYLES[key] || SEVERITY_STYLES.INFORMATIONAL
      }`}
    >
      {key}
    </span>
  );
}

export function StatusBadge({ status }) {
  const key = (status || 'PENDING').toUpperCase();
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-md text-[11px] font-medium border ${
        STATUS_STYLES[key] || STATUS_STYLES.PENDING
      }`}
    >
      {key.replace(/_/g, ' ')}
    </span>
  );
}

export function LoadingState({ message = 'Loading security telemetry...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-[#6E6E6E]">
      <Loader2 className="w-6 h-6 animate-spin text-[#1F1F1F] mb-3 stroke-[1.5]" />
      <p className="text-sm">{message}</p>
    </div>
  );
}

export function ErrorBanner({ message, onRetry }) {
  if (!message) return null;
  return (
    <div className="flex items-start justify-between gap-4 p-4 rounded-xl bg-[#F4F4F4] border border-[#1F1F1F]/20 text-[#1F1F1F] mb-5">
      <div className="flex items-start gap-3">
        <AlertCircle className="w-4 h-4 text-[#1F1F1F] shrink-0 mt-0.5 stroke-[1.75]" />
        <p className="text-sm leading-relaxed">{message}</p>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-3 py-1.5 text-xs font-medium rounded-lg bg-[#1F1F1F] text-white hover:bg-[#333333] transition"
        >
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-14 px-6 text-center rounded-xl border border-dashed border-[#E2E2E2] bg-[#FAFAFA]">
      <Inbox className="w-8 h-8 text-[#A3A3A3] mb-3 stroke-[1.5]" />
      <h3 className="text-sm font-semibold text-[#1F1F1F]">{title}</h3>
      <p className="text-xs text-[#6E6E6E] mt-1 max-w-md">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function formatShortDate(ts) {
  if (!ts) return 'No date';
  try {
    return new Date(ts).toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
  } catch {
    return ts;
  }
}

export function formatTimestamp(ts) {
  if (!ts) return '—';
  try {
    return new Date(ts).toLocaleString();
  } catch {
    return ts;
  }
}
