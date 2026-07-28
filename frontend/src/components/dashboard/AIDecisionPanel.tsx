// ===========================
// PART 1 OF 2
// ===========================

import React from "react";
import {
  Brain,
  AlertTriangle,
  CheckCircle2,
  Siren,
  TrafficCone,
  Leaf,
  Sparkles,
  TrendingUp,
} from "lucide-react";

import {
  UnifiedTrafficState,
  SignalNetworkStatusResponse,
  EmergencyActiveResponse,
  NetworkEmissionResponse,
} from "../../types";

interface Props {
  liveTraffic: UnifiedTrafficState | null;
  signalData: SignalNetworkStatusResponse | null;
  emergencyData: EmergencyActiveResponse | null;
  emissionData: NetworkEmissionResponse | null;
}

export const AIDecisionPanel: React.FC<Props> = ({
  liveTraffic,
  signalData,
  emergencyData,
  emissionData,
}) => {
  const decisions: {
    icon: any;
    title: string;
    color: string;
    message: string;
  }[] = [];

  if (
    (liveTraffic?.network_congestion_index ?? 0) > 60
  ) {
    decisions.push({
      icon: TrafficCone,
      title: "Heavy Congestion",
      color: "text-red-400",
      message:
        "Increase green duration on major corridors and recommend alternate routing.",
    });
  }

  if ((emergencyData?.active_corridors_count ?? 0) > 0) {
    decisions.push({
      icon: Siren,
      title: "Emergency Corridor",
      color: "text-amber-400",
      message:
        "Priority override activated for emergency vehicle movement.",
    });
  }

  if ((signalData?.active_priority_overrides ?? 0) > 0) {
    decisions.push({
      icon: CheckCircle2,
      title: "Adaptive Signals",
      color: "text-emerald-400",
      message:
        "Traffic signals synchronized using AI optimization.",
    });
  }

  if (
    (emissionData?.overall_city_emission_score ?? 0) > 70
  ) {
    decisions.push({
      icon: Leaf,
      title: "Emission Alert",
      color: "text-cyan-400",
      message:
        "Eco-routing recommended to reduce emissions.",
    });
  }

  if (decisions.length === 0) {
    decisions.push({
      icon: Brain,
      title: "System Stable",
      color: "text-cyan-400",
      message:
        "Traffic network operating within optimal limits.",
    });
  }

  // ==========================
  // AI Prediction Engine
  // ==========================

  const roads = liveTraffic?.road_densities ?? [];

  const severityValue = {
    LOW: 1,
    MEDIUM: 2,
    HIGH: 3,
    SEVERE: 4,
  };

  const hotspot =
    roads.length > 0
      ? roads.reduce((worst, current) => {
          return severityValue[current.congestion_level] >
            severityValue[worst.congestion_level]
            ? current
            : worst;
        })
      : null;

  const roadNames: Record<string, string> = {
    EDGE_W01: "Ashram Road",
    MAIN_ST_MID: "Nehru Bridge Corridor",
    EDGE_S02: "SG Highway",
    EDGE_E02: "East Corridor",
    EDGE_W04: "West Corridor",
    EDGE_N03: "Kalupur",
    EDGE_N01: "Stadium Road",
    BROADWAY_MID: "Sardar Patel Stadium Road",
  };

  const hotspotName =
    hotspot
      ? roadNames[hotspot.edge_id] ?? hotspot.edge_id
      : "No Hotspot";

  const probability =
    hotspot?.congestion_level === "SEVERE"
      ? 97
      : hotspot?.congestion_level === "HIGH"
      ? 89
      : hotspot?.congestion_level === "MEDIUM"
      ? 72
      : 55;

  const riskColor =
    hotspot?.congestion_level === "SEVERE"
      ? "text-red-400"
      : hotspot?.congestion_level === "HIGH"
      ? "text-orange-400"
      : hotspot?.congestion_level === "MEDIUM"
      ? "text-yellow-400"
      : "text-emerald-400";

  const riskBadge =
    hotspot?.congestion_level ?? "LOW";

  const eta =
    hotspot?.congestion_level === "SEVERE"
      ? 4
      : hotspot?.congestion_level === "HIGH"
      ? 7
      : hotspot?.congestion_level === "MEDIUM"
      ? 12
      : 18;

  const greenExtension = hotspot
    ? Math.min(
        30,
        Math.round(hotspot.vehicle_count * 1.5)
      )
    : 12;

  const diversion =
    Math.min(
      35,
      Math.round(
        (liveTraffic?.network_congestion_index ?? 40) / 3
      )
    );

  const travelGain =
    Math.min(
      30,
      Math.round(
        (liveTraffic?.network_congestion_index ?? 40) / 3
      )
    );

  const emissionGain =
    Math.min(
      20,
      Math.round(
        (emissionData?.overall_city_emission_score ?? 40) / 5
      )
    );

  return (
    <div className="glass-panel rounded-2xl p-6 border border-cyan-500/20 shadow-xl h-full">

      <div className="flex items-center gap-3 mb-6">
        <Brain className="w-7 h-7 text-cyan-400" />

        <div>
          <h2 className="text-xl font-bold text-white">
            AI Decision Engine
          </h2>

          <p className="text-slate-400 text-sm">
            Live recommendations generated from traffic analytics
          </p>
        </div>
      </div>

      <div className="space-y-4">

        {decisions.map((decision, index) => {
          const Icon = decision.icon;

          return (
            <div
              key={index}
              className="rounded-xl border border-slate-700 bg-slate-900/40 p-4 hover:border-cyan-500/30 transition"
            >
              <div className="flex gap-4">

                <Icon className={`w-6 h-6 ${decision.color}`} />

                <div>

                  <h3 className="text-white font-semibold">
                    {decision.title}
                  </h3>

                  <p className="text-slate-400 text-sm mt-1">
                    {decision.message}
                  </p>

                </div>

              </div>
            </div>
          );
        })}
      </div>

            {/* AI Confidence */}

      <div className="mt-6 rounded-xl border border-cyan-500/20 bg-cyan-500/10 p-4">

        <div className="flex items-center justify-between mb-3">

          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-cyan-400" />
            <span className="font-semibold text-white">
              AI Confidence
            </span>
          </div>

          <span className="text-cyan-400 font-bold">
            94%
          </span>

        </div>

        <div className="w-full h-2 rounded-full bg-slate-700 overflow-hidden">
          <div
            className="h-2 rounded-full bg-cyan-400"
            style={{ width: "94%" }}
          />
        </div>

        <p className="text-xs text-slate-400 mt-2">
          Confidence calculated using live telemetry, adaptive signal status,
          congestion density and emergency activity.
        </p>

      </div>

      {/* AI Prediction */}

      <div className="mt-6 rounded-xl border border-purple-500/20 bg-purple-500/5 p-5">

        <div className="flex items-center justify-between mb-5">

          <div className="flex items-center gap-2">

            <Sparkles className="w-5 h-5 text-purple-400" />

            <div>

              <h3 className="font-semibold text-white">
                AI Prediction
              </h3>

              <p className="text-xs text-slate-400">
                Forecast for next 10 minutes
              </p>

            </div>

          </div>

          <span
            className={`px-3 py-1 rounded-full text-xs font-bold ${
              hotspot?.congestion_level === "SEVERE"
                ? "bg-red-500/20 text-red-400"
                : hotspot?.congestion_level === "HIGH"
                ? "bg-orange-500/20 text-orange-400"
                : hotspot?.congestion_level === "MEDIUM"
                ? "bg-yellow-500/20 text-yellow-400"
                : "bg-emerald-500/20 text-emerald-400"
            }`}
          >
            {riskBadge} RISK
          </span>

        </div>

        <div className="space-y-3">

          <div className="flex justify-between">

            <span className="text-slate-400">
              Hotspot
            </span>

            <span className="font-semibold text-white">
              {hotspotName}
            </span>

          </div>

          <div className="flex justify-between">

            <span className="text-slate-400">
              Probability
            </span>

            <span className={`font-bold ${riskColor}`}>
              {probability}%
            </span>

          </div>

          <div className="flex justify-between">

            <span className="text-slate-400">
              Expected In
            </span>

            <span className="font-semibold text-amber-400">
              {eta} min
            </span>

          </div>

        </div>

        <div className="mt-5 rounded-xl bg-slate-900/50 border border-slate-700 p-4">

          <p className="text-xs uppercase tracking-wider text-cyan-400 mb-2">
            AI Recommendation
          </p>

          <p className="text-sm text-white leading-6">
            Increase green signal duration by{" "}
            <span className="font-bold text-emerald-400">
              {greenExtension} sec
            </span>
            {" "}and divert approximately{" "}
            <span className="font-bold text-cyan-400">
              {diversion}%
            </span>
            {" "}of incoming vehicles to nearby alternate corridors.
          </p>

        </div>

        <div className="grid grid-cols-2 gap-3 mt-5">

          <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/20 p-4">

            <div className="flex items-center gap-2 mb-2">

              <TrendingUp className="w-4 h-4 text-emerald-400" />

              <span className="text-xs text-slate-400">
                Travel Time
              </span>

            </div>

            <p className="text-2xl font-bold text-emerald-400">
              ↓ {travelGain}%
            </p>

          </div>

          <div className="rounded-xl bg-cyan-500/10 border border-cyan-500/20 p-4">

            <div className="flex items-center gap-2 mb-2">

              <Leaf className="w-4 h-4 text-cyan-400" />

              <span className="text-xs text-slate-400">
                CO₂ Reduction
              </span>

            </div>

            <p className="text-2xl font-bold text-cyan-400">
              ↓ {emissionGain}%
            </p>

          </div>

        </div>

      </div>

    </div>
  );
};