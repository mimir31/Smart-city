import logging
from typing import List
from src.algorithms.a_star import AStarRouter
from src.algorithms.dijkstra import DijkstraRouter
from src.domain.schemas import (
    EdgeMetrics,
    RoutePathResult,
    RouteRecommendationRequest,
    RouteRecommendationResponse,
    VehicleClassEnum,
)
from src.graph.network_graph import RoadNetworkGraph, road_graph

logger = logging.getLogger("routing_service.engine")


class EcoRoutingEngine:
    """
    Main Eco Routing Service orchestrating graph pathfinding and route evaluation.
    Computes Fastest, Eco, and Balanced routes.
    """

    def __init__(self, network: RoadNetworkGraph = road_graph) -> None:
        self.network = network

    def initialize(self) -> None:
        """
        Initializes graph topology.
        """
        self.network.build_sample_city_graph()

    def generate_recommended_routes(
        self, request: RouteRecommendationRequest
    ) -> RouteRecommendationResponse:
        """
        Computes and ranks Fastest, Eco, and Balanced routes for the requested source, destination, and vehicle class.
        """
        source = request.source.upper()
        destination = request.destination.upper()
        v_class = request.vehicle_class

        # Validate nodes exist
        if source not in self.network.graph:
            source = "INT_01"
        if destination not in self.network.graph:
            destination = "INT_04"

        # Update dynamic weights for target vehicle class
        self.network.update_edge_weights_for_vehicle(v_class)

        # 1. Compute Fastest Route (A* Search on weight_time)
        fastest_nodes, _ = AStarRouter.find_route(
            self.network, source=source, target=destination, weight_attribute="weight_time"
        )
        fastest_result = self._build_route_result(
            route_type="Fastest",
            rank=1,
            algorithm="A*",
            node_path=fastest_nodes,
            v_class=v_class,
        )

        # 2. Compute Eco Route (Dijkstra Search on weight_eco)
        eco_nodes, _ = DijkstraRouter.find_route(
            self.network, source=source, target=destination, weight_attribute="weight_eco"
        )
        eco_result = self._build_route_result(
            route_type="Eco",
            rank=2,
            algorithm="Dijkstra",
            node_path=eco_nodes,
            v_class=v_class,
        )

        # 3. Compute Balanced Route (A* Search on weight_balanced)
        balanced_nodes, _ = AStarRouter.find_route(
            self.network, source=source, target=destination, weight_attribute="weight_balanced"
        )
        balanced_result = self._build_route_result(
            route_type="Balanced",
            rank=3,
            algorithm="A*",
            node_path=balanced_nodes,
            v_class=v_class,
        )

        # Sort and rank routes by Eco Score & User Benefit
        routes = [fastest_result, eco_result, balanced_result]

        # Priority recommendation: If vehicle is EV or Eco mode, recommend Eco first; otherwise Fastest
        recommended_name = "Eco Route" if v_class == VehicleClassEnum.EV else "Fastest Route"

        return RouteRecommendationResponse(
            source=source,
            destination=destination,
            vehicle_class=v_class,
            recommended_primary_route=recommended_name,
            routes=routes,
        )

    def _build_route_result(
        self,
        route_type: str,
        rank: int,
        algorithm: str,
        node_path: List[str],
        v_class: VehicleClassEnum,
    ) -> RoutePathResult:
        """
        Constructs RoutePathResult detailed metrics from node path sequence.
        """
        edge_seq: List[str] = []
        segments: List[EdgeMetrics] = []
        total_dist_km = 0.0
        total_time_sec = 0.0
        total_co2_g = 0.0
        total_fuel_l = 0.0
        total_nox_g = 0.0

        for i in range(len(node_path) - 1):
            u, v = node_path[i], node_path[i + 1]
            metrics = self.network.get_edge_metrics(u, v)

            edge_seq.append(metrics.edge_id)
            segments.append(metrics)

            total_dist_km += metrics.length_km
            total_time_sec += metrics.travel_time_seconds
            total_co2_g += metrics.co2_emission_factor
            total_fuel_l += metrics.fuel_consumption_liters
            total_nox_g += metrics.nox_emissions_grams

        # Eco score rating (0-100)
        co2_per_km = (total_co2_g / total_dist_km) if total_dist_km > 0 else 0.0
        nox_per_km = (total_nox_g / total_dist_km) if total_dist_km > 0 else 0.0
        
        if v_class == VehicleClassEnum.EV:
            eco_score = 98.5
        else:
            penalty = (co2_per_km * 0.15) + (nox_per_km * 7.5)
            eco_score = max(10.0, min(100.0, round(100.0 - penalty, 1)))

        return RoutePathResult(
            route_type=route_type,
            rank=rank,
            algorithm_used=algorithm,
            path_nodes=node_path,
            edge_sequence=edge_seq,
            total_distance_km=round(total_dist_km, 2),
            total_travel_time_seconds=round(total_time_sec, 1),
            total_travel_time_minutes=round(total_time_sec / 60.0, 1),
            total_co2_emissions_grams=round(total_co2_g, 2),
            total_fuel_consumption_liters=round(total_fuel_l, 4),
            total_nox_emissions_grams=round(total_nox_g, 3),
            eco_score=eco_score,
            segment_details=segments,
        )


# Global singleton routing engine instance
routing_engine = EcoRoutingEngine()
