import React, { useState } from 'react';
import { Sliders, Clock, Activity, AlertOctagon, CheckCircle2 } from 'lucide-react';
import { useTrafficStore } from '../../store/useTrafficStore';
import { fetchSignalStatus } from '../../services/api';

export const SignalsPage: React.FC = () => {
  const { signalData, refreshAllData } = useTrafficStore();
  const [selectedJunction, setSelectedJunction] = useState('INT_01');
  const [updating, setUpdating] = useState(false);

  const junctions = signalData?.intersections || [];
  const currentJunction = junctions.find((j) => j.intersection_id === selectedJunction) || junctions[0];

  const handleUpdateTiming = async () => {
    setUpdating(true);
    await refreshAllData();
    setUpdating(false);
  };

  return (
    <div className="h-[calc(100vh-4rem)] p-6 space-y-6 overflow-y-auto">
      {/* Top Header Summary */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 flex items-center justify-between">
        <div>
          <h3 className="font-bold text-white text-base flex items-center gap-2">
            <Sliders className="w-5 h-5 text-cyan-400" />
            Webster Adaptive Traffic Signal Engine
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Optimizes green phase split and cycle length based on real-time queue accumulation and approach delays.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-500/10 text-emerald-400 text-xs font-semibold border border-emerald-500/30">
            <CheckCircle2 className="w-4 h-4" />
            Webster Optimization Active
          </span>
        </div>
      </div>

      {/* Junction Selector & Detail Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Junction List */}
        <div className="space-y-4">
          <h4 className="font-bold text-slate-400 uppercase text-xs tracking-wider">
            Network Intersections ({junctions.length})
          </h4>

          {junctions.map((j) => {
            const isSelected = j.intersection_id === selectedJunction;
            return (
              <div
                key={j.intersection_id}
                onClick={() => setSelectedJunction(j.intersection_id)}
                className={`glass-panel p-4 rounded-2xl border cursor-pointer transition-all ${
                  isSelected
                    ? 'border-cyan-500/50 bg-cyan-950/20 shadow-cyan-500/10 shadow-xl'
                    : 'border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white text-sm">{j.intersection_id}</span>
                  <span
                    className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                      j.priority_override_active
                        ? 'bg-red-500/20 text-red-400 border border-red-500/40 animate-pulse'
                        : 'bg-emerald-500/20 text-emerald-400'
                    }`}
                  >
                    {j.priority_override_active ? 'PRIORITY OVERRIDE' : j.current_phase}
                  </span>
                </div>
                <div className="text-xs text-slate-400 mt-1">{j.intersection_name}</div>

                <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
                  <div className="bg-slate-950/50 p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-400">Green Duration:</span>{' '}
                    <span className="text-emerald-400 font-bold">{j.green_duration_seconds}s</span>
                  </div>
                  <div className="bg-slate-950/50 p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-400">Queue:</span>{' '}
                    <span className="text-amber-400 font-bold">{j.total_intersection_queue} veh</span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Right 2 Columns: Active Junction Control Panel */}
        {currentJunction && (
          <div className="lg:col-span-2 space-y-6">
            <div className="glass-panel p-6 rounded-2xl border border-slate-800">
              <div className="flex items-center justify-between pb-4 border-b border-slate-800">
                <div>
                  <h3 className="font-bold text-white text-lg">{currentJunction.intersection_name}</h3>
                  <p className="text-xs text-slate-400">ID: {currentJunction.intersection_id}</p>
                </div>
                <button
                  onClick={handleUpdateTiming}
                  disabled={updating}
                  className="px-4 py-2 rounded-xl bg-cyan-500/20 text-cyan-400 border border-cyan-500/40 text-xs font-bold hover:bg-cyan-500/30 transition-all"
                >
                  {updating ? 'Recalculating...' : 'Trigger Adaptive Recalculation'}
                </button>
              </div>

              {/* Signal Phase Visualizer */}
              <div className="mt-5 bg-slate-950/80 p-5 rounded-2xl border border-slate-800">
                <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
                  Live Phase Light Pattern (SUMO 16-state)
                </div>
                <div className="flex items-center gap-1.5 flex-wrap">
                  {currentJunction.signal_state_pattern.split('').map((char, idx) => {
                    let color = 'bg-emerald-500';
                    if (char === 'y') color = 'bg-amber-400';
                    if (char === 'r') color = 'bg-red-500';

                    return (
                      <div
                        key={idx}
                        className={`w-7 h-9 rounded-md ${color} flex items-center justify-center text-slate-950 font-bold text-xs shadow-md`}
                      >
                        {char.toUpperCase()}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Webster Timing Metrics */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6">
                <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800 text-center">
                  <Clock className="w-5 h-5 text-emerald-400 mx-auto mb-1" />
                  <div className="text-xs text-slate-400">Green Phase Duration</div>
                  <div className="text-2xl font-black text-emerald-400 mt-1">
                    {currentJunction.green_duration_seconds}s
                  </div>
                </div>

                <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800 text-center">
                  <AlertOctagon className="w-5 h-5 text-red-400 mx-auto mb-1" />
                  <div className="text-xs text-slate-400">Red Phase Duration</div>
                  <div className="text-2xl font-black text-red-400 mt-1">
                    {currentJunction.red_duration_seconds}s
                  </div>
                </div>

                <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800 text-center">
                  <Activity className="w-5 h-5 text-cyan-400 mx-auto mb-1" />
                  <div className="text-xs text-slate-400">Total Cycle Length</div>
                  <div className="text-2xl font-black text-cyan-400 mt-1">
                    {currentJunction.cycle_length_seconds}s
                  </div>
                </div>
              </div>

              {/* Delay Reduction Metric */}
              <div className="mt-6 p-4 rounded-xl bg-gradient-to-r from-emerald-500/10 to-teal-500/10 border border-emerald-500/30 flex items-center justify-between text-xs">
                <div>
                  <div className="font-bold text-white">Congestion Reduction Achieved</div>
                  <div className="text-slate-400">Compared against fixed un-adapted 30s signal cycle</div>
                </div>
                <div className="text-xl font-black text-emerald-400">
                  +{currentJunction.congestion_reduction_percent}% Faster Flow
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
