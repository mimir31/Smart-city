import React, { useEffect } from 'react';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { useTrafficStore } from './store/useTrafficStore';
import { wsClient } from './services/websocket';
import { LiveTrafficPage } from './features/traffic/LiveTrafficPage';
import { EcoRoutingPage } from './features/routing/EcoRoutingPage';
import { SignalsPage } from './features/signals/SignalsPage';
import { EmergencyPage } from './features/emergency/EmergencyPage';
import { AnalyticsPage } from './features/analytics/AnalyticsPage';

export const App: React.FC = () => {
  const { activePage, isPolling, refreshAllData } = useTrafficStore();

  useEffect(() => {
    // Initial data fetch for static metadata & cold cache fallback
    refreshAllData();

    // Initialize high-performance WebSocket connection
    wsClient.connect();

    return () => {
      wsClient.disconnect();
    };
  }, [refreshAllData]);

  const renderActivePage = () => {
    switch (activePage) {
      case 'traffic':
        return <LiveTrafficPage />;
      case 'routing':
        return <EcoRoutingPage />;
      case 'signals':
        return <SignalsPage />;
      case 'emergency':
        return <EmergencyPage />;
      case 'analytics':
        return <AnalyticsPage />;
      default:
        return <LiveTrafficPage />;
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-950 text-slate-100">
      {/* Sidebar Navigation */}
      <Sidebar />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col h-full overflow-hidden">
        <Header />
        <main className="flex-1 overflow-hidden">{renderActivePage()}</main>
      </div>
    </div>
  );
};

export default App;
