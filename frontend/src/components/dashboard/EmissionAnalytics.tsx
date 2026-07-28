import {
  Leaf,
  Fuel,
  Factory,
  TrendingDown,
  Award,
} from "lucide-react";

import { useTrafficStore } from "../../store/useTrafficStore";

export function EmissionAnalytics() {
  const { emissionData } = useTrafficStore();

  const score =
    emissionData?.overall_city_emission_score ?? 0;

  const progress = Math.min(score, 100);

  return (
    <div className="rounded-2xl border border-emerald-500/20 bg-slate-900/70 backdrop-blur-xl p-6 shadow-xl">

      {/* Header */}

      <div className="flex items-center gap-3 mb-6">

        <div className="rounded-xl bg-emerald-500/20 p-3">
          <Leaf className="h-6 w-6 text-emerald-400" />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Emission Analytics
          </h2>

          <p className="text-sm text-slate-400">
            Environmental Performance
          </p>
        </div>

      </div>

      {/* Overall Score */}

      <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-5 mb-6">

        <div className="text-sm text-slate-300">
          Overall City Score
        </div>

        <div className="mt-2 text-4xl font-bold text-white">
          {score.toFixed(0)}
          <span className="text-xl text-slate-400"> /100</span>
        </div>

        <div className="mt-4 h-3 rounded-full bg-slate-700 overflow-hidden">

          <div
            className="h-full rounded-full bg-emerald-500 transition-all duration-700"
            style={{
              width: `${progress}%`,
            }}
          />

        </div>

      </div>

      {/* Metrics */}

      <div className="grid grid-cols-2 gap-4">

        <div className="rounded-xl bg-slate-800 p-4">

          <Leaf className="text-emerald-400 mb-2" />

          <div className="text-sm text-slate-400">
            CO₂
          </div>

          <div className="mt-1 text-2xl font-bold text-white">
            {emissionData?.total_co2_emissions_kg.toFixed(1) ?? "--"} kg
          </div>

        </div>

        <div className="rounded-xl bg-slate-800 p-4">

          <Fuel className="text-cyan-400 mb-2" />

          <div className="text-sm text-slate-400">
            Fuel
          </div>

          <div className="mt-1 text-2xl font-bold text-white">
            {emissionData?.total_fuel_consumption_liters.toFixed(1) ?? "--"} L
          </div>

        </div>

        <div className="rounded-xl bg-slate-800 p-4">

          <Factory className="text-amber-400 mb-2" />

          <div className="text-sm text-slate-400">
            NOx
          </div>

          <div className="mt-1 text-2xl font-bold text-white">
            {emissionData?.total_nox_emissions_grams.toFixed(1) ?? "--"} g
          </div>

        </div>

        <div className="rounded-xl bg-slate-800 p-4">

          <TrendingDown className="text-lime-400 mb-2" />

          <div className="text-sm text-slate-400">
            AI Reduction
          </div>

          <div className="mt-1 text-2xl font-bold text-lime-400">
            18%
          </div>

        </div>

      </div>

      {/* Polluting Corridor */}

      <div className="mt-6 rounded-xl border border-slate-700 bg-slate-800 p-5">

        <div className="flex items-center gap-2 mb-3">

          <Award
            className="text-yellow-400"
            size={20}
          />

          <span className="font-semibold text-white">
            Highest Emission Corridor
          </span>

        </div>

        <div className="text-lg font-semibold text-cyan-300">

          {emissionData?.top_polluting_corridors?.[0]
  ? `${emissionData.top_polluting_corridors[0].from_node} → ${emissionData.top_polluting_corridors[0].to_node}`
  : "No Data"}

        </div>

        <div className="mt-2 text-sm text-slate-400">
          AI continuously monitors this corridor and recommends adaptive
          signal timing and eco-routing to reduce emissions.
        </div>

      </div>

    </div>
  );
}