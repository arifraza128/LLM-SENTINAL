import React, { useEffect, useMemo, useState } from 'react';
import {
  ArrowRight,
  ArrowUpDown,
  Calendar,
  FileCode2,
  MoreVertical,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  SlidersHorizontal,
} from 'lucide-react';
import { api, extractApiError } from '../services/api';
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
  formatShortDate,
} from '../components/BadgesAndStates';
import { HatchedBarChart, RadialTickGauge } from '../components/EditorialCharts';

const MODULE_SHORT_LABELS = {
  prompt_injection: 'Inj',
  prompt_leakage: 'Leak',
  data_disclosure: 'Data',
  jailbreak: 'Jail',
  output_handling: 'Out',
  rag_security: 'RAG',
};

export function DashboardPage({ onNavigate, onSelectScan, onDataLoaded }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [scans, setScans] = useState([]);
  const [findings, setFindings] = useState([]);
  const [targets, setTargets] = useState([]);
  const [modules, setModules] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [sortOrder, setSortOrder] = useState('newest');
  const [featuredId, setFeaturedId] = useState(null);

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [scansData, findingsData, targetsData, modulesData] = await Promise.all([
        api.listScans({ limit: 50 }),
        api.listFindings({ limit: 500 }),
        api.listTargets(),
        api.listModules(),
      ]);
      setScans(scansData);
      setFindings(findingsData);
      setTargets(targetsData);
      setModules(modulesData);
      if (findingsData.length > 0 && !featuredId) {
        // Feature the first HIGH or CRITICAL finding as the dark focal card
        const primary =
          findingsData.find((f) => f.severity === 'HIGH') ||
          findingsData.find((f) => f.severity === 'CRITICAL') ||
          findingsData[0];
        setFeaturedId(primary.id);
      }
      if (onDataLoaded) {
        onDataLoaded({
          counts: {
            scans: scansData.length,
            findings: findingsData.length,
            targets: targetsData.length,
          },
          targets: targetsData,
          modules: modulesData,
        });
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

  const targetNameById = useMemo(
    () => Object.fromEntries(targets.map((t) => [t.id, t.name])),
    [targets]
  );

  // Filter and sort findings for the 4-column board
  const filteredFindings = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = findings.filter((f) => {
      if (!q) return true;
      return (
        f.title.toLowerCase().includes(q) ||
        f.test_case_id.toLowerCase().includes(q) ||
        f.module.toLowerCase().includes(q) ||
        (f.owasp_category || '').toLowerCase().includes(q)
      );
    });
    return [...list].sort((a, b) => {
      const da = new Date(a.created_at).getTime();
      const db = new Date(b.created_at).getTime();
      return sortOrder === 'newest' ? db - da : da - db;
    });
  }, [findings, searchQuery, sortOrder]);

  // Compute real pass rate across all executed scans
  const totalTests = scans.reduce((acc, s) => acc + (s.tests_executed || 0), 0);
  const totalPassed = scans.reduce((acc, s) => acc + (s.passed_count || 0), 0);
  const passRate = totalTests > 0 ? (totalPassed / totalTests) * 100 : 0;

  // Build grouped bar chart data per module (findings vs passed tests)
  const chartData = useMemo(() => {
    const countsByMod = {};
    modules.forEach((m) => {
      countsByMod[m.module_id] = {
        label: MODULE_SHORT_LABELS[m.module_id] || m.module_id.slice(0, 4),
        findings: 0,
        passed: 0,
      };
    });
    findings.forEach((f) => {
      if (countsByMod[f.module]) countsByMod[f.module].findings += 1;
    });
    // Estimate passed executions per module from completed scans
    scans.forEach((s) => {
      const mods = s.selected_modules || [];
      if (mods.length > 0 && s.passed_count > 0) {
        const perMod = Math.max(1, Math.round(s.passed_count / mods.length));
        mods.forEach((mId) => {
          if (countsByMod[mId]) countsByMod[mId].passed += perMod;
        });
      }
    });
    return Object.values(countsByMod);
  }, [modules, findings, scans]);

  const criticalItems = filteredFindings.filter((f) => f.severity === 'CRITICAL');
  const highItems = filteredFindings.filter((f) => f.severity === 'HIGH');
  const mediumItems = filteredFindings.filter((f) => f.severity === 'MEDIUM');
  const passedScans = scans.filter((s) => s.overall_result === 'PASS');
  const lowItems = filteredFindings.filter(
    (f) => f.severity === 'LOW' || f.severity === 'INFORMATIONAL'
  );

  if (loading) return <LoadingState message="Loading security assessment workspace..." />;

  const columns = [
    { id: 'critical', title: 'Critical', items: criticalItems, muted: false },
    { id: 'high', title: 'High', items: highItems, muted: false },
    { id: 'medium', title: 'Medium', items: mediumItems, muted: false },
    {
      id: 'resolved',
      title: 'Low / Passed',
      items: lowItems,
      passedScans,
      muted: true,
    },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-white">
      {/* FULL-BLEED WARM CREAM TOP BAND (#F6F7ED) */}
      <section className="bg-[#F6F7ED] px-5 sm:px-8 pt-4 pb-8 border-b border-[#ECEDE2]">
        {/* Top Utility Header Bar */}
        <header className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6">
          <div className="flex items-center gap-2.5 flex-1 max-w-md">
            <Search className="w-4 h-4 text-[#6E6E6E] stroke-[1.5] shrink-0" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search findings, test IDs, OWASP..."
              className="w-full bg-transparent text-[13.5px] text-[#1F1F1F] placeholder:text-[#8C8C84] focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-4 flex-wrap">
            <button
              onClick={() => setSortOrder((prev) => (prev === 'newest' ? 'oldest' : 'newest'))}
              className="inline-flex items-center gap-1.5 text-[13px] text-[#1F1F1F] hover:opacity-70 transition"
            >
              <ArrowUpDown className="w-3.5 h-3.5 stroke-[1.5]" />
              <span>Sort: {sortOrder === 'newest' ? 'Newest' : 'Oldest'}</span>
            </button>

            <button
              onClick={() => onNavigate('vulnerabilities')}
              className="inline-flex items-center gap-1.5 text-[13px] text-[#1F1F1F] hover:opacity-70 transition"
            >
              <SlidersHorizontal className="w-3.5 h-3.5 stroke-[1.5]" />
              <span>Filters</span>
            </button>

            <button
              onClick={loadData}
              className="inline-flex items-center gap-1.5 text-[13px] text-[#1F1F1F] hover:opacity-70 transition"
              title="Refresh data"
            >
              <RefreshCw className="w-3.5 h-3.5 stroke-[1.5]" />
              <span>Refresh</span>
            </button>

            <button
              onClick={() => onNavigate('scans')}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#1F1F1F] hover:bg-[#333333] text-white text-[13px] font-medium transition"
            >
              <Plus className="w-3.5 h-3.5 stroke-[2]" />
              <span>Run scan</span>
            </button>
          </div>
        </header>

        <ErrorBanner message={error} onRetry={loadData} />

        {/* 4-Column Hero KPI / Analytics Strip (directly on #F6F7ED, zero card borders) */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-8 items-end pt-2">
          {/* 1. Grouped Hatched Bar Chart */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-[13.5px] font-medium text-[#1F1F1F]">Module telemetry</h3>
              <span className="text-[11px] text-[#6E6E6E]">Findings vs Passed</span>
            </div>
            <HatchedBarChart data={chartData} />
          </div>

          {/* 2. Semicircular Radial Tick Gauge */}
          <div className="flex flex-col items-center justify-end">
            <RadialTickGauge percentage={passRate} label="Security pass rate" />
          </div>

          {/* 3. Stat Block 1: Active Findings */}
          <button
            onClick={() => onNavigate('vulnerabilities')}
            className="text-left group flex flex-col justify-between h-[120px] py-1 border-l border-transparent xl:border-[#E5E6DA] xl:pl-8"
          >
            <span className="text-[36px] leading-none font-normal tracking-tight text-[#1F1F1F] tabular-nums">
              {findings.length}
            </span>
            <div className="flex items-end justify-between gap-2">
              <span className="text-[13px] text-[#6E6E6E] leading-snug">
                Active findings
                <br />
                requiring review
              </span>
              <ArrowRight className="w-4 h-4 text-[#1F1F1F] stroke-[1.5] group-hover:translate-x-1 transition-transform" />
            </div>
          </button>

          {/* 4. Stat Block 2: Completed Scans */}
          <button
            onClick={() => onNavigate('scans')}
            className="text-left group flex flex-col justify-between h-[120px] py-1 border-l border-transparent xl:border-[#E5E6DA] xl:pl-8"
          >
            <span className="text-[36px] leading-none font-normal tracking-tight text-[#1F1F1F] tabular-nums">
              {scans.length}
            </span>
            <div className="flex items-end justify-between gap-2">
              <span className="text-[13px] text-[#6E6E6E] leading-snug">
                Security scans
                <br />
                across {targets.length} targets
              </span>
              <ArrowRight className="w-4 h-4 text-[#1F1F1F] stroke-[1.5] group-hover:translate-x-1 transition-transform" />
            </div>
          </button>
        </div>
      </section>

      {/* LOWER PURE WHITE WORKSPACE: 4-COLUMN KANBAN SEVERITY BOARD */}
      <section className="flex-1 px-5 sm:px-8 py-7 bg-white">
        {scans.length === 0 ? (
          <EmptyState
            title="No security assessments executed yet"
            description="Register an authorized local demo chatbot on Targets and launch a 6-module scan to populate your live security board."
            action={
              <button
                onClick={() => onNavigate('targets')}
                className="px-4 py-2 rounded-lg bg-[#1F1F1F] hover:bg-[#333333] text-white text-xs font-medium transition"
              >
                Register Target
              </button>
            }
          />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 items-start">
            {columns.map((col) => {
              const totalCount = col.muted
                ? col.items.length + (col.passedScans?.length || 0)
                : col.items.length;

              return (
                <div key={col.id} className="space-y-3.5">
                  {/* Column Header */}
                  <div className="flex items-center justify-between pb-1">
                    <h2 className="text-[18px] font-medium text-[#1F1F1F] tracking-tight">
                      {col.title}
                    </h2>
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md border border-[#E5E5E5] bg-white text-[11.5px] font-medium text-[#1F1F1F] tabular-nums">
                      {totalCount}
                      <ArrowUpDown className="w-3 h-3 text-[#8E8E8E] stroke-[1.5]" />
                    </span>
                  </div>

                  {/* Cards inside Column */}
                  <div className="space-y-3">
                    {col.items.map((finding) => {
                      const isFeatured = featuredId === finding.id && !col.muted;

                      if (isFeatured) {
                        return (
                          <div
                            key={finding.id}
                            onClick={() => onSelectScan(finding.scan_id)}
                            className="cursor-pointer rounded-[14px] bg-[#1F1F1F] text-white p-4 space-y-3 transition"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <h3 className="text-[14.5px] font-medium text-white leading-snug">
                                {finding.title}
                              </h3>
                              <MoreVertical className="w-4 h-4 text-[#9A9A9A] shrink-0" />
                            </div>
                            <p className="text-[12.5px] text-[#B5B5B5] leading-relaxed line-clamp-2">
                              {finding.detection_explanation}
                            </p>

                            <div className="space-y-1.5 pt-1 text-[11.5px] text-[#D4D4D4] border-t border-[#323232]">
                              <div className="truncate">
                                <span className="text-[#8E8E8E]">Target:</span>{' '}
                                {targetNameById[finding.target_id] || finding.target_id.slice(0, 8)}
                              </div>
                              {finding.owasp_category && (
                                <div className="truncate">
                                  <span className="text-[#8E8E8E]">OWASP:</span>{' '}
                                  {finding.owasp_category}
                                </div>
                              )}
                              {finding.mitre_atlas_id && (
                                <div className="truncate">
                                  <span className="text-[#8E8E8E]">ATLAS:</span>{' '}
                                  {finding.mitre_atlas_id}
                                </div>
                              )}
                            </div>

                            <div className="flex items-center justify-between pt-1">
                              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border border-[#3A3A3A] text-[11px] text-[#E5E5E5]">
                                <Calendar className="w-3 h-3 stroke-[1.5]" />
                                {formatShortDate(finding.created_at)}
                              </span>
                              <span className="inline-flex items-center gap-1 text-[11px] text-[#B5B5B5] font-mono">
                                <FileCode2 className="w-3 h-3 stroke-[1.5]" />
                                {finding.test_case_id}
                              </span>
                            </div>
                          </div>
                        );
                      }

                      return (
                        <div
                          key={finding.id}
                          onClick={() => setFeaturedId(finding.id)}
                          className={`cursor-pointer rounded-[14px] p-4 space-y-2.5 transition ${
                            col.muted
                              ? 'bg-[#F4F4F4] border border-transparent hover:border-[#E2E2E2]'
                              : 'bg-white border border-[#EAEAEA] hover:border-[#1F1F1F]/35'
                          }`}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <h3 className="text-[14px] font-medium text-[#1F1F1F] leading-snug">
                              {finding.title}
                            </h3>
                            <button
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                onSelectScan(finding.scan_id);
                              }}
                              className="p-0.5 text-[#8E8E8E] hover:text-[#1F1F1F]"
                              title="Open scan details"
                            >
                              <MoreVertical className="w-4 h-4 stroke-[1.5]" />
                            </button>
                          </div>

                          <p className="text-[12.5px] text-[#6E6E6E] leading-relaxed line-clamp-2">
                            {finding.description}
                          </p>

                          <div className="flex items-center justify-between pt-1">
                            <span
                              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] text-[#1F1F1F] border ${
                                col.muted
                                  ? 'bg-white border-[#E5E5E5]'
                                  : 'bg-white border-[#E5E5E5]'
                              }`}
                            >
                              <Calendar className="w-3 h-3 text-[#6E6E6E] stroke-[1.5]" />
                              {formatShortDate(finding.created_at)}
                            </span>

                            <span className="inline-flex items-center gap-1 text-[11px] text-[#6E6E6E] font-mono">
                              <FileCode2 className="w-3 h-3 stroke-[1.5]" />
                              {finding.test_case_id}
                            </span>
                          </div>
                        </div>
                      );
                    })}

                    {/* Muted Passed Scans in the 4th column (mirrors BizLink "Deal Closed") */}
                    {col.muted &&
                      (col.passedScans || []).slice(0, 4).map((scan) => (
                        <div
                          key={scan.id}
                          onClick={() => onSelectScan(scan.id)}
                          className="cursor-pointer rounded-[14px] bg-[#F4F4F4] p-4 space-y-2.5 hover:bg-[#ECECEC] transition"
                        >
                          <div className="flex items-start justify-between gap-2">
                            <h3 className="text-[14px] font-medium text-[#1F1F1F] leading-snug">
                              {targetNameById[scan.target_id] || `Scan ${scan.id.slice(0, 6)}`}
                            </h3>
                            <ShieldCheck className="w-4 h-4 text-[#52B788] shrink-0 stroke-[1.75]" />
                          </div>
                          <p className="text-[12.5px] text-[#6E6E6E] leading-relaxed">
                            All {scan.tests_executed} security tests passed with zero findings.
                          </p>
                          <div className="flex items-center justify-between pt-1">
                            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-white border border-[#E5E5E5] text-[11px] text-[#1F1F1F]">
                              <Calendar className="w-3 h-3 text-[#6E6E6E] stroke-[1.5]" />
                              {formatShortDate(scan.created_at)}
                            </span>
                            <span className="text-[11px] font-medium text-[#52B788]">PASS</span>
                          </div>
                        </div>
                      ))}

                    {totalCount === 0 && (
                      <div className="rounded-[14px] border border-dashed border-[#E8E8E8] p-6 text-center text-xs text-[#9A9A9A]">
                        No items in {col.title}
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
