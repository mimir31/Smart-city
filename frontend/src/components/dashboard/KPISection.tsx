import React from "react";
import {
  Car,
  Gauge,
  Activity,
  Cpu,
  Leaf,
  Fuel,
  AlertTriangle,
  Siren,
} from "lucide-react";

import { StatCard } from "../common/StatCard";
import {
  UnifiedTrafficState,
  SignalNetworkStatusResponse,
  NetworkEmissionResponse,
} from "../../types";

interface KPISectionProps {
  liveTraffic: UnifiedTrafficState | null;
  signalData: SignalNetworkStatusResponse | null;
  emissionData: NetworkEmissionResponse | null;
}

export const KPISection: React.FC<KPISectionProps> = ({
  liveTraffic,
  signalData,
  emissionData,
}) => {
  return (
    <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">

      <StatCard
        title="Vehicles"
        value={liveTraffic?.total_vehicles ?? 0}
        subtitle="Live detected"
        icon={Car}
        color="cyan"
      />

      <StatCard
        title="Average Speed"
        value={`${(liveTraffic?.average_network_speed_kmh ?? 0).toFixed(1)} km/h`}
        subtitle="Network average"
        icon={Gauge}
        color="emerald"
      />

      <StatCard
        title="Congestion"
        value={`${(liveTraffic?.network_congestion_index ?? 0).toFixed(1)}%`}
        subtitle={liveTraffic?.congestion_status ?? "Unknown"}
        icon={Activity}
        color="amber"
      />

      <StatCard
        title="Emergency"
        value={liveTraffic?.emergency_vehicles_count ?? 0}
        subtitle="Active vehicles"
        icon={Siren}
        color="red"
      />

      <StatCard
        title="Signals"
        value={signalData?.intersections_count ?? 0}
        subtitle="Adaptive junctions"
        icon={Cpu}
        color="indigo"
      />

      <StatCard
        title="CO₂"
        value={`${(emissionData?.total_co2_emissions_kg ?? 0).toFixed(1)} kg`}
        subtitle="City emissions"
        icon={Leaf}
        color="emerald"
      />

      <StatCard
        title="Fuel"
        value={`${(emissionData?.total_fuel_consumption_liters ?? 0).toFixed(1)} L`}
        subtitle="Network consumption"
        icon={Fuel}
        color="amber"
      />

      <StatCard
        title="NOx"
        value={`${(emissionData?.total_nox_emissions_grams ?? 0).toFixed(0)} g`}
        subtitle="Air pollutants"
        icon={AlertTriangle}
        color="red"
      />

    </div>
  );
};