import React from 'react';

export const MapLegend: React.FC = () => {
  return (
    <div className="glass-panel p-3.5 rounded-xl border border-slate-800 text-xs text-slate-300 space-y-2 select-none shadow-xl">
      <div className="font-bold text-white uppercase text-[10px] tracking-wider text-slate-400">
        Map Legend & Overlay Indicators
      </div>
      
      {/* Road Congestion Color Scale */}
      <div className="space-y-1">
        <div className="text-[11px] font-semibold text-slate-400">Traffic Congestion</div>
        <div className="grid grid-cols-4 gap-1.5 text-[10px] text-center font-bold">
          <div className="bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded py-0.5">Smooth</div>
          <div className="bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded py-0.5">Moderate</div>
          <div className="bg-red-500/20 text-red-400 border border-red-500/30 rounded py-0.5">High</div>
          <div className="bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 rounded py-0.5">Green Wave</div>
        </div>
      </div>

      {/* Vehicle Markers */}
      <div className="space-y-1">
        <div className="text-[11px] font-semibold text-slate-400">Vehicle Categories</div>
        <div className="flex flex-wrap gap-2 text-[10px]">
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-cyan-400" /> Car</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-indigo-400" /> Bus</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-amber-400" /> Truck</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-emerald-400" /> EV</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-red-500 animate-ping" /> Emergency</span>
        </div>
      </div>
    </div>
  );
};
