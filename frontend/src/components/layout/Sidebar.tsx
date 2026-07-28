import React from 'react';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Navigation,
  Radio,
  Sliders,
} from 'lucide-react';
import { PageType } from '../../types';
import { useTrafficStore } from '../../store/useTrafficStore';

interface NavItem {
  id: PageType;
  label: string;
  icon: React.ElementType;
  badge?: string;
}

export const Sidebar: React.FC = () => {
  const { activePage, setActivePage, emergencyData } = useTrafficStore();

  const activeEmergencies = emergencyData?.active_corridors_count || 0;

  const navItems: NavItem[] = [
    { id: 'traffic', label: 'Live Traffic', icon: Radio },
    { id: 'routing', label: 'Eco Routing', icon: Navigation },
    { id: 'signals', label: 'Adaptive Signals', icon: Sliders },
    {
      id: 'emergency',
      label: 'Emergency Corridor',
      icon: AlertTriangle,
      badge: activeEmergencies > 0 ? `${activeEmergencies} Active` : undefined,
    },
    { id: 'analytics', label: 'Analytics & Logs', icon: BarChart3 },
  ];

  return (
    <aside className="w-64 bg-slate-900/90 backdrop-blur-xl border-r border-slate-800 flex flex-col z-20 select-none">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800/80 flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-blue-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
          <Activity className="w-6 h-6 text-white animate-pulse" />
        </div>
        <div>
          <h1 className="font-bold text-white tracking-wide text-base leading-tight">
            Smart City
          </h1>
          <p className="text-xs text-cyan-400 font-medium">Traffic AI Platform</p>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 p-3 space-y-1.5 overflow-y-auto">
        <div className="px-3 py-2 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
          Operations Dashboard
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activePage === item.id;
          const isEmergency = item.id === 'emergency' && activeEmergencies > 0;

          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-gradient-to-r from-cyan-500/20 to-blue-600/20 text-cyan-400 border border-cyan-500/30 shadow-md shadow-cyan-500/10'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center gap-3">
                <Icon
                  className={`w-4 h-4 ${
                    isActive
                      ? 'text-cyan-400'
                      : isEmergency
                      ? 'text-red-400 animate-bounce'
                      : 'text-slate-400'
                  }`}
                />
                <span>{item.label}</span>
              </div>
              {item.badge && (
                <span
                  className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                    isEmergency
                      ? 'bg-red-500/20 text-red-400 border border-red-500/40 animate-pulse'
                      : 'bg-slate-800 text-slate-300'
                  }`}
                >
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Footer System Status */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-950/40">
        <div className="flex items-center justify-between text-xs mb-1">
          <span className="text-slate-400">YOLOv8 Vision</span>
          <span className="text-emerald-400 font-semibold flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
            Active
          </span>
        </div>
        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400">SUMO Engine</span>
          <span className="text-cyan-400 font-semibold">TraCI Connected</span>
        </div>
      </div>
    </aside>
  );
};
