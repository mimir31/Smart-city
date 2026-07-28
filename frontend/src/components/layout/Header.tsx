import React, { useState } from 'react';
import { Activity, Clock, RefreshCw, ShieldAlert, Zap } from 'lucide-react';
import { useTrafficStore } from '../../store/useTrafficStore';
import { RoutingComparisonModal } from '../common/RoutingComparisonModal';
import { ReportExporter } from '../common/ReportExporter';

export const Header: React.FC = () => {
  const {
    activePage,
    isPolling,
    togglePolling,
    lastUpdated,
    refreshAllData,
    liveTraffic,
    emergencyData,
  } = useTrafficStore();

  const [isComparisonOpen, setIsComparisonOpen] = useState(false);

  const titleMap: Record<string, string> = {
    traffic: 'Live City Traffic Telemetry & Computer Vision Map',
    routing: 'Eco Route Engine & Multi-Objective Optimization',
    signals: 'Adaptive Traffic Light Controller & Webster Optimization',
    emergency: 'Emergency Corridor & Rolling Green Wave Center',
    analytics: 'City Emission Footprint & AI Decision Explainability Logs',
  };

  const isEmergencyActive = (emergencyData?.active_corridors_count || 0) > 0;

  return (
    <>
      <header className="h-16 bg-slate-900/80 backdrop-blur-xl border-b border-slate-800 px-6 flex items-center justify-between z-10">
        {/* Title */}
        <div>
          <h2 className="text-lg font-bold text-white tracking-wide">
            {titleMap[activePage] || 'Smart City Traffic Optimization'}
          </h2>
        </div>

        {/* Control Actions & Status */}
        <div className="flex items-center gap-3">
          {/* Emergency Alert Badge */}
          {isEmergencyActive && (
            <div className="hidden sm:flex items-center gap-2 bg-red-500/10 border border-red-500/30 px-3 py-1.5 rounded-xl text-red-400 text-xs font-semibold animate-pulse">
              <ShieldAlert className="w-4 h-4 text-red-400" />
              <span>EMERGENCY GREEN WAVE ACTIVE</span>
            </div>
          )}

          {/* Comparison Mode Trigger */}
          <button
            onClick={() => setIsComparisonOpen(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-amber-500/20 to-orange-500/20 text-amber-300 border border-amber-500/40 text-xs font-bold hover:from-amber-500/30 hover:to-orange-500/30 transition-all shadow-md"
          >
            <Zap className="w-3.5 h-3.5 text-amber-400" />
            <span>Naive vs AI Mode</span>
          </button>

          {/* Report Exporter */}
          <ReportExporter />

          {/* Refresh / Polling Button */}
          <div className="flex items-center gap-2">
            <button
              onClick={() => refreshAllData()}
              className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors border border-slate-700"
              title="Force Data Refresh"
            >
              <RefreshCw className="w-4 h-4" />
            </button>

            <button
              onClick={togglePolling}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all ${
                isPolling
                  ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                  : 'bg-slate-800 text-slate-400 border-slate-700'
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  isPolling ? 'bg-emerald-400 animate-ping' : 'bg-slate-500'
                }`}
              />
              {isPolling ? 'Live Telemetry ON' : 'Paused'}
            </button>
          </div>
        </div>
      </header>

      {/* Comparison Modal */}
      <RoutingComparisonModal
        isOpen={isComparisonOpen}
        onClose={() => setIsComparisonOpen(false)}
      />
    </>
  );
};
