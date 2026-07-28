import React from 'react';
import { Play, Flame, AlertTriangle, CloudRain, CheckCircle } from 'lucide-react';
import { useTrafficStore } from '../../store/useTrafficStore';

export type SimulationScenario = 'NORMAL' | 'RUSH_HOUR' | 'EMERGENCY_DISPATCH' | 'ACCIDENT_BOTTLENECK' | 'HEAVY_RAIN';

interface DemoModeSelectorProps {
  currentScenario: SimulationScenario;
  onSelectScenario: (scenario: SimulationScenario) => void;
}

export const DemoModeSelector: React.FC<DemoModeSelectorProps> = ({
  currentScenario,
  onSelectScenario,
}) => {
  const scenarios = [
    {
      id: 'NORMAL' as SimulationScenario,
      label: 'Normal Flow',
      icon: CheckCircle,
      color: 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10',
      description: 'Standard urban traffic conditions',
    },
    {
      id: 'RUSH_HOUR' as SimulationScenario,
      label: 'Peak Rush Hour',
      icon: Flame,
      color: 'text-amber-400 border-amber-500/30 bg-amber-500/10',
      description: 'Lanes blocked near Nehru Bridge',
    },
    {
      id: 'EMERGENCY_DISPATCH' as SimulationScenario,
      label: 'Ambulance Priority',
      icon: AlertTriangle,
      color: 'text-red-400 border-red-500/30 bg-red-500/10',
      description: 'Green wave override for Ambulance 911',
    },
    {
      id: 'ACCIDENT_BOTTLENECK' as SimulationScenario,
      label: 'Accident Bottleneck',
      icon: Play,
      color: 'text-rose-400 border-rose-500/30 bg-rose-500/10',
      description: 'Lanes blocked at INT_05 Central Hub',
    },
    {
      id: 'HEAVY_RAIN' as SimulationScenario,
      label: 'Heavy Rain / Adverse',
      icon: CloudRain,
      color: 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10',
      description: '-25% average speed & wet road friction',
    },
  ];

  return (
    <div className="glass-panel p-4 rounded-2xl border border-slate-800 space-y-3">
      <div className="flex items-center justify-between">
        <div className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
          Hackathon Demo Scenario Simulator
        </div>
        <span className="text-[10px] font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/30">
          Interactive Demo Mode
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-5 gap-2.5">
        {scenarios.map((s) => {
          const Icon = s.icon;
          const isSelected = currentScenario === s.id;

          return (
            <button
              key={s.id}
              onClick={() => onSelectScenario(s.id)}
              className={`p-3 rounded-xl border text-left transition-all ${
                isSelected
                  ? `${s.color} shadow-lg ring-1 ring-white/20`
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 text-slate-400'
              }`}
            >
              <div className="flex items-center gap-2">
                <Icon className={`w-4 h-4 ${isSelected ? 'text-white' : 'text-slate-400'}`} />
                <span className={`text-xs font-bold ${isSelected ? 'text-white' : 'text-slate-300'}`}>
                  {s.label}
                </span>
              </div>
              <p className="text-[10px] text-slate-400 mt-1 line-clamp-1">{s.description}</p>
            </button>
          );
        })}
      </div>
    </div>
  );
};
