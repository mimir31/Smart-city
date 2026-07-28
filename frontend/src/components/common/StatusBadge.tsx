import React from 'react';

interface StatusBadgeProps {
  status: string;
  size?: 'sm' | 'md';
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = 'md' }) => {
  const getBadgeStyle = (stat: string) => {
    const s = stat.toUpperCase();
    if (s === 'SMOOTH' || s === 'LOW' || s === 'GREEN_ZONE' || s === 'ULTRA_LOW') {
      return 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30';
    }
    if (s === 'MODERATE' || s === 'MEDIUM') {
      return 'bg-amber-500/15 text-amber-400 border-amber-500/30';
    }
    if (s === 'CONGESTED' || s === 'HIGH' || s === 'POLLUTION_HOTSPOT') {
      return 'bg-red-500/15 text-red-400 border-red-500/30';
    }
    if (s === 'GRIDLOCK' || s === 'SEVERE') {
      return 'bg-rose-600/20 text-rose-300 border-rose-500/50 animate-pulse';
    }
    return 'bg-slate-800 text-slate-300 border-slate-700';
  };

  const px = size === 'sm' ? 'px-2 py-0.5 text-[10px]' : 'px-2.5 py-1 text-xs';

  return (
    <span
      className={`inline-flex items-center font-bold tracking-wide border rounded-full ${px} ${getBadgeStyle(
        status
      )}`}
    >
      {status}
    </span>
  );
};
