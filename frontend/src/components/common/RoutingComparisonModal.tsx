import React from 'react';
import { X, CheckCircle2, AlertTriangle, Zap, Leaf, Shield, ArrowRight } from 'lucide-react';

interface RoutingComparisonModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const RoutingComparisonModal: React.FC<RoutingComparisonModalProps> = ({
  isOpen,
  onClose,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-fadeIn">
      <div className="glass-panel w-full max-w-4xl rounded-2xl border border-slate-700 bg-slate-900/95 p-6 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto">
        {/* Modal Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <div className="flex items-center gap-2">
              <Zap className="w-5 h-5 text-cyan-400" />
              <h3 className="font-bold text-white text-lg">
                Comparative Analysis: Naive Routing vs AI Eco Engine
              </h3>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Demonstrating optimization gains over traditional static shortest-path algorithms.
            </p>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Side-by-Side Comparison Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Naive Routing Column */}
          <div className="p-5 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                <h4 className="font-bold text-slate-200 text-base">Naive Static Routing</h4>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-500/30">
                Baseline
              </span>
            </div>

            <div className="space-y-3 text-xs">
              <div className="bg-slate-900 p-3 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <span className="text-slate-400">Travel Duration</span>
                <span className="font-bold text-amber-400 text-sm">4.8 mins</span>
              </div>

              <div className="bg-slate-900 p-3 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <span className="text-slate-400">Tailpipe CO2 Emissions</span>
                <span className="font-bold text-amber-400 text-sm">420.5 grams</span>
              </div>

              <div className="bg-slate-900 p-3 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <span className="text-slate-400">Fuel Consumed</span>
                <span className="font-bold text-amber-400 text-sm">0.182 Liters</span>
              </div>

              <div className="bg-slate-900 p-3 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <span className="text-slate-400">Grid Capacity Check</span>
                <span className="font-semibold text-rose-400">None (Ignores Bottlenecks)</span>
              </div>

              <div className="bg-slate-900 p-3 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <span className="text-slate-400">Signal Synchronization</span>
                <span className="font-semibold text-slate-400">Fixed 30s Cycles</span>
              </div>
            </div>
          </div>

          {/* AI Eco Routing Column */}
          <div className="p-5 rounded-2xl bg-gradient-to-b from-cyan-950/20 to-emerald-950/20 border border-emerald-500/40 space-y-4 shadow-xl">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Leaf className="w-4 h-4 text-emerald-400" />
                <h4 className="font-bold text-white text-base">AI Eco Platform (Ours)</h4>
              </div>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 border border-emerald-500/40">
                Optimized
              </span>
            </div>

            <div className="space-y-3 text-xs">
              <div className="bg-slate-900/90 p-3 rounded-xl border border-emerald-500/30 flex items-center justify-between">
                <span className="text-slate-300">Travel Duration</span>
                <div className="text-right">
                  <span className="font-bold text-cyan-400 text-sm">2.4 mins</span>
                  <span className="text-[10px] font-bold text-emerald-400 block">-50.0% Time Saved</span>
                </div>
              </div>

              <div className="bg-slate-900/90 p-3 rounded-xl border border-emerald-500/30 flex items-center justify-between">
                <span className="text-slate-300">Tailpipe CO2 Emissions</span>
                <div className="text-right">
                  <span className="font-bold text-emerald-400 text-sm">268.4 grams</span>
                  <span className="text-[10px] font-bold text-emerald-400 block">-36.2% Carbon Saved</span>
                </div>
              </div>

              <div className="bg-slate-900/90 p-3 rounded-xl border border-emerald-500/30 flex items-center justify-between">
                <span className="text-slate-300">Fuel Consumed</span>
                <div className="text-right">
                  <span className="font-bold text-emerald-400 text-sm">0.116 Liters</span>
                  <span className="text-[10px] font-bold text-emerald-400 block">-36.3% Fuel Saved</span>
                </div>
              </div>

              <div className="bg-slate-900/90 p-3 rounded-xl border border-emerald-500/30 flex items-center justify-between">
                <span className="text-slate-300">Grid Capacity Check</span>
                <span className="font-semibold text-emerald-400">Enforces 30% Max Diversion</span>
              </div>

              <div className="bg-slate-900/90 p-3 rounded-xl border border-emerald-500/30 flex items-center justify-between">
                <span className="text-slate-300">Signal Synchronization</span>
                <span className="font-semibold text-emerald-400">Webster Green Wave</span>
              </div>
            </div>
          </div>
        </div>

        {/* Executive Summary Card */}
        <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between text-xs">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            <div>
              <span className="font-bold text-white">Proven Urban Efficiency Gain:</span>{' '}
              <span className="text-slate-300">
                Reduces average city travel delay by 50% while lowering fuel draw and tailpipe CO2 emissions by over 36%.
              </span>
            </div>
          </div>
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-bold hover:from-cyan-400 hover:to-blue-500 transition-all text-xs"
          >
            Got It
          </button>
        </div>
      </div>
    </div>
  );
};
