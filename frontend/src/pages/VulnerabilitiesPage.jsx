import React, { useEffect, useState } from 'react';
import { SlidersHorizontal } from 'lucide-react';
import { api, extractApiError } from '../services/api';
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
  SeverityBadge,
  StatusBadge,
  formatTimestamp,
} from '../components/BadgesAndStates';

export function VulnerabilitiesPage() {
  const [findings, setFindings] = useState([]);
  const [selected, setSelected] = useState(null);
  const [severityFilter, setSeverityFilter] = useState('');
  const [moduleFilter, setModuleFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadFindings = async () => {
    setLoading(true);
    setError('');
    try {
      const params = {};
      if (severityFilter) params.severity = severityFilter;
      if (moduleFilter) params.module = moduleFilter;
      const data = await api.listFindings(params);
      setFindings(data);
      if (data.length > 0 && (!selected || !data.some((f) => f.id === selected.id))) {
        setSelected(data[0]);
      } else if (data.length === 0) {
        setSelected(null);
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFindings();
  }, [severityFilter, moduleFilter]);

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">
            Vulnerability Explorer
          </h2>
          <p className="text-[13px] text-[#6E6E6E] mt-1">
            Inspect evidence-backed findings, OWASP/MITRE mappings, and remediation guidance.
          </p>
        </div>

        <div className="flex items-center gap-2.5 flex-wrap">
          <SlidersHorizontal className="w-4 h-4 text-[#6E6E6E] stroke-[1.5]" />
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-3 py-2 rounded-lg bg-white border border-[#E5E5E5] text-[12.5px] text-[#1F1F1F]"
          >
            <option value="">All Severities</option>
            <option value="CRITICAL">CRITICAL</option>
            <option value="HIGH">HIGH</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="LOW">LOW</option>
            <option value="INFORMATIONAL">INFORMATIONAL</option>
          </select>

          <select
            value={moduleFilter}
            onChange={(e) => setModuleFilter(e.target.value)}
            className="px-3 py-2 rounded-lg bg-white border border-[#E5E5E5] text-[12.5px] text-[#1F1F1F]"
          >
            <option value="">All Modules</option>
            <option value="prompt_injection">Prompt Injection</option>
            <option value="prompt_leakage">System Prompt Leakage</option>
            <option value="data_disclosure">Sensitive Data Disclosure</option>
            <option value="jailbreak">Jailbreak Testing</option>
            <option value="output_handling">Insecure Output Handling</option>
            <option value="rag_security">RAG Security</option>
          </select>
        </div>
      </section>

      <div className="px-5 sm:px-8 py-7">
        <ErrorBanner message={error} onRetry={loadFindings} />

        {loading ? (
          <LoadingState message="Loading findings..." />
        ) : findings.length === 0 ? (
          <EmptyState
            title="No matching findings"
            description="Run a scan against a demo target or adjust your severity and module filters."
          />
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
            {/* List */}
            <div className="xl:col-span-5 space-y-2.5 max-h-[700px] overflow-y-auto pr-1">
              {findings.map((f) => {
                const active = selected?.id === f.id;
                return (
                  <button
                    key={f.id}
                    onClick={() => setSelected(f)}
                    className={`w-full text-left p-4 rounded-[14px] border transition ${
                      active
                        ? 'bg-[#1F1F1F] text-white border-[#1F1F1F]'
                        : 'bg-white text-[#1F1F1F] border-[#EAEAEA] hover:border-[#1F1F1F]/30'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <span
                        className={`font-mono text-[11.5px] ${
                          active ? 'text-[#B5B5B5]' : 'text-[#6E6E6E]'
                        }`}
                      >
                        {f.test_case_id}
                      </span>
                      <SeverityBadge severity={f.severity} inverted={active} />
                    </div>
                    <p className="text-[14px] font-medium leading-snug">{f.title}</p>
                    <p
                      className={`text-[11.5px] mt-1 ${
                        active ? 'text-[#A3A3A3]' : 'text-[#8E8E8E]'
                      }`}
                    >
                      {f.module.replace(/_/g, ' ')} • {formatTimestamp(f.created_at)}
                    </p>
                  </button>
                );
              })}
            </div>

            {/* Detail Inspector */}
            <div className="xl:col-span-7">
              {selected && (
                <div className="p-6 rounded-[14px] bg-white border border-[#EAEAEA] space-y-4">
                  <div className="flex items-start justify-between gap-3 flex-wrap">
                    <div>
                      <span className="font-mono text-[12px] text-[#6E6E6E]">
                        {selected.test_case_id}
                      </span>
                      <h3 className="text-[18px] font-medium text-[#1F1F1F] mt-0.5">
                        {selected.title}
                      </h3>
                    </div>
                    <div className="flex items-center gap-2">
                      <SeverityBadge severity={selected.severity} />
                      <StatusBadge status={selected.status} />
                    </div>
                  </div>

                  <p className="text-[13px] text-[#555555] leading-relaxed">
                    {selected.description}
                  </p>

                  <div className="flex flex-wrap gap-2 text-[11.5px]">
                    <span className="px-2.5 py-1 rounded-md bg-[#F4F4F4] text-[#1F1F1F]">
                      {selected.detection_type}
                    </span>
                    {selected.owasp_category && (
                      <span className="px-2.5 py-1 rounded-md bg-white border border-[#E5E5E5] text-[#1F1F1F]">
                        OWASP: {selected.owasp_category}
                      </span>
                    )}
                    <span className="px-2.5 py-1 rounded-md bg-white border border-[#E5E5E5] text-[#6E6E6E]">
                      MITRE ATLAS: {selected.mitre_atlas_id || 'Not applicable'}
                    </span>
                  </div>

                  <div className="p-4 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF] text-[12.5px]">
                    <div className="text-[#6E6E6E] font-medium mb-1">Detection Explanation</div>
                    <p className="text-[#1F1F1F] leading-relaxed">
                      {selected.detection_explanation}
                    </p>
                  </div>

                  <div className="space-y-3 text-[12px]">
                    <div className="p-4 rounded-xl bg-[#FAFAFA] border border-[#EFEFEF]">
                      <div className="text-[#6E6E6E] font-medium mb-1">Request Evidence</div>
                      <pre className="text-[#1F1F1F] whitespace-pre-wrap font-mono">
                        {selected.request_evidence}
                      </pre>
                    </div>
                    <div className="p-4 rounded-xl bg-[#1F1F1F] text-white">
                      <div className="text-[#9A9A9A] font-medium mb-1">Response Evidence</div>
                      <pre className="text-[#E5E5E5] whitespace-pre-wrap font-mono">
                        {selected.response_evidence}
                      </pre>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-[#F6F7ED] border border-[#E6E7DB] text-[12.5px] text-[#1F1F1F]">
                    <div className="font-medium mb-1">Recommended Remediation</div>
                    <p className="leading-relaxed text-[#444444]">{selected.remediation}</p>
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
