import {
  Siren,
  Route,
  ShieldCheck,
  TrafficCone,
  Clock3,
  CheckCircle2,
} from "lucide-react";
import { useTrafficStore } from "../../store/useTrafficStore";

export function GreenCorridorCard() {
  const { emergencyData } = useTrafficStore();

  const corridor =
    emergencyData?.corridors?.length ? emergencyData.corridors[0] : null;

  const active = (emergencyData?.active_corridors_count ?? 0) > 0;

  const progress = corridor
    ? Math.min(
        100,
        Math.max(
          5,
          100 - corridor.total_distance_km * 8
        )
      )
    : 0;

  return (
    <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/70 backdrop-blur-xl p-6 shadow-xl transition-all duration-300">

      {/* Header */}

      <div className="mb-6 flex items-center justify-between">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-emerald-500/20 p-3">
            <Siren className="h-6 w-6 text-emerald-400" />
          </div>

          <div>
            <h2 className="text-lg font-semibold text-white">
              Emergency Green Corridor
            </h2>

            <p className="text-sm text-slate-400">
              AI Priority Routing
            </p>
          </div>

        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold transition-all ${
            active
              ? "bg-emerald-500/20 text-emerald-400"
              : "bg-slate-700 text-slate-300"
          }`}
        >
          {active ? "ACTIVE" : "STANDBY"}
        </span>

      </div>

      <div className="space-y-5">

        {/* Vehicle */}

        <div className="flex justify-between">

          <span className="text-slate-400">
            Emergency Vehicle
          </span>

          <div className="text-right">

            <div className="font-semibold text-white">
              {corridor?.vehicle_type ?? "Emergency"}
            </div>

            <div className="text-xs text-slate-400">
              {corridor?.vehicle_id ?? "No Active Vehicle"}
            </div>

          </div>

        </div>

        {/* Destination */}

        <div className="flex justify-between">

          <span className="text-slate-400">
            Destination
          </span>

          <span className="font-medium text-white">
            {corridor?.destination_node ?? "Waiting"}
          </span>

        </div>

        {/* ETA */}

        <div className="flex justify-between">

          <span className="text-slate-400">
            ETA
          </span>

          <span className="flex items-center gap-2 font-semibold text-emerald-400">

            <Clock3 size={16} />

            {corridor
              ? `${corridor.total_eta_minutes.toFixed(1)} min`
              : "--"}

          </span>

        </div>

        {/* Progress */}

        <div>

          <div className="mb-2 flex justify-between text-sm">

            <span className="text-slate-400">
              Corridor Completion
            </span>

            <span className="font-medium text-emerald-400">
              {progress.toFixed(0)}%
            </span>

          </div>

          <div className="h-3 overflow-hidden rounded-full bg-slate-700">

            <div
              className="h-full rounded-full bg-gradient-to-r from-emerald-400 to-emerald-600 transition-all duration-1000 ease-out"
              style={{
                width: `${progress}%`,
              }}
            />

          </div>

        </div>

        {/* Statistics */}

        <div className="grid grid-cols-2 gap-4">

          <div className="rounded-xl bg-slate-800 p-4">

            <Route className="mb-2 text-cyan-400" />

            <div className="text-sm text-slate-400">
              Green Junctions
            </div>

            <div className="text-2xl font-bold text-white">
              {corridor?.green_wave_junctions?.length ?? 0}
            </div>

          </div>

          <div className="rounded-xl bg-slate-800 p-4">

            <TrafficCone className="mb-2 text-amber-400" />

            <div className="text-sm text-slate-400">
              Distance Left
            </div>

            <div className="text-2xl font-bold text-white">
              {corridor
                ? `${corridor.total_distance_km.toFixed(1)} km`
                : "--"}
            </div>

          </div>

        </div>

        {/* AI Recommendation */}

        <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-4">

          <div className="mb-3 flex items-center gap-2">

            <ShieldCheck
              size={20}
              className="text-emerald-400"
            />

            <span className="font-semibold text-white">
              AI Recommendation
            </span>

          </div>

          <ul className="space-y-2 text-sm">

            <li className="flex items-center gap-2 text-slate-300">

              <CheckCircle2
                size={16}
                className="text-emerald-400"
              />

              Priority Override Enabled

            </li>

            <li className="flex items-center gap-2 text-slate-300">

              <CheckCircle2
                size={16}
                className="text-emerald-400"
              />

              Signal Synchronization Active

            </li>

            <li className="flex items-center gap-2 text-slate-300">

              <CheckCircle2
                size={16}
                className="text-emerald-400"
              />

              {active
                ? "Estimated delay reduced by 34%"
                : "Awaiting emergency dispatch"}

            </li>

          </ul>

        </div>

      </div>

    </div>
  );
}