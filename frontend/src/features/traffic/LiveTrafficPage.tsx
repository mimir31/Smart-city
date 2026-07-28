import { useEffect } from "react";

import { useTrafficStore } from "../../store/useTrafficStore";

import { CommandCenterBanner } from "../../components/dashboard/CommandCenterBanner";
import { KPISection } from "../../components/dashboard/KPISection";
import { AIDecisionPanel } from "../../components/dashboard/AIDecisionPanel";
import { GreenCorridorCard } from "../../components/dashboard/GreenCorridorCard";
import { ActivityFeed } from "../../components/dashboard/ActivityFeed";
import { EmissionAnalytics } from "../../components/dashboard/EmissionAnalytics";
import { JunctionStatus } from "../../components/dashboard/JunctionStatus";
import { TrafficMap } from "../map/TrafficMap";

export function LiveTrafficPage() {
  const {
    liveTraffic,
    signalData,
    emergencyData,
    emissionData,
    refreshAllData,
  } = useTrafficStore();

  useEffect(() => {
    refreshAllData();

    const interval = setInterval(() => {
      refreshAllData();
    }, 5000);

    return () => clearInterval(interval);
  }, [refreshAllData]);

  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <div className="mx-auto max-w-7xl space-y-6 p-6">

        {/* Banner */}
        <CommandCenterBanner />

        {/* KPI Cards */}
        <KPISection
          liveTraffic={liveTraffic}
          signalData={signalData}
          emissionData={emissionData}
        />

        {/* Traffic Map + AI Decision */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">

          <div className="xl:col-span-2 h-[650px]">
            <TrafficMap />
          </div>

          <AIDecisionPanel
            liveTraffic={liveTraffic}
            signalData={signalData}
            emergencyData={emergencyData}
            emissionData={emissionData}
          />

        </div>

        {/* Green Corridor + Activity Feed */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">

          <GreenCorridorCard />

          <ActivityFeed />

        </div>

        {/* Emissions + Junction Status */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">

          <EmissionAnalytics />

          <JunctionStatus />

        </div>

      </div>
    </main>
  );
}