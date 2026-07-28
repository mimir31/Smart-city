import {
  Activity,
  Siren,
  Leaf,
  TrafficCone,
  TimerReset,
  Cpu,
} from "lucide-react";
import { useMemo } from "react";
import { useTrafficStore } from "../../store/useTrafficStore";

export function ActivityFeed() {
  const {
    liveTraffic,
    emergencyData,
    emissionData,
    signalData,
  } = useTrafficStore();

  const events = useMemo(() => {
    const list = [];

    if (liveTraffic) {
      list.push({
        icon: TrafficCone,
        color: "text-amber-400",
        title: "Traffic Updated",
        message: `${liveTraffic.total_vehicles} vehicles currently active`,
      });
    }

    if (
      emergencyData &&
      emergencyData.active_corridors_count > 0
    ) {
      list.push({
        icon: Siren,
        color: "text-emerald-400",
        title: "Emergency Corridor",
        message: `${emergencyData.active_corridors_count} corridor(s) active`,
      });
    }

    if (signalData) {
      list.push({
        icon: TimerReset,
        color: "text-cyan-400",
        title: "Adaptive Signals",
        message: `${signalData.intersections_count} intersections monitored`,
      });
    }

    if (emissionData) {
      list.push({
        icon: Leaf,
        color: "text-lime-400",
        title: "Emission Monitoring",
        message: `City score ${emissionData.overall_city_emission_score}`,
      });
    }

    list.push({
      icon: Cpu,
      color: "text-violet-400",
      title: "AI Decision Engine",
      message: "All prediction services operational",
    });

    return list;
  }, [liveTraffic, emergencyData, emissionData, signalData]);

  return (
    <div className="rounded-2xl border border-slate-700 bg-slate-900/70 backdrop-blur-xl p-6 shadow-xl">

      <div className="flex items-center gap-3 mb-6">

        <div className="rounded-xl bg-cyan-500/20 p-3">
          <Activity className="h-6 w-6 text-cyan-400" />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Live Activity Feed
          </h2>

          <p className="text-sm text-slate-400">
            Real-time city events
          </p>
        </div>

      </div>

      <div className="space-y-4">

        {events.map((event, index) => {
          const Icon = event.icon;

          return (
            <div
              key={index}
              className="flex gap-4 rounded-xl border border-slate-700 bg-slate-800/50 p-4 hover:border-cyan-500/40 transition"
            >
              <div
                className={`mt-1 ${event.color}`}
              >
                <Icon size={20} />
              </div>

              <div className="flex-1">

                <div className="flex items-center justify-between">

                  <h3 className="font-medium text-white">
                    {event.title}
                  </h3>

                  <span className="text-xs text-slate-500">
                    LIVE
                  </span>

                </div>

                <p className="mt-1 text-sm text-slate-400">
                  {event.message}
                </p>

              </div>

            </div>
          );
        })}

      </div>

    </div>
  );
}