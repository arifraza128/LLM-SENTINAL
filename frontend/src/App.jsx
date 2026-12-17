import React, { useEffect, useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { DashboardPage } from './pages/DashboardPage';
import { TargetsPage } from './pages/TargetsPage';
import { ScansPage } from './pages/ScansPage';
import { ScanDetailPage } from './pages/ScanDetailPage';
import { VulnerabilitiesPage } from './pages/VulnerabilitiesPage';
import { FrameworksPage } from './pages/FrameworksPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';
import { api } from './services/api';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [selectedScanId, setSelectedScanId] = useState(null);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [sidebarData, setSidebarData] = useState({
    counts: {},
    targets: [],
    modules: [],
  });

  const refreshSidebar = async () => {
    try {
      const [targets, scans, findings, modules] = await Promise.all([
        api.listTargets(),
        api.listScans({ limit: 50 }),
        api.listFindings({ limit: 500 }),
        api.listModules(),
      ]);
      setSidebarData({
        counts: {
          targets: targets.length,
          scans: scans.length,
          findings: findings.length,
        },
        targets,
        modules,
      });
    } catch {
      // Individual pages surface API errors via ErrorBanner
    }
  };

  useEffect(() => {
    refreshSidebar();
  }, [activePage]);

  const handleSelectScan = (scanId) => {
    setSelectedScanId(scanId);
    setActivePage('scan-detail');
  };

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return (
          <DashboardPage
            onNavigate={setActivePage}
            onSelectScan={handleSelectScan}
            onDataLoaded={setSidebarData}
          />
        );
      case 'targets':
        return <TargetsPage onTargetsChanged={refreshSidebar} />;
      case 'scans':
        return <ScansPage onSelectScan={handleSelectScan} onNavigate={setActivePage} />;
      case 'scan-detail':
        return <ScanDetailPage scanId={selectedScanId} onBack={() => setActivePage('scans')} />;
      case 'vulnerabilities':
        return <VulnerabilitiesPage />;
      case 'frameworks':
        return <FrameworksPage />;
      case 'reports':
        return <ReportsPage onSelectScan={handleSelectScan} />;
      case 'settings':
        return <SettingsPage />;
      default:
        return (
          <DashboardPage
            onNavigate={setActivePage}
            onSelectScan={handleSelectScan}
            onDataLoaded={setSidebarData}
          />
        );
    }
  };

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-white text-[#1F1F1F]">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
        counts={sidebarData.counts}
        targets={sidebarData.targets}
        modules={sidebarData.modules}
      />
      <main className="flex-1 min-w-0 bg-white">{renderPage()}</main>
    </div>
  );
}
