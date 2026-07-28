export type PageType = 'traffic' | 'routing' | 'signals' | 'emergency' | 'analytics';

export type VehicleClass = 'Car' | 'Truck' | 'Bus' | 'Motorcycle' | 'EV' | 'Emergency Vehicle';

export interface Position {
  x: number;
  y: number;
  latitude: number;
  longitude: number;
}

export interface FusedVehicleTelemetry {
  vehicle_id: string;
  sumo_vehicle_id?: string;
  yolo_detection_id?: string;
  position: Position;
  speed_ms: number;
  speed_kmh: number;
  vehicle_class: VehicleClass;
  road_edge_id: string;
  lane_id: string;
  confidence: number;
  is_emergency: boolean;
  waiting_time_seconds: number;
  last_updated: string;
}

export interface RoadSegmentDensity {
  edge_id: string;
  vehicle_count: number;
  average_speed_kmh: number;
  congestion_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'SEVERE';
  has_emergency_vehicle: boolean;
}

export interface UnifiedTrafficState {
  timestamp: string;
  total_vehicles: number;
  emergency_vehicles_count: number;
  average_network_speed_kmh: number;
  network_congestion_index: number;
  congestion_status: 'SMOOTH' | 'MODERATE' | 'CONGESTED' | 'GRIDLOCK';
  active_road_segments: number;
  road_densities: RoadSegmentDensity[];
  vehicles: FusedVehicleTelemetry[];
}

export interface EdgeMetrics {
  edge_id: string;
  from_node: string;
  to_node: string;
  length_km: number;
  travel_time_seconds: number;
  vehicle_density: number;
  average_speed_kmh: number;
  co2_emission_factor: number;
  fuel_consumption_liters: number;
  nox_emissions_grams: number;
  emission_score: number;
}

export interface RoutePathResult {
  route_type: 'Fastest' | 'Eco' | 'Balanced';
  rank: number;
  algorithm_used: 'Dijkstra' | 'A*';
  path_nodes: string[];
  edge_sequence: string[];
  total_distance_km: number;
  total_travel_time_seconds: number;
  total_travel_time_minutes: number;
  total_co2_emissions_grams: number;
  total_fuel_consumption_liters: number;
  total_nox_emissions_grams: number;
  eco_score: number;
  segment_details: EdgeMetrics[];
}

export interface RouteRecommendationResponse {
  source: string;
  destination: string;
  vehicle_class: VehicleClass;
  recommended_primary_route: string;
  routes: RoutePathResult[];
}

export interface IntersectionSignalStatus {
  intersection_id: string;
  intersection_name: string;
  current_phase: string;
  signal_state_pattern: string;
  green_duration_seconds: number;
  red_duration_seconds: number;
  yellow_duration_seconds: number;
  cycle_length_seconds: number;
  priority_override_active: boolean;
  total_intersection_queue: number;
  average_intersection_delay_seconds: number;
  congestion_reduction_percent: number;
  last_updated: string;
}

export interface SignalNetworkStatusResponse {
  intersections_count: number;
  adaptive_mode_enabled: boolean;
  active_priority_overrides: number;
  intersections: IntersectionSignalStatus[];
}

export interface GreenWaveJunction {
  intersection_id: string;
  name: string;
  sequence_order: number;
  distance_from_vehicle_km: number;
  predicted_arrival_seconds: number;
  predicted_arrival_time: string;
  signal_locked_green: boolean;
  status: string;
}

export interface EmergencyCorridor {
  corridor_id: string;
  vehicle_id: string;
  vehicle_type: string;
  source_node: string;
  destination_node: string;
  status: string;
  fastest_path_nodes: string[];
  total_distance_km: number;
  total_eta_seconds: number;
  total_eta_minutes: number;
  current_vehicle_speed_kmh: number;
  green_wave_junctions: GreenWaveJunction[];
  start_time: string;
}

export interface EmergencyActiveResponse {
  active_corridors_count: number;
  corridors: EmergencyCorridor[];
}

export interface RoadEmissionMetrics {
  edge_id: string;
  from_node: string;
  to_node: string;
  length_km: number;
  vehicle_count: number;
  average_speed_kmh: number;
  total_co2_kg: number;
  total_fuel_liters: number;
  total_nox_grams: number;
  average_emission_score: number;
  pollution_category: string;
}

export interface NetworkEmissionResponse {
  monitored_edges_count: number;
  total_network_vehicles: number;
  total_co2_emissions_kg: number;
  total_fuel_consumption_liters: number;
  total_nox_emissions_grams: number;
  overall_city_emission_score: number;
  top_polluting_corridors: RoadEmissionMetrics[];
  road_emissions: RoadEmissionMetrics[];
}

export interface DecisionLogItem {
  log_id: string;
  timestamp: string;
  category: string;
  chosen_action: string;
  reason: string;
  input_data: Record<string, any>;
  expected_benefit: string;
  confidence: number;
}

export interface ExplainabilityLogsResponse {
  total_logs_count: number;
  category_filter?: string;
  logs: DecisionLogItem[];
}
