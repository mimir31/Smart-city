import {
  TrafficCone,
  CheckCircle2,
  AlertTriangle,
  Clock3,
  Gauge,
  Shield,
} from "lucide-react";

import { useTrafficStore } from "../../store/useTrafficStore";

export function JunctionStatus() {
  const { signalData } = useTrafficStore();

  const intersections = signalData?.intersections ?? [];

  return (
    <div className="rounded-2xl border border-slate-700 bg-slate-900/70 backdrop-blur-xl p-6 shadow-xl">

      {/* Header */}

      <div className="flex items-center gap-3 mb-6">

        <div className="rounded-xl bg-cyan-500/20 p-3">
          <TrafficCone className="h-6 w-6 text-cyan-400" />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Junction Status
          </h2>

          <p className="text-sm text-slate-400">
            Adaptive Signal Monitoring
          </p>
        </div>

      </div>

      <div className="space-y-4">

        {intersections.length === 0 && (
          <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6 text-center text-slate-400">
            No intersection data available.
          </div>
        )}

        {intersections.map((junction) => (
          <div
            key={junction.intersection_id}
            className="rounded-xl border border-slate-700 bg-slate-800/60 p-5 hover:border-cyan-500/40 transition"
          >

            {/* Top */}

            <div className="flex items-center justify-between">

              <div>

                <h3 className="text-lg font-semibold text-white">
                  {junction.intersection_name}
                </h3>

                <p className="text-sm text-slate-400 mt-1">
                  Current Phase • {junction.current_phase}
                </p>

              </div>

              {junction.priority_override_active ? (
                <div className="flex items-center gap-2 rounded-full bg-emerald-500/15 px-3 py-1 text-xs text-emerald-400">

                  <Shield size={14} />

                  Priority

                </div>
              ) : (
                <div className="flex items-center gap-2 rounded-full bg-slate-700 px-3 py-1 text-xs text-slate-300">

                  <CheckCircle2 size={14} />

                  Adaptive

                </div>
              )}

            </div>

            {/* Stats */}

            <div className="grid grid-cols-2 gap-4 mt-5">

              <div className="rounded-lg bg-slate-900/60 p-3">

                <div className="flex items-center gap-2 text-slate-400">

                  <AlertTriangle size={16} />

                  Queue

                </div>

                <div className="mt-2 text-2xl font-bold text-white">
                  {junction.total_intersection_queue}
                </div>

              </div>

              <div className="rounded-lg bg-slate-900/60 p-3">

                <div className="flex items-center gap-2 text-slate-400">

                  <Clock3 size={16} />

                  Delay

                </div>

                <div className="mt-2 text-2xl font-bold text-white">
                  {junction.average_intersection_delay_seconds.toFixed(1)} s
                </div>

              </div>

              <div className="rounded-lg bg-slate-900/60 p-3">

                <div className="text-slate-400">
                  Green
                </div>

                <div className="mt-2 text-xl font-semibold text-emerald-400">
                  {junction.green_duration_seconds}s
                </div>

              </div>

              <div className="rounded-lg bg-slate-900/60 p-3">

                <div className="text-slate-400">
                  Red
                </div>

                <div className="mt-2 text-xl font-semibold text-red-400">
                  {junction.red_duration_seconds}s
                </div>

              </div>

            </div>

            {/* Bottom */}

            <div className="mt-5 flex items-center justify-between border-t border-slate-700 pt-4">

              <div>

                <div className="text-xs text-slate-500">
                  Cycle Length
                </div>

                <div className="font-semibold text-white">
                  {junction.cycle_length_seconds}s
                </div>

              </div>

              <div className="text-right">

                <div className="flex items-center justify-end gap-2 text-lime-400">

                  <Gauge size={16} />

                  {junction.congestion_reduction_percent.toFixed(1)}%

                </div>

                <div className="text-xs text-slate-500">
                  Congestion Reduced
                </div>

              </div>

            </div>

          </div>
        ))}

      </div>

    </div>
  );
}