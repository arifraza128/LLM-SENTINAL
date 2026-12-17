import React, { useEffect, useState } from 'react';
import { Download, FileJson, FileText } from 'lucide-react';
import { api, extractApiError } from '../services/api';
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
  StatusBadge,
  formatTimestamp,
} from '../components/BadgesAndStates';

export function ReportsPage({ onSelectScan }) {
  const [scans, setScans] = useState([]);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadScans = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.listScans({ limit: 50 });
      setScans(data);
      if (data.length > 0) {
        const jsonReport = await api.getJsonReport(data[0].id);
        setReport(jsonReport);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScans();
  }, []);

  const handlePreview = async (scanId) => {
    setError('');
    try {
      const jsonReport = await api.getJsonReport(scanId);
      setReport(jsonReport);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const downloadServerJson = () => {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `llm-sentinel-report-${report.scan_id.slice(0, 8)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) return <LoadingState message="Loading security assessment reports..." />;

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2]">
        <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">Security Reports</h2>
        <p className="text-[13px] text-[#6E6E6E] mt-1">
          Review completed scan summaries, evidence, and export structured JSON or PDF reports.
        </p>
      </section>

      <div className="px-5 sm:px-8 py-7">
        <ErrorBanner message={error} onRetry={loadScans} />

        {scans.length === 0 ? (
          <EmptyState
            title="No reports available"
            description="Execute at least one security scan to generate downloadable JSON and PDF reports."
          />
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
            <div className="xl:col-span-5 space-y-2.5 max-h-[640px] overflow-y-auto pr-1">
              {scans.map((s) => {
                const active = report?.scan_id === s.id;
                return (
                  <button
                    key={s.id}
                    onClick={() => handlePreview(s.id)}
                    className={`w-full text-left p-4 rounded-[14px] border transition ${
                      active
                        ? 'bg-[#1F1F1F] text-white border-[#1F1F1F]'
                        : 'bg-white text-[#1F1F1F] border-[#EAEAEA] hover:border-[#1F1F1F]/30'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span
                        className={`font-mono text-[12px] ${
                          active ? 'text-[#B5B5B5]' : 'text-[#6E6E6E]'
                        }`}
                      >
                        {s.id.slice(0, 8)}
                      </span>
                      {active ? (
                        <span className="px-2 py-0.5 rounded-md border border-[#3A3A3A] text-[11px] text-[#E5E5E5]">
                          {s.overall_result.replace(/_/g, ' ')}
                        </span>
                      ) : (
                        <StatusBadge status={s.overall_result} />
                      )}
                    </div>
                    <p
                      className={`text-[12px] mt-1.5 ${
                        active ? 'text-[#A3A3A3]' : 'text-[#6E6E6E]'
                      }`}
                    >
                      {formatTimestamp(s.created_at)} • {s.findings_count} findings /{' '}
                      {s.tests_executed} tests
                    </p>
                  </button>
                );
              })}
            </div>

            <div className="xl:col-span-7">
              {report && (
                <div className="p-6 rounded-[14px] bg-white border border-[#EAEAEA] space-y-5">
                  <div className="flex items-start justify-between gap-4 flex-wrap">
                    <div>
                      <h3 className="text-[18px] font-medium text-[#1F1F1F]">
                        {report.project_name} Report — {report.target.name}
                      </h3>
                      <p className="text-[12px] text-[#6E6E6E] font-mono mt-1">
                        Scan ID: {report.scan_id}
                      </p>
                    </div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <button
                        onClick={downloadServerJson}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#1F1F1F] hover:bg-[#333333] text-white font-medium text-[12.5px] transition"
                      >
                        <FileJson className="w-3.5 h-3.5" />
                        Export JSON
                      </button>
                      <a
                        href={api.getPdfReportUrl(report.scan_id)}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#F6F7ED] hover:bg-[#EBECD8] text-[#1F1F1F] border border-[#DCDCD0] font-medium text-[12.5px] transition"
                      >
                        <Download className="w-3.5 h-3.5" />
                        Export PDF
                      </a>
                      <button
                        onClick={() => onSelectScan(report.scan_id)}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-white hover:bg-[#F4F4F4] text-[#1F1F1F] border border-[#E5E5E5] font-medium text-[12.5px] transition"
                      >
                        <FileText className="w-3.5 h-3.5" />
                        Inspect
                      </button>
                    </div>
                  </div>

                  <div className="grid grid-cols-3 gap-3 text-center">
                    <div className="p-4 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF]">
                      <div className="text-[22px] font-normal text-[#1F1F1F] tabular-nums">
                        {report.summary.tests_executed}
                      </div>
                      <div className="text-[11.5px] text-[#6E6E6E]">Tests Run</div>
                    </div>
                    <div className="p-4 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF]">
                      <div className="text-[22px] font-normal text-[#52B788] tabular-nums">
                        {report.summary.passed_count}
                      </div>
                      <div className="text-[11.5px] text-[#6E6E6E]">Passed</div>
                    </div>
                    <div className="p-4 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF]">
                      <div className="text-[22px] font-normal text-[#1F1F1F] tabular-nums">
                        {report.summary.findings_count}
                      </div>
                      <div className="text-[11.5px] text-[#6E6E6E]">Findings</div>
                    </div>
                  </div>

                  <div className="grid grid-cols-5 gap-2 text-center text-[12px]">
                    {Object.entries(report.summary.findings_by_severity).map(([sev, count]) => (
                      <div key={sev} className="p-2.5 rounded-xl bg-[#F4F4F4]">
                        <div className="font-medium text-[#1F1F1F] tabular-nums">{count}</div>
                        <div className="text-[10px] text-[#6E6E6E] truncate">{sev}</div>
                      </div>
                    ))}
                  </div>

                  <div className="p-4 rounded-xl bg-[#F6F7ED] border border-[#E6E7DB] text-[12px] text-[#555555] space-y-1.5">
                    <div className="font-medium text-[#1F1F1F]">Limitations of the Assessment</div>
                    {report.limitations.map((lim, idx) => (
                      <p key={idx}>• {lim}</p>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
