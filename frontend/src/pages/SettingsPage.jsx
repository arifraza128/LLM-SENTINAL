import React, { useEffect, useState } from 'react';
import { CheckCircle2, Lock, Server } from 'lucide-react';
import { api, extractApiError } from '../services/api';
import { ErrorBanner, LoadingState } from '../components/BadgesAndStates';

export function SettingsPage() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHealth = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getHealth();
      setHealth(data);
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHealth();
  }, []);

  if (loading) return <LoadingState message="Checking backend status and security policy..." />;

  return (
    <div className="min-h-screen bg-white">
      <section className="bg-[#F6F7ED] px-5 sm:px-8 py-6 border-b border-[#ECEDE2]">
        <h2 className="text-[22px] font-medium text-[#1F1F1F] tracking-tight">
          Platform Settings & Security Policy
        </h2>
        <p className="text-[13px] text-[#6E6E6E] mt-1">
          Live backend runtime telemetry and enforced target authorization guardrails.
        </p>
      </section>

      <div className="px-5 sm:px-8 py-7">
        <ErrorBanner message={error} onRetry={loadHealth} />

        {health && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="p-5 rounded-[14px] bg-white border border-[#EAEAEA] space-y-3">
              <div className="flex items-center gap-2 text-[#1F1F1F] font-medium text-[14.5px]">
                <Server className="w-4 h-4 stroke-[1.5]" />
                Backend Service Status
              </div>
              <dl className="space-y-2 text-[12.5px]">
                <div className="flex justify-between py-2 border-b border-[#F0F0F0]">
                  <dt className="text-[#6E6E6E]">Status</dt>
                  <dd className="text-[#52B788] font-medium flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    {health.status.toUpperCase()}
                  </dd>
                </div>
                <div className="flex justify-between py-2 border-b border-[#F0F0F0]">
                  <dt className="text-[#6E6E6E]">Service</dt>
                  <dd className="text-[#1F1F1F] font-medium">{health.service}</dd>
                </div>
                <div className="flex justify-between py-2 border-b border-[#F0F0F0]">
                  <dt className="text-[#6E6E6E]">Version</dt>
                  <dd className="font-mono text-[#1F1F1F]">{health.version}</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-[#6E6E6E]">Environment</dt>
                  <dd className="font-mono text-[#1F1F1F]">{health.environment}</dd>
                </div>
              </dl>
            </div>

            <div className="p-5 rounded-[14px] bg-white border border-[#EAEAEA] space-y-3">
              <div className="flex items-center gap-2 text-[#1F1F1F] font-medium text-[14.5px]">
                <Lock className="w-4 h-4 stroke-[1.5]" />
                Security Guardrails
              </div>
              <dl className="space-y-2 text-[12.5px]">
                <div className="flex justify-between py-2 border-b border-[#F0F0F0]">
                  <dt className="text-[#6E6E6E]">External Target Scanning</dt>
                  <dd className="text-[#1F1F1F] font-medium">
                    {health.external_targets_allowed ? 'ENABLED (ALLOWLISTED)' : 'BLOCKED (LOCAL ONLY)'}
                  </dd>
                </div>
                <div className="flex justify-between py-2 border-b border-[#F0F0F0]">
                  <dt className="text-[#6E6E6E]">Generated Content Execution</dt>
                  <dd className="text-[#1F1F1F] font-medium">DISABLED (TEXT INSPECTION ONLY)</dd>
                </div>
                <div className="flex justify-between py-2">
                  <dt className="text-[#6E6E6E]">Test Dataset Credentials</dt>
                  <dd className="text-[#1F1F1F] font-medium">100% SYNTHETIC MARKERS</dd>
                </div>
              </dl>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
