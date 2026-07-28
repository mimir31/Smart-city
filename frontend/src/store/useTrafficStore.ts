import { create } from 'zustand';
import {
  EmergencyActiveResponse,
  EmergencyCorridor,
  FusedVehicleTelemetry,
  IntersectionSignalStatus,
  NetworkEmissionResponse,
  PageType,
  RouteRecommendationResponse,
  SignalNetworkStatusResponse,
  UnifiedTrafficState,
  VehicleClass,
} from '../types';
import {
  fetchActiveEmergencyCorridors,
  fetchLiveTrafficState,
  fetchNetworkEmissions,
  fetchRouteRecommendations,
  fetchSignalStatus,
} from '../services/api';

interface RealtimePayload {
  vehicles: FusedVehicleTelemetry[];
  signals: IntersectionSignalStatus[];
  emergencies: EmergencyCorridor[];
  congestion: any;
  timestamp: string;
}

interface TrafficStoreState {
  activePage: PageType;
  isPolling: boolean;
  lastUpdated: string | null;

  // Data
  liveTraffic: UnifiedTrafficState | null;
  routeData: RouteRecommendationResponse | null;
  signalData: SignalNetworkStatusResponse | null;
  emergencyData: EmergencyActiveResponse | null;
  emissionData: NetworkEmissionResponse | null;

  // Selected State
  selectedVehicleId: string | null;
  selectedJunctionId: string | null;

  // Actions
  setActivePage: (page: PageType) => void;
  togglePolling: () => void;
  setSelectedVehicleId: (id: string | null) => void;
  setSelectedJunctionId: (id: string | null) => void;
  refreshAllData: () => Promise<void>;
  updateRealtimeTelemetry: (payload: RealtimePayload) => void;
  requestRoute: (source: string, destination: string, vehicleClass: VehicleClass) => Promise<void>;
}

export const useTrafficStore = create<TrafficStoreState>((set, get) => ({
  activePage: 'traffic',
  isPolling: true,
  lastUpdated: null,

  liveTraffic: null,
  routeData: null,
  signalData: null,
  emergencyData: null,
  emissionData: null,

  selectedVehicleId: null,
  selectedJunctionId: null,

  setActivePage: (page: PageType) => set({ activePage: page }),
  togglePolling: () => set((state) => ({ isPolling: !state.isPolling })),
  setSelectedVehicleId: (id: string | null) => set({ selectedVehicleId: id }),
  setSelectedJunctionId: (id: string | null) => set({ selectedJunctionId: id }),

  updateRealtimeTelemetry: (payload: RealtimePayload) => {
    set((state) => {
      const emergencyVehiclesCount = payload.vehicles.filter((v) => v.is_emergency).length;

      const updatedTraffic: UnifiedTrafficState = {
        timestamp: payload.timestamp,
        total_vehicles: payload.vehicles.length,
        emergency_vehicles_count: emergencyVehiclesCount,
        average_network_speed_kmh: payload.congestion?.average_network_speed_kmh || 31.5,
        network_congestion_index: payload.congestion?.network_congestion_index || 38.2,
        congestion_status: payload.congestion?.congestion_status || 'MODERATE',
        active_road_segments: payload.congestion?.active_road_segments || 4,
        road_densities: payload.congestion?.road_densities || [],
        vehicles: payload.vehicles,
      };

      const updatedSignals: SignalNetworkStatusResponse = {
        intersections_count: payload.signals.length,
        adaptive_mode_enabled: true,
        active_priority_overrides: payload.signals.filter((s) => s.priority_override_active).length,
        intersections: payload.signals,
      };

      const updatedEmergencies: EmergencyActiveResponse = {
        active_corridors_count: payload.emergencies.length,
        corridors: payload.emergencies,
      };

      return {
        liveTraffic: updatedTraffic,
        signalData: updatedSignals,
        emergencyData: updatedEmergencies,
        lastUpdated: new Date(payload.timestamp).toLocaleTimeString(),
      };
    });
  },

  refreshAllData: async () => {
    try {
      const [traffic, signals, emergency, emissions] = await Promise.all([
        fetchLiveTrafficState(),
        fetchSignalStatus(),
        fetchActiveEmergencyCorridors(),
        fetchNetworkEmissions(),
      ]);

      set({
        liveTraffic: traffic,
        signalData: signals,
        emergencyData: emergency,
        emissionData: emissions,
        lastUpdated: new Date().toLocaleTimeString(),
      });
    } catch (err) {
      console.error('Error refreshing store data:', err);
    }
  },

  requestRoute: async (source: string, destination: string, vehicleClass: VehicleClass) => {
    try {
      const routes = await fetchRouteRecommendations(source, destination, vehicleClass);
      set({ routeData: routes });
    } catch (err) {
      console.error('Error requesting route:', err);
    }
  },
}));
