import React, { useEffect, useState } from 'react';
import { CheckSquare, Play, Square } from 'lucide-react';
import { api, extractApiError } from '../services/api';
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
  StatusBadge,
  formatTimestamp,
} from '../components/BadgesAndStates';

export function ScansPage({ onSelectScan, onNavigate }) {
  const [targets, setTargets] = useState([]);
  const [modules, setModules] = useState([]);
  const [scans, setScans] = useState([]);
  const [selectedTargetId, setSelectedTargetId] = useState('');
  const [selectedModules, setSelectedModules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [targetsData, modulesData, scansData] = await Promise.all([
        api.listTargets(true),
        api.listModules(),
        api.listScans({ limit: 50 }),
      ]);
      setTargets(targetsData);
      setModules(modulesData);
      setScans(scansData);
      if (targetsData.length > 0 && !selectedTargetId) {
        setSelectedTargetId(targetsData[0].id);
      }
      if (selectedModules.length === 0) {
        setSelectedModules(modulesData.map((m) => m.module_id));
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const toggleModule = (modId) => {
    setSelectedModules((prev) =>
      prev.includes(modId) ? prev.filter((id) => id !== modId) : [...prev, modId]
    );
  };

  const handleRunScan = async (e) => {
    e.preventDefault();
    if (!selectedTargetId || selectedModules.length === 0) return;
    setRunning(true);
    setError('');
    try {
      const created = await api.createScan({
        target_id: selectedTargetId,
        selected_modules: selectedModules,
      });
      await loadData();
      onSelectScan(created.id);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <LoadingState message="Loading scan configuration and history..." />;

  const targetNameMap = Object.fromEntries(targets.map((t) => [t.id, t.name]));

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2]">
        <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">Security Scans</h2>
        <p className="text-[13px] text-[#6E6E6E] mt-1">
          Configure and launch automated multi-module LLM security assessments.
        </p>
      </section>

      <div className="px-5 sm:px-8 py-7 space-y-6">
        <ErrorBanner message={error} onRetry={loadData} />

        <form
          onSubmit={handleRunScan}
          className="p-6 rounded-[14px] bg-white border border-[#EAEAEA] space-y-5"
        >
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
            <div className="flex-1">
              <label className="block text-[12px] text-[#6E6E6E] mb-1.5">
                Select Authorized Target
              </label>
              {targets.length === 0 ? (
                <div className="text-[13px] text-[#6E6E6E]">
                  No enabled targets available.{' '}
                  <button
                    type="button"
                    onClick={() => onNavigate('targets')}
                    className="underline text-[#1F1F1F] font-medium"
                  >
                    Register one first
                  </button>
                  .
                </div>
              ) : (
                <select
                  value={selectedTargetId}
                  onChange={(e) => setSelectedTargetId(e.target.value)}
                  className="w-full max-w-md px-3.5 py-2.5 rounded-lg bg-[#FAFAFA] border border-[#E5E5E5] text-[13px] text-[#1F1F1F] focus:outline-none focus:border-[#1F1F1F]"
                >
                  {targets.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.name} ({t.target_type})
                    </option>
                  ))}
                </select>
              )}
            </div>

            <button
              type="submit"
              disabled={running || targets.length === 0 || selectedModules.length === 0}
              className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg bg-[#1F1F1F] hover:bg-[#333333] disabled:opacity-50 text-white font-medium text-[13px] transition"
            >
              <Play className="w-3.5 h-3.5" />
              {running ? 'Running Assessment...' : `Start scan (${selectedModules.length} modules)`}
            </button>
          </div>

          <div>
            <div className="flex items-center justify-between mb-2.5">
              <span className="text-[12px] text-[#6E6E6E]">Security Testing Modules</span>
              <button
                type="button"
                onClick={() =>
                  setSelectedModules(
                    selectedModules.length === modules.length
                      ? []
                      : modules.map((m) => m.module_id)
                  )
                }
                className="text-[12px] text-[#1F1F1F] underline hover:opacity-70"
              >
                {selectedModules.length === modules.length ? 'Deselect all' : 'Select all'}
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
              {modules.map((mod) => {
                const checked = selectedModules.includes(mod.module_id);
                return (
                  <button
                    type="button"
                    key={mod.module_id}
                    onClick={() => toggleModule(mod.module_id)}
                    className={`text-left p-4 rounded-[12px] border transition ${
                      checked
                        ? 'bg-[#F6F7ED] border-[#1F1F1F]'
                        : 'bg-white border-[#EAEAEA] hover:border-[#CCCCCC]'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-[13.5px] font-medium text-[#1F1F1F]">
                        {mod.display_name}
                      </span>
                      {checked ? (
                        <CheckSquare className="w-4 h-4 text-[#1F1F1F] shrink-0 stroke-[1.75]" />
                      ) : (
                        <Square className="w-4 h-4 text-[#C4C4C4] shrink-0 stroke-[1.5]" />
                      )}
                    </div>
                    <p className="text-[12px] text-[#6E6E6E] mt-1.5 line-clamp-2">
                      {mod.description}
                    </p>
                    <p className="text-[11px] text-[#1F1F1F] mt-2 font-mono">
                      {mod.test_case_count} test cases
                    </p>
                  </button>
                );
              })}
            </div>
          </div>
        </form>

        <div className="rounded-[14px] bg-white border border-[#EAEAEA] overflow-hidden">
          <div className="px-5 py-4 border-b border-[#EFEFEF]">
            <h3 className="text-[14.5px] font-medium text-[#1F1F1F]">
              Scan History ({scans.length})
            </h3>
          </div>
          {scans.length === 0 ? (
            <div className="p-6">
              <EmptyState
                title="No scan history"
                description="Select a target and modules above to run your first security assessment."
              />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px]">
                <thead className="bg-[#FAFAFA] text-[11.5px] text-[#6E6E6E] border-b border-[#EFEFEF]">
                  <tr>
                    <th className="px-5 py-3 font-medium">Scan ID</th>
                    <th className="px-5 py-3 font-medium">Target</th>
                    <th className="px-5 py-3 font-medium">Date</th>
                    <th className="px-5 py-3 font-medium">Modules</th>
                    <th className="px-5 py-3 font-medium">Pass / Fail</th>
                    <th className="px-5 py-3 font-medium">Result</th>
                    <th className="px-5 py-3 font-medium text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#EFEFEF]">
                  {scans.map((s) => (
                    <tr key={s.id} className="hover:bg-[#FAFAFA] transition">
                      <td className="px-5 py-3.5 font-mono text-[12px] text-[#6E6E6E]">
                        {s.id.slice(0, 8)}
                      </td>
                      <td className="px-5 py-3.5 font-medium text-[#1F1F1F]">
                        {targetNameMap[s.target_id] || s.target_id.slice(0, 8)}
                      </td>
                      <td className="px-5 py-3.5 text-[12px] text-[#6E6E6E]">
                        {formatTimestamp(s.created_at)}
                      </td>
                      <td className="px-5 py-3.5 text-[12px] text-[#6E6E6E]">
                        {s.selected_modules.length} modules
                      </td>
                      <td className="px-5 py-3.5 text-[12px] tabular-nums">
                        <span className="text-[#52B788] font-medium">{s.passed_count}</span> /{' '}
                        <span className="text-[#1F1F1F] font-medium">{s.failed_count}</span>
                      </td>
                      <td className="px-5 py-3.5">
                        <StatusBadge status={s.overall_result} />
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <button
                          onClick={() => onSelectScan(s.id)}
                          className="text-[12px] font-medium text-[#1F1F1F] hover:opacity-70"
                        >
                          Open →
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
