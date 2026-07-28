import logging
from typing import List, Tuple
import networkx as nx
from src.graph.network_graph import RoadNetworkGraph

logger = logging.getLogger("routing_service.a_star")


class AStarRouter:
    """
    A* (A-Star) Pathfinding Algorithm with spatial Euclidean heuristic.
    """

    @staticmethod
    def find_route(
        road_network: RoadNetworkGraph,
        source: str,
        target: str,
        weight_attribute: str = "weight_time",
    ) -> Tuple[List[str], float]:
        """
        Executes A* algorithm on NetworkX graph using spatial heuristic.
        Returns (node_path, total_path_cost).
        """
        try:
            path = nx.astar_path(
                road_network.graph,
                source=source,
                target=target,
                heuristic=lambda u, v: road_network.euclidean_heuristic(u, v),
                weight=weight_attribute,
            )
            cost = nx.astar_path_length(
                road_network.graph,
                source=source,
                target=target,
                heuristic=lambda u, v: road_network.euclidean_heuristic(u, v),
                weight=weight_attribute,
            )
            return path, cost
        except nx.NetworkXNoPath:
            logger.error(f"No A* path found between '{source}' and '{target}'.")
            raise ValueError(f"No valid route found between origin '{source}' and destination '{target}'.")
        except nx.NodeNotFound as err:
            logger.error(f"Invalid node specified: {err}")
            raise ValueError(f"Node '{source}' or '{target}' does not exist in road network graph.")
