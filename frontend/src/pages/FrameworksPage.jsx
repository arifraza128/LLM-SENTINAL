import React, { useEffect, useState } from 'react';
import { api, extractApiError } from '../services/api';
import { ErrorBanner, LoadingState } from '../components/BadgesAndStates';

export function FrameworksPage() {
  const [mappings, setMappings] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadFrameworks = async () => {
    setLoading(true);
    setError('');
    try {
      const params = filter === 'all' ? {} : { framework: filter };
      const data = await api.listFrameworks(params);
      setMappings(data);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFrameworks();
  }, [filter]);

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">
            Security Frameworks
          </h2>
          <p className="text-[13px] text-[#6E6E6E] mt-1">
            Versioned OWASP Top 10 for LLM Applications (2025) and MITRE ATLAS (v4.5) mappings.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {[
            { id: 'all', label: 'All Frameworks' },
            { id: 'owasp', label: 'OWASP LLM Top 10' },
            { id: 'mitre', label: 'MITRE ATLAS' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFilter(tab.id)}
              className={`px-3.5 py-2 rounded-lg text-[12.5px] font-medium border transition ${
                filter === tab.id
                  ? 'bg-[#1F1F1F] text-white border-[#1F1F1F]'
                  : 'bg-white text-[#6E6E6E] border-[#E5E5E5] hover:text-[#1F1F1F]'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </section>

      <div className="px-5 sm:px-8 py-7">
        <ErrorBanner message={error} onRetry={loadFrameworks} />

        {loading ? (
          <LoadingState message="Loading versioned framework mappings..." />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {mappings.map((m) => (
              <div
                key={`${m.framework_name}-${m.identifier}`}
                className="p-5 rounded-[14px] bg-white border border-[#EAEAEA] space-y-3"
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <span className="text-[11px] uppercase tracking-wider text-[#8E8E8E]">
                      {m.framework_name} ({m.framework_version})
                    </span>
                    <h3 className="text-[15px] font-medium text-[#1F1F1F] mt-0.5">
                      <span className="font-mono mr-2">{m.identifier}</span>
                      {m.title}
                    </h3>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-md text-[11px] font-mono bg-[#F4F4F4] text-[#1F1F1F]">
                    {m.module}
                  </span>
                </div>

                <p className="text-[12.5px] text-[#6E6E6E] leading-relaxed">
                  {m.relevance_explanation}
                </p>

                <div className="flex flex-wrap items-center gap-1.5 pt-1">
                  <span className="text-[11px] text-[#9A9A9A] mr-1">Test Cases:</span>
                  {m.test_case_ids.map((id) => (
                    <span
                      key={id}
                      className="px-2 py-0.5 rounded-md bg-white border border-[#E5E5E5] font-mono text-[11px] text-[#1F1F1F]"
                    >
                      {id}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
