from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class VehicleClassEnum(str, Enum):
    CAR = "Car"
    TRUCK = "Truck"
    BUS = "Bus"
    MOTORCYCLE = "Motorcycle"
    EV = "EV"
    EMERGENCY_VEHICLE = "Emergency Vehicle"


class RouteRecommendationRequest(BaseModel):
    """
    Payload for POST /route/recommend
    """

    source: str = Field(description="Origin intersection node ID (e.g. 'INT_01')")
    destination: str = Field(description="Destination intersection node ID (e.g. 'INT_04')")
    vehicle_class: VehicleClassEnum = Field(
        default=VehicleClassEnum.CAR,
        description="Target vehicle class (Car, Truck, Bus, Motorcycle, EV, Emergency Vehicle)",
    )


class EdgeMetrics(BaseModel):
    """
    Attributes stored on each graph edge (road segment).
    """

    edge_id: str
    from_node: str
    to_node: str
    length_km: float
    travel_time_seconds: float
    vehicle_density: int = Field(description="Current vehicle count on road edge")
    average_speed_kmh: float
    co2_emission_factor: float = Field(description="Grams CO2 per km for target vehicle class")
    fuel_consumption_liters: float = Field(description="Fuel consumption in liters per km")
    nox_emissions_grams: float = Field(default=0.0, description="Nitrogen Oxides (NOx) emissions in grams")
    emission_score: float = Field(default=85.0, description="Environmental emission rating score (0-100)")


class RoutePathResult(BaseModel):
    """
    Detailed metric summary for a single calculated route.
    """

    route_type: str = Field(description="'Fastest', 'Eco', or 'Balanced'")
    rank: int = Field(description="Recommendation priority rank (1, 2, 3)")
    algorithm_used: str = Field(description="'Dijkstra' or 'A*'")
    path_nodes: List[str] = Field(description="Ordered list of intersection node IDs")
    edge_sequence: List[str] = Field(description="Ordered list of road edge IDs")
    total_distance_km: float
    total_travel_time_seconds: float
    total_travel_time_minutes: float
    total_co2_emissions_grams: float
    total_fuel_consumption_liters: float
    total_nox_emissions_grams: float = Field(default=0.0)
    eco_score: float = Field(description="Green environmental rating score out of 100")
    segment_details: List[EdgeMetrics] = Field(default_factory=list)


class RouteRecommendationResponse(BaseModel):
    """
    Structured response containing ranked routes: Fastest, Eco, and Balanced.
    """

    source: str
    destination: str
    vehicle_class: VehicleClassEnum
    recommended_primary_route: str = Field(description="Name of top recommended route")
    routes: List[RoutePathResult] = Field(description="Ranked list of Fastest, Eco, and Balanced routes")


# ---------------------------------------------------------------------------
# Emission Engine Schemas
# ---------------------------------------------------------------------------

class VehicleEmissionResponse(BaseModel):
    """
    Emission breakdown for an individual vehicle.
    """

    vehicle_id: str = Field(description="Unique vehicle identifier")
    vehicle_class: VehicleClassEnum
    average_speed_kmh: float
    distance_km: float
    traffic_density: int
    co2_emissions_grams: float = Field(description="Total CO2 emissions in grams")
    co2_emissions_kg: float = Field(description="Total CO2 emissions in kilograms")
    fuel_consumption_liters: float = Field(description="Total fuel consumption in liters")
    nox_emissions_grams: float = Field(description="Total NOx emissions in grams")
    emission_score: float = Field(description="Environmental emission score (0.0 to 100.0)")
    environmental_impact_level: str = Field(description="'ULTRA_LOW', 'LOW', 'MODERATE', 'HIGH', 'SEVERE'")


class RoadEmissionMetrics(BaseModel):
    """
    Aggregated emission footprint for a road segment.
    """

    edge_id: str
    from_node: str
    to_node: str
    length_km: float
    vehicle_count: int
    average_speed_kmh: float
    total_co2_kg: float
    total_fuel_liters: float
    total_nox_grams: float
    average_emission_score: float
    pollution_category: str = Field(description="'GREEN_ZONE', 'MODERATE', 'POLLUTION_HOTSPOT'")


class NetworkEmissionResponse(BaseModel):
    """
    City-wide network emission summary payload.
    """

    monitored_edges_count: int
    total_network_vehicles: int
    total_co2_emissions_kg: float
    total_fuel_consumption_liters: float
    total_nox_emissions_grams: float
    overall_city_emission_score: float = Field(description="City-wide green emission score out of 100")
    top_polluting_corridors: List[RoadEmissionMetrics] = Field(default_factory=list)
    road_emissions: List[RoadEmissionMetrics] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Smart Rerouting Engine Schemas
# ---------------------------------------------------------------------------

class RerouteRequest(BaseModel):
    """
    Payload for POST /reroute
    """

    target_congested_edge: str = Field(default="ROAD_05_04", description="Congested road segment ID")
    total_vehicles_requesting_reroute: int = Field(default=30, description="Count of vehicles seeking diversion")
    max_diversion_percentage: float = Field(default=30.0, description="Max allowed traffic diversion ratio % (e.g. 30.0%)")
    max_capacity_threshold_pct: float = Field(default=85.0, description="Max allowed capacity utilization on bypass edges")


class RerouteRecommendationItem(BaseModel):
    """
    Approved vehicle diversion recommendation.
    """

    recommendation_id: str
    bypass_edge_id: str = Field(description="Alternative bypass road edge ID")
    bypass_route_nodes: List[str] = Field(description="Node sequence for bypass route")
    vehicles_diverted_count: int = Field(description="Number of vehicles diverted to this bypass")
    diversion_percentage: float = Field(description="Percentage of total traffic diverted")
    bypass_road_capacity: int = Field(description="Total vehicle capacity of bypass road")
    current_bypass_density: int = Field(description="Current vehicle density on bypass")
    predicted_future_density: int = Field(description="Predicted density after diversion")
    predicted_capacity_utilization_pct: float = Field(description="Predicted % utilization of bypass capacity")
    estimated_time_saved_seconds: float = Field(description="Estimated travel time saved per vehicle")
    reasoning: str = Field(description="Explanation of capacity check and recommendation justification")


class RerouteRejectionItem(BaseModel):
    """
    Rejected vehicle diversion request.
    """

    rejection_id: str
    attempted_bypass_edge_id: str
    rejected_vehicles_count: int
    rejection_reason: str = Field(description="Detailed reason for rejection (e.g. Exceeded max 30% diversion limit)")


class RerouteResponse(BaseModel):
    """
    Response payload for POST /reroute
    """

    congested_edge_id: str
    road_capacity: int = Field(description="Saturation vehicle capacity of congested road")
    current_density: int = Field(description="Current vehicle density on congested road")
    predicted_future_density_without_reroute: int = Field(description="Predicted density in 10 mins without rerouting")
    predicted_future_density_with_reroute: int = Field(description="Predicted density in 10 mins after rerouting")
    max_diversion_percentage_limit: float
    total_vehicles_processed: int
    total_vehicles_diverted: int
    total_vehicles_rejected: int
    diversion_percentage_achieved: float
    recommended_reroutes: List[RerouteRecommendationItem]
    rejected_reroutes: List[RerouteRejectionItem]
    overall_reasoning: str = Field(description="Summary explanation of rerouting optimization decisions")
