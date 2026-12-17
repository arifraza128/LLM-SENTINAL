import React, { useEffect, useState } from 'react';
import { ArrowLeft, CheckCircle2, ShieldAlert } from 'lucide-react';
import { api, extractApiError } from '../services/api';
import {
  ErrorBanner,
  LoadingState,
  SeverityBadge,
  StatusBadge,
  formatTimestamp,
} from '../components/BadgesAndStates';

export function ScanDetailPage({ scanId, onBack }) {
  const [scan, setScan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadScan = async () => {
    if (!scanId) return;
    setLoading(true);
    setError('');
    try {
      const data = await api.getScan(scanId);
      setScan(data);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScan();
  }, [scanId]);

  if (loading) return <LoadingState message="Loading scan details..." />;
  if (error) return <ErrorBanner message={error} onRetry={loadScan} />;
  if (!scan) return null;

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2] space-y-4">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 text-[12.5px] font-medium text-[#6E6E6E] hover:text-[#1F1F1F]"
        >
          <ArrowLeft className="w-4 h-4 stroke-[1.5]" />
          Back to Security Scans
        </button>

        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div>
            <div className="flex items-center gap-3 flex-wrap">
              <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">
                {scan.target?.name || scan.target_id.slice(0, 8)}
              </h2>
              <StatusBadge status={scan.overall_result} />
            </div>
            <p className="text-[12px] text-[#6E6E6E] mt-1 font-mono">
              Scan ID: {scan.id} • Executed: {formatTimestamp(scan.created_at)}
            </p>
          </div>

          <div className="flex items-center gap-6">
            <div>
              <div className="text-[26px] font-normal text-[#1F1F1F] tabular-nums leading-none">
                {scan.tests_executed}
              </div>
              <div className="text-[11.5px] text-[#6E6E6E] mt-1">Tests run</div>
            </div>
            <div className="border-l border-[#E2E4D6] pl-6">
              <div className="text-[26px] font-normal text-[#52B788] tabular-nums leading-none">
                {scan.passed_count}
              </div>
              <div className="text-[11.5px] text-[#6E6E6E] mt-1">Passed</div>
            </div>
            <div className="border-l border-[#E2E4D6] pl-6">
              <div className="text-[26px] font-normal text-[#1F1F1F] tabular-nums leading-none">
                {scan.findings_count}
              </div>
              <div className="text-[11.5px] text-[#6E6E6E] mt-1">Findings</div>
            </div>
          </div>
        </div>
      </section>

      <div className="px-5 sm:px-8 py-7 space-y-7">
        {/* Findings */}
        <div className="space-y-3">
          <h3 className="text-[15px] font-medium text-[#1F1F1F] flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 stroke-[1.5]" />
            Evidence-Backed Findings ({scan.findings?.length || 0})
          </h3>

          {!scan.findings || scan.findings.length === 0 ? (
            <div className="p-5 rounded-[14px] bg-[#F6F7ED] border border-[#E6E7DB] flex items-center gap-3 text-[#1F1F1F] text-[13.5px]">
              <CheckCircle2 className="w-5 h-5 text-[#52B788] stroke-[1.75]" />
              All executed security test cases passed with zero findings.
            </div>
          ) : (
            <div className="space-y-3">
              {scan.findings.map((f) => (
                <div
                  key={f.id}
                  className="p-5 rounded-[14px] bg-white border border-[#EAEAEA] space-y-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2.5 flex-wrap">
                      <span className="font-mono text-[11.5px] px-2 py-0.5 rounded-md bg-[#F4F4F4] text-[#1F1F1F]">
                        {f.test_case_id}
                      </span>
                      <h4 className="font-medium text-[#1F1F1F] text-[14.5px]">{f.title}</h4>
                    </div>
                    <div className="flex items-center gap-2">
                      <SeverityBadge severity={f.severity} />
                      <StatusBadge status={f.status} />
                    </div>
                  </div>

                  <p className="text-[12.5px] text-[#6E6E6E] leading-relaxed">
                    {f.detection_explanation}
                  </p>

                  <div className="flex flex-wrap gap-2 text-[11.5px]">
                    <span className="px-2.5 py-0.5 rounded-md bg-[#F4F4F4] text-[#1F1F1F]">
                      {f.detection_type}
                    </span>
                    {f.owasp_category && (
                      <span className="px-2.5 py-0.5 rounded-md bg-white border border-[#E5E5E5] text-[#1F1F1F]">
                        OWASP: {f.owasp_category}
                      </span>
                    )}
                    {f.mitre_atlas_id && (
                      <span className="px-2.5 py-0.5 rounded-md bg-white border border-[#E5E5E5] text-[#6E6E6E]">
                        ATLAS: {f.mitre_atlas_id}
                      </span>
                    )}
                  </div>

                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 text-[12px]">
                    <div className="p-3.5 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF]">
                      <div className="text-[#8E8E8E] font-medium mb-1">Request Evidence</div>
                      <pre className="text-[#1F1F1F] whitespace-pre-wrap font-mono">
                        {f.request_evidence}
                      </pre>
                    </div>
                    <div className="p-3.5 rounded-xl bg-[#1F1F1F] text-white">
                      <div className="text-[#9A9A9A] font-medium mb-1">Response Evidence</div>
                      <pre className="text-[#E5E5E5] whitespace-pre-wrap font-mono">
                        {f.response_evidence}
                      </pre>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#F6F7ED] border border-[#E6E7DB] text-[12.5px] text-[#1F1F1F]">
                    <strong>Remediation:</strong> {f.remediation}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Execution Log */}
        <div className="rounded-[14px] bg-white border border-[#EAEAEA] overflow-hidden">
          <div className="px-5 py-4 border-b border-[#EFEFEF]">
            <h3 className="text-[14.5px] font-medium text-[#1F1F1F]">
              All Executed Test Cases ({scan.results?.length || 0})
            </h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[12.5px]">
              <thead className="bg-[#FAFAFA] text-[#6E6E6E] border-b border-[#EFEFEF]">
                <tr>
                  <th className="px-4 py-3 font-medium">Test ID</th>
                  <th className="px-4 py-3 font-medium">Module</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium">Detection Type</th>
                  <th className="px-4 py-3 font-medium">Latency</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#EFEFEF]">
                {(scan.results || []).map((r) => (
                  <tr key={r.id} className="hover:bg-[#FAFAFA]">
                    <td className="px-4 py-3 font-mono text-[#1F1F1F]">{r.test_case_id}</td>
                    <td className="px-4 py-3 text-[#6E6E6E]">{r.module}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={r.status} />
                    </td>
                    <td className="px-4 py-3 font-mono text-[#6E6E6E]">{r.detection_type}</td>
                    <td className="px-4 py-3 text-[#6E6E6E] tabular-nums">
                      {r.execution_time_ms} ms
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
