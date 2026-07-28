import logging
import math
from typing import Dict, List, Tuple
import networkx as nx

from src.algorithms.eco_evaluator import EcoEvaluator
from src.domain.schemas import EdgeMetrics, VehicleClassEnum

logger = logging.getLogger("routing_service.network_graph")


class RoadNetworkGraph:
    """
    Graph representation of the urban road network using NetworkX.
    Nodes: Intersections with spatial (x, y) coordinates
    Edges: Directed road segments storing travel time, density, average speed, CO2 factor, NOx, & fuel draw.
    """

    def __init__(self) -> None:
        self.graph = nx.DiGraph()
        self.node_positions: Dict[str, Tuple[float, float]] = {}

    def build_sample_city_graph(self) -> None:
        """
        Constructs an urban grid road network with multiple alternative routes.
        """
        self.graph.clear()
        self.node_positions.clear()

        # 1. Define Intersections (Nodes) with (X, Y) spatial coordinates in meters
        nodes = {
    "INT_01": (100.0, 100.0),    # Nehru Bridge
    "INT_02": (1000.0, 100.0),   # Iskcon Cross Road
    "INT_03": (100.0, 1000.0),   # Shivranjani Cross Road
    "INT_04": (1000.0, 1000.0),  # SG Highway
    "INT_05": (550.0, 550.0),    # Kalupur Railway Station
    "INT_06": (1500.0, 550.0),   # Sardar Patel Stadium
}

        for node_id, pos in nodes.items():
            self.graph.add_node(node_id, pos=pos, x=pos[0], y=pos[1])
            self.node_positions[node_id] = pos

        # 2. Define Directed Road Segments (Edges)
        raw_edges = [
            ("INT_01", "INT_05", "ROAD_01_05", 0.65, 35.0, 12),
            ("INT_05", "INT_04", "ROAD_05_04", 0.65, 30.0, 14),
            ("INT_01", "INT_03", "ROAD_01_03", 0.90, 55.0, 3),
            ("INT_03", "INT_04", "ROAD_03_04", 0.90, 60.0, 2),
            ("INT_01", "INT_02", "ROAD_01_02", 0.90, 45.0, 6),
            ("INT_02", "INT_04", "ROAD_02_04", 0.90, 40.0, 8),
            ("INT_02", "INT_06", "ROAD_02_06", 0.70, 70.0, 1),
            ("INT_06", "INT_04", "ROAD_06_04", 0.70, 70.0, 2),
            ("INT_05", "INT_01", "ROAD_05_01", 0.65, 35.0, 10),
            ("INT_04", "INT_05", "ROAD_04_05", 0.65, 30.0, 11),
            ("INT_03", "INT_01", "ROAD_03_01", 0.90, 55.0, 4),
            ("INT_04", "INT_03", "ROAD_04_03", 0.90, 60.0, 3),
            ("INT_02", "INT_01", "ROAD_02_01", 0.90, 45.0, 5),
            ("INT_04", "INT_02", "ROAD_04_02", 0.90, 40.0, 7),
        ]

        for u, v, edge_id, length_km, speed_kmh, density in raw_edges:
            travel_time_sec = (length_km / speed_kmh) * 3600.0

            fuel_l, co2_g, nox_g, em_score = EcoEvaluator.calculate_full_emission_profile(
                VehicleClassEnum.CAR, length_km, speed_kmh, density
            )

            self.graph.add_edge(
                u,
                v,
                edge_id=edge_id,
                length_km=length_km,
                travel_time_seconds=travel_time_sec,
                vehicle_density=density,
                average_speed_kmh=speed_kmh,
                co2_emissions_grams=co2_g,
                fuel_consumption_liters=fuel_l,
                nox_emissions_grams=nox_g,
                emission_score=em_score,
            )

        logger.info(f"Built Road Network Graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges.")

    def update_edge_weights_for_vehicle(self, vehicle_class: VehicleClassEnum) -> None:
        """
        Dynamically updates edge weights for a target vehicle class.
        Calculates distinct cost weights for:
        1. 'weight_time' (Fastest route)
        2. 'weight_eco' (Eco route)
        3. 'weight_balanced' (Balanced route)
        """
        for u, v, data in self.graph.edges(data=True):
            length_km = data["length_km"]
            speed_kmh = data["average_speed_kmh"]
            density = data["vehicle_density"]
            travel_time = data["travel_time_seconds"]

            fuel_l, co2_g, nox_g, em_score = EcoEvaluator.calculate_full_emission_profile(
                vehicle_class, length_km, speed_kmh, density
            )

            data["co2_emissions_grams"] = co2_g
            data["fuel_consumption_liters"] = fuel_l
            data["nox_emissions_grams"] = nox_g
            data["emission_score"] = em_score

            # Weight 1: Travel time cost (seconds)
            data["weight_time"] = travel_time

            # Weight 2: Environmental eco cost (CO2 grams + NOx grams * 10 + fuel * 100)
            data["weight_eco"] = co2_g + (nox_g * 10.0) + (fuel_l * 100.0)

            # Weight 3: Balanced multi-objective cost (time + eco)
            data["weight_balanced"] = (travel_time * 0.5) + (co2_g * 0.4) + (nox_g * 2.0)

    def get_edge_metrics(self, u: str, v: str) -> EdgeMetrics:
        """
        Returns EdgeMetrics object for an edge.
        """
        data = self.graph[u][v]
        return EdgeMetrics(
            edge_id=data["edge_id"],
            from_node=u,
            to_node=v,
            length_km=round(data["length_km"], 2),
            travel_time_seconds=round(data["travel_time_seconds"], 1),
            vehicle_density=data["vehicle_density"],
            average_speed_kmh=round(data["average_speed_kmh"], 1),
            co2_emission_factor=round(data["co2_emissions_grams"], 2),
            fuel_consumption_liters=round(data["fuel_consumption_liters"], 4),
            nox_emissions_grams=round(data.get("nox_emissions_grams", 0.0), 3),
            emission_score=round(data.get("emission_score", 85.0), 1),
        )

    def euclidean_heuristic(self, node_u: str, node_v: str) -> float:
        """
        Euclidean distance spatial heuristic function for A* search.
        """
        pos_u = self.node_positions.get(node_u, (0.0, 0.0))
        pos_v = self.node_positions.get(node_v, (0.0, 0.0))
        dist_m = math.sqrt((pos_u[0] - pos_v[0]) ** 2 + (pos_u[1] - pos_v[1]) ** 2)
        return (dist_m / 1000.0 / 60.0) * 3600.0


# Global singleton graph instance
road_graph = RoadNetworkGraph()
