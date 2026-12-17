import React from 'react';
import {
  LayoutGrid,
  Crosshair,
  Activity,
  ShieldAlert,
  BookOpen,
  FileText,
  Settings,
  Plus,
  Shield,
  Menu,
  X,
  Lock,
} from 'lucide-react';

export function Sidebar({
  activePage,
  onNavigate,
  mobileOpen,
  setMobileOpen,
  counts = {},
  targets = [],
  modules = [],
}) {
  const primaryNav = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutGrid },
    { id: 'scans', label: 'Security Scans', icon: Activity, badge: counts.scans },
    { id: 'vulnerabilities', label: 'Findings', icon: ShieldAlert, badge: counts.findings },
    { id: 'targets', label: 'Targets', icon: Crosshair, badge: counts.targets },
    { id: 'frameworks', label: 'Frameworks', icon: BookOpen },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  const navContent = (
    <div className="flex flex-col h-full bg-white border-r border-[#EFEFEF] select-none">
      {/* Brand Wordmark */}
      <div className="flex items-center justify-between px-6 pt-6 pb-5">
        <button
          onClick={() => onNavigate('dashboard')}
          className="flex items-center gap-2 text-left"
        >
          <span className="text-[17px] font-semibold tracking-tight text-[#1F1F1F]">
            LLM Sentinel
          </span>
        </button>
        <button
          onClick={() => setMobileOpen(false)}
          className="lg:hidden p-1.5 rounded-lg text-[#6E6E6E] hover:text-[#1F1F1F] hover:bg-[#F4F4F4]"
          aria-label="Close navigation"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Primary Navigation */}
      <nav className="px-3 space-y-0.5">
        {primaryNav.map((item) => {
          const Icon = item.icon;
          const isActive =
            activePage === item.id || (activePage === 'scan-detail' && item.id === 'scans');
          return (
            <button
              key={item.id}
              onClick={() => {
                onNavigate(item.id);
                setMobileOpen(false);
              }}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-[13.5px] transition ${
                isActive
                  ? 'bg-[#F4F4F4] text-[#1F1F1F] font-medium'
                  : 'text-[#555555] hover:bg-[#FAFAFA] hover:text-[#1F1F1F] font-normal'
              }`}
            >
              <span className="flex items-center gap-2.5">
                <Icon className="w-[16px] h-[16px] stroke-[1.5] shrink-0" />
                <span>{item.label}</span>
              </span>
              {typeof item.badge === 'number' && item.badge > 0 && (
                <span className="min-w-[20px] h-[20px] px-1.5 rounded-full bg-[#F4F4F4] text-[#1F1F1F] text-[11px] font-medium flex items-center justify-center tabular-nums">
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Modules Section (mirrors BizLink "Projects") */}
      <div className="px-6 pt-7 pb-2">
        <span className="text-[11.5px] font-normal text-[#9A9A9A]">Modules</span>
      </div>
      <div className="px-3 space-y-0.5">
        {(modules.length > 0 ? modules.slice(0, 4) : []).map((mod) => (
          <button
            key={mod.module_id}
            onClick={() => {
              onNavigate('scans');
              setMobileOpen(false);
            }}
            className="w-full flex items-center justify-between px-3 py-1.5 rounded-lg text-[13px] text-[#444444] hover:bg-[#FAFAFA] hover:text-[#1F1F1F] transition"
          >
            <span className="flex items-center gap-2.5 truncate">
              <Shield className="w-[14px] h-[14px] stroke-[1.5] text-[#6E6E6E] shrink-0" />
              <span className="truncate">{mod.display_name}</span>
            </span>
            <span className="min-w-[20px] h-[20px] px-1 rounded-full bg-[#F4F4F4] text-[#1F1F1F] text-[10.5px] font-medium flex items-center justify-center tabular-nums">
              {mod.test_case_count}
            </span>
          </button>
        ))}
      </div>

      {/* Authorized Targets Section (mirrors BizLink "Members") */}
      <div className="px-6 pt-7 pb-2 flex items-center justify-between">
        <span className="text-[11.5px] font-normal text-[#9A9A9A]">Targets</span>
        <button
          onClick={() => {
            onNavigate('targets');
            setMobileOpen(false);
          }}
          className="text-[#6E6E6E] hover:text-[#1F1F1F] p-0.5 rounded transition"
          title="Register target"
        >
          <Plus className="w-3.5 h-3.5 stroke-[1.75]" />
        </button>
      </div>
      <div className="px-4 space-y-2.5 flex-1 overflow-y-auto">
        {targets.length === 0 ? (
          <p className="px-2 text-[12px] text-[#9A9A9A]">No targets yet</p>
        ) : (
          targets.slice(0, 4).map((t) => (
            <button
              key={t.id}
              onClick={() => {
                onNavigate('targets');
                setMobileOpen(false);
              }}
              className="w-full flex items-center gap-2.5 px-2 py-1 rounded-lg hover:bg-[#FAFAFA] text-left transition"
            >
              <div className="relative w-7 h-7 rounded-full bg-[#F4F4F4] border border-[#E8E8E8] flex items-center justify-center text-[11px] font-medium text-[#1F1F1F] shrink-0">
                {t.name.slice(0, 2).toUpperCase()}
                <span
                  className={`absolute -bottom-0.5 -right-0.5 w-2 h-2 rounded-full ring-2 ring-white ${
                    t.is_enabled ? 'bg-[#52B788]' : 'bg-[#C4C4C4]'
                  }`}
                />
              </div>
              <div className="min-w-0">
                <p className="text-[12.5px] font-medium text-[#1F1F1F] truncate">{t.name}</p>
                <p className="text-[10.5px] text-[#8E8E8E] truncate">
                  {t.target_type.replace(/_/g, ' ')}
                </p>
              </div>
            </button>
          ))
        )}
      </div>

      {/* Pinned Bottom Policy Footer */}
      <div className="px-5 py-4 border-t border-[#EFEFEF] flex items-center justify-between">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-7 h-7 rounded-full bg-[#1F1F1F] text-white flex items-center justify-center shrink-0">
            <Lock className="w-3.5 h-3.5 stroke-[1.75]" />
          </div>
          <div className="min-w-0">
            <p className="text-[12.5px] font-medium text-[#1F1F1F] truncate">Local Policy</p>
            <p className="text-[10.5px] text-[#8E8E8E] truncate">Authorized only</p>
          </div>
        </div>
        <button
          onClick={() => onNavigate('settings')}
          className="p-1.5 rounded-lg text-[#6E6E6E] hover:text-[#1F1F1F] hover:bg-[#F4F4F4] transition"
          title="Platform Settings"
        >
          <Settings className="w-4 h-4 stroke-[1.5]" />
        </button>
      </div>
    </div>
  );

  return (
    <>
      <div className="lg:hidden flex items-center justify-between px-4 py-3 bg-white border-b border-[#EFEFEF]">
        <span className="font-semibold text-[15px] text-[#1F1F1F]">LLM Sentinel</span>
        <button
          onClick={() => setMobileOpen(true)}
          className="p-1.5 rounded-lg text-[#1F1F1F] hover:bg-[#F4F4F4]"
          aria-label="Open navigation"
        >
          <Menu className="w-5 h-5 stroke-[1.5]" />
        </button>
      </div>

      <aside className="hidden lg:block w-[236px] shrink-0 h-screen sticky top-0">
        {navContent}
      </aside>

      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-50 flex">
          <div className="w-[240px] h-full">{navContent}</div>
          <div
            className="flex-1 bg-black/25 backdrop-blur-[1px]"
            onClick={() => setMobileOpen(false)}
          />
        </div>
      )}
    </>
  );
}
