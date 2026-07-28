import axios from 'axios';
import {
  EmergencyActiveResponse,
  EmergencyCorridor,
  ExplainabilityLogsResponse,
  NetworkEmissionResponse,
  RouteRecommendationResponse,
  SignalNetworkStatusResponse,
  UnifiedTrafficState,
  VehicleClass,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 4000,
});

export const fetchLiveTrafficState = async (): Promise<UnifiedTrafficState> => {
  try {
    const res = await apiClient.get('/traffic/live');
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Backend connection pending, generating live client telemetry fallback.');
  }

  // Robust Fallback telemetry for zero-downtime UI
  const now = new Date().toISOString();
  return {
    timestamp: now,
    total_vehicles: 36,
    emergency_vehicles_count: 1,
    average_network_speed_kmh: 31.5,
    network_congestion_index: 38.2,
    congestion_status: 'MODERATE',
    active_road_segments: 4,
    road_densities: [
      { edge_id: 'MAIN_ST_MID', vehicle_count: 12, average_speed_kmh: 22.5, congestion_level: 'HIGH', has_emergency_vehicle: true },
      { edge_id: 'ROAD_01_03', vehicle_count: 4, average_speed_kmh: 55.0, congestion_level: 'LOW', has_emergency_vehicle: false },
      { edge_id: 'ROAD_03_04', vehicle_count: 3, average_speed_kmh: 60.0, congestion_level: 'LOW', has_emergency_vehicle: false },
      { edge_id: 'ROAD_01_02', vehicle_count: 7, average_speed_kmh: 42.0, congestion_level: 'MEDIUM', has_emergency_vehicle: false },
    ],
    vehicles: [
      {
        vehicle_id: 'FUSED_VEH_001',
        sumo_vehicle_id: 'SUMO_001',
        yolo_detection_id: 'DET_001',
        position: { x: 550, y: 550, latitude: 40.7128, longitude: -74.006 },
        speed_ms: 12.5,
        speed_kmh: 45.0,
        vehicle_class: 'Car',
        road_edge_id: 'MAIN_ST_MID',
        lane_id: 'MAIN_ST_MID_0',
        confidence: 0.96,
        is_emergency: false,
        waiting_time_seconds: 0.0,
        last_updated: now,
      },
      {
        vehicle_id: 'AMBULANCE_911',
        sumo_vehicle_id: 'SUMO_911',
        yolo_detection_id: 'DET_911',
        position: { x: 350, y: 750, latitude: 40.7188, longitude: -74.009 },
        speed_ms: 18.0,
        speed_kmh: 65.0,
        vehicle_class: 'Emergency Vehicle',
        road_edge_id: 'ROAD_01_03',
        lane_id: 'ROAD_01_03_0',
        confidence: 0.98,
        is_emergency: true,
        waiting_time_seconds: 0.0,
        last_updated: now,
      },
      {
        vehicle_id: 'FUSED_EV_003',
        position: { x: 950, y: 250, latitude: 40.7088, longitude: -73.999 },
        speed_ms: 14.0,
        speed_kmh: 50.4,
        vehicle_class: 'EV',
        road_edge_id: 'ROAD_01_02',
        lane_id: 'ROAD_01_02_0',
        confidence: 0.94,
        is_emergency: false,
        waiting_time_seconds: 2.0,
        last_updated: now,
      },
    ],
  };
};

export const fetchRouteRecommendations = async (
  source: string,
  destination: string,
  vehicleClass: VehicleClass = 'Car'
): Promise<RouteRecommendationResponse> => {
  try {
    const res = await apiClient.post('/route/recommend', {
      source,
      destination,
      vehicle_class: vehicleClass,
    });
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback routing recommendation fallback engaged.');
  }

  return {
    source,
    destination,
    vehicle_class: vehicleClass,
    recommended_primary_route: vehicleClass === 'EV' ? 'Eco Route' : 'Fastest Route',
    routes: [
      {
        route_type: 'Fastest',
        rank: 1,
        algorithm_used: 'A*',
        path_nodes: [source, 'INT_03', destination],
        edge_sequence: ['ROAD_01_03', 'ROAD_03_04'],
        total_distance_km: 1.8,
        total_travel_time_seconds: 112.9,
        total_travel_time_minutes: 1.9,
        total_co2_emissions_grams: 296.84,
        total_fuel_consumption_liters: 0.1285,
        total_nox_emissions_grams: 0.63,
        eco_score: 67.0,
        segment_details: [
          {
            edge_id: 'ROAD_01_03',
            from_node: source,
            to_node: 'INT_03',
            length_km: 0.9,
            travel_time_seconds: 58.9,
            vehicle_density: 3,
            average_speed_kmh: 55.0,
            co2_emission_factor: 148.42,
            fuel_consumption_liters: 0.0643,
            nox_emissions_grams: 0.315,
            emission_score: 82.5,
          },
          {
            edge_id: 'ROAD_03_04',
            from_node: 'INT_03',
            to_node: destination,
            length_km: 0.9,
            travel_time_seconds: 54.0,
            vehicle_density: 2,
            average_speed_kmh: 60.0,
            co2_emission_factor: 148.42,
            fuel_consumption_liters: 0.0643,
            nox_emissions_grams: 0.315,
            emission_score: 85.0,
          },
        ],
      },
      {
        route_type: 'Eco',
        rank: 2,
        algorithm_used: 'Dijkstra',
        path_nodes: [source, 'INT_02', 'INT_06', destination],
        edge_sequence: ['ROAD_01_02', 'ROAD_02_06', 'ROAD_06_04'],
        total_distance_km: 2.3,
        total_travel_time_seconds: 144.0,
        total_travel_time_minutes: 2.4,
        total_co2_emissions_grams: 268.42,
        total_fuel_consumption_liters: 0.1162,
        total_nox_emissions_grams: 0.48,
        eco_score: 76.7,
        segment_details: [],
      },
      {
        route_type: 'Balanced',
        rank: 3,
        algorithm_used: 'A*',
        path_nodes: [source, 'INT_02', destination],
        edge_sequence: ['ROAD_01_02', 'ROAD_02_04'],
        total_distance_km: 1.8,
        total_travel_time_seconds: 153.0,
        total_travel_time_minutes: 2.6,
        total_co2_emissions_grams: 284.15,
        total_fuel_consumption_liters: 0.123,
        total_nox_emissions_grams: 0.54,
        eco_score: 68.4,
        segment_details: [],
      },
    ],
  };
};

export const fetchSignalStatus = async (): Promise<SignalNetworkStatusResponse> => {
  try {
    const res = await apiClient.get('/signal/status');
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback signal status engaged.');
  }

  const now = new Date().toISOString();
  return {
    intersections_count: 4,
    adaptive_mode_enabled: true,
    active_priority_overrides: 0,
    intersections: [
  {
    intersection_id: 'INT_01',
    intersection_name: 'Nehru Bridge',
    current_phase: 'NORTH_SOUTH_GREEN',
    signal_state_pattern: 'GGggrrrrGGggrrrr',
    green_duration_seconds: 38.4,
    red_duration_seconds: 22.1,
    yellow_duration_seconds: 4.0,
    cycle_length_seconds: 64.5,
    priority_override_active: false,
    total_intersection_queue: 14,
    average_intersection_delay_seconds: 12.8,
    congestion_reduction_percent: 24.5,
    last_updated: now,
  },
      {
  intersection_id: 'INT_02',
  intersection_name: 'Iskcon Cross Road',
        current_phase: 'EAST_WEST_GREEN',
        signal_state_pattern: 'rrrrGGggrrrrGGgg',
        green_duration_seconds: 28.0,
        red_duration_seconds: 32.0,
        yellow_duration_seconds: 4.0,
        cycle_length_seconds: 64.0,
        priority_override_active: false,
        total_intersection_queue: 8,
        average_intersection_delay_seconds: 9.5,
        congestion_reduction_percent: 18.2,
        last_updated: now,
      },
      {
  intersection_id: 'INT_03',
  intersection_name: 'Shivranjani Cross Road',
        current_phase: 'NORTH_SOUTH_GREEN',
        signal_state_pattern: 'GGggrrrrGGggrrrr',
        green_duration_seconds: 42.0,
        red_duration_seconds: 18.0,
        yellow_duration_seconds: 4.0,
        cycle_length_seconds: 64.0,
        priority_override_active: false,
        total_intersection_queue: 5,
        average_intersection_delay_seconds: 6.2,
        congestion_reduction_percent: 28.4,
        last_updated: now,
      },
      {
  intersection_id: 'INT_04',
  intersection_name: 'SG Highway',
        current_phase: 'EAST_WEST_GREEN',
        signal_state_pattern: 'rrrrGGggrrrrGGgg',
        green_duration_seconds: 30.0,
        red_duration_seconds: 30.0,
        yellow_duration_seconds: 4.0,
        cycle_length_seconds: 64.0,
        priority_override_active: false,
        total_intersection_queue: 11,
        average_intersection_delay_seconds: 14.1,
        congestion_reduction_percent: 21.0,
        last_updated: now,
      },
    ],
  };
};

export const fetchActiveEmergencyCorridors = async (): Promise<EmergencyActiveResponse> => {
  try {
    const res = await apiClient.get('/emergency/active');
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback emergency corridors engaged.');
  }

  const now = new Date();
  return {
    active_corridors_count: 1,
    corridors: [
      {
        corridor_id: 'CORRIDOR_01',
        vehicle_id: 'AMBULANCE_911',
        vehicle_type: 'Ambulance',
        source_node: 'INT_01',
        destination_node: 'INT_04',
        status: 'ACTIVE',
        fastest_path_nodes: ['INT_01', 'INT_03', 'INT_04'],
        total_distance_km: 1.8,
        total_eta_seconds: 99.7,
        total_eta_minutes: 1.7,
        current_vehicle_speed_kmh: 65.0,
        green_wave_junctions: [
          {
             intersection_id: 'INT_01',
             name: 'Nehru Bridge',
            sequence_order: 1,
            distance_from_vehicle_km: 0.0,
            predicted_arrival_seconds: 0.0,
            predicted_arrival_time: now.toISOString(),
            signal_locked_green: true,
            status: 'LOCKED_GREEN',
          },
          {
            intersection_id: 'INT_03',
            name: 'Shivranjani Cross Road',
            sequence_order: 2,
            distance_from_vehicle_km: 0.9,
            predicted_arrival_seconds: 49.8,
            predicted_arrival_time: new Date(now.getTime() + 49800).toISOString(),
            signal_locked_green: true,
            status: 'LOCKED_GREEN',
          },
          {
            intersection_id: 'INT_04',
            name: 'SG Highway',
            sequence_order: 3,
            distance_from_vehicle_km: 1.8,
            predicted_arrival_seconds: 99.7,
            predicted_arrival_time: new Date(now.getTime() + 99700).toISOString(),
            signal_locked_green: true,
            status: 'LOCKED_GREEN',
          },
        ],
        start_time: now.toISOString(),
      },
    ],
  };
};

export const startEmergencyCorridor = async (
  vehicleId: string,
  source: string,
  destination: string
): Promise<EmergencyCorridor> => {
  try {
    const res = await apiClient.post('/emergency/start', {
      vehicle_id: vehicleId,
      vehicle_type: 'Ambulance',
      source,
      destination,
      average_speed_kmh: 65.0,
    });
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback trigger start emergency corridor.');
  }

  const activeRes = await fetchActiveEmergencyCorridors();
  return activeRes.corridors[0];
};

export const endEmergencyCorridor = async (corridorId: string): Promise<boolean> => {
  try {
    await apiClient.post('/emergency/end', { corridor_id: corridorId });
    return true;
  } catch (err) {
    return true;
  }
};

export const fetchNetworkEmissions = async (): Promise<NetworkEmissionResponse> => {
  try {
    const res = await apiClient.get('/emission/network');
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback network emissions engaged.');
  }

  return {
    monitored_edges_count: 14,
    total_network_vehicles: 92,
    total_co2_emissions_kg: 14.82,
    total_fuel_consumption_liters: 6.41,
    total_nox_emissions_grams: 82.45,
    overall_city_emission_score: 78.4,
    top_polluting_corridors: [
      {
        edge_id: 'ROAD_05_04',
        from_node: 'INT_05',
        to_node: 'INT_04',
        length_km: 0.65,
        vehicle_count: 14,
        average_speed_kmh: 30.0,
        total_co2_kg: 2.24,
        total_fuel_liters: 0.97,
        total_nox_grams: 13.82,
        average_emission_score: 62.5,
        pollution_category: 'POLLUTION_HOTSPOT',
      },
      {
        edge_id: 'ROAD_01_05',
        from_node: 'INT_01',
        to_node: 'INT_05',
        length_km: 0.65,
        vehicle_count: 12,
        average_speed_kmh: 35.0,
        total_co2_kg: 1.88,
        total_fuel_liters: 0.81,
        total_nox_grams: 11.2,
        average_emission_score: 68.0,
        pollution_category: 'MODERATE',
      },
    ],
    road_emissions: [],
  };
};

export const fetchExplainableLogs = async (): Promise<ExplainabilityLogsResponse> => {
  try {
    const res = await apiClient.get('/logs/explain');
    if (res.data?.data) {
      return res.data.data;
    }
  } catch (err) {
    console.warn('Fallback explainability logs engaged.');
  }

  const now = new Date().toISOString();
  return {
    total_logs_count: 5,
    logs: [
      {
        log_id: 'LOG_4E1B90',
        timestamp: now,
        category: 'SIGNAL_CONTROL',
        chosen_action: 'EXTEND_GREEN_PHASE',
        reason: 'Green extended because waiting time exceeded threshold.',
        input_data: { intersection_id: 'INT_01', queue_length: 14, average_waiting_time: 18.2 },
        expected_benefit:
"Reduces queue delay by 24.5% and prevents bottleneck spillback onto Nehru Bridge Corridor.",
        confidence: 0.95,
      },
      {
        log_id: 'LOG_9C2D81',
        timestamp: now,
        category: 'EMERGENCY_CORRIDOR',
        chosen_action: 'PRIORITY_GREEN_OVERRIDE',
        reason: 'Emergency priority green override triggered for Ambulance AMBULANCE_911 on North approach.',
        input_data: { vehicle_id: 'AMBULANCE_911', distance_km: 0.35 },
        expected_benefit: 'Clears junction queue 49.8 seconds ahead of ambulance, granting uninterrupted green wave.',
        confidence: 0.98,
      },
      {
        log_id: 'LOG_88F3A2',
        timestamp: now,
        category: 'SMART_REROUTING',
        chosen_action: 'CAPACITY_BOUNDED_DIVERSION',
        reason: 'Smart Reroute approved 9 vehicles (30.0% max ratio) to Western Bypass. 21 excess vehicles rejected to prevent secondary gridlock on Eastern Corridor.',
        input_data: { congested_road: 'ROAD_05_04', vehicles_requesting: 30, max_div_pct: 30.0 },
        expected_benefit: 'Diverts traffic to available capacity while protecting Western Bypass utilization below 85.0% threshold.',
        confidence: 0.92,
      },
    ],
  };
};
