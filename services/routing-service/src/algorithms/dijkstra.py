import logging
from typing import List, Tuple
import networkx as nx
from src.graph.network_graph import RoadNetworkGraph

logger = logging.getLogger("routing_service.dijkstra")


class DijkstraRouter:
    """
    Dijkstra Shortest Path Search Engine.
    Calculates exact optimal routes across single or multi-objective cost weight parameters.
    """

    @staticmethod
    def find_route(
        road_network: RoadNetworkGraph,
        source: str,
        target: str,
        weight_attribute: str = "weight_time",
    ) -> Tuple[List[str], float]:
        """
        Executes Dijkstra algorithm on NetworkX graph for given weight attribute.
        Returns (node_path, total_path_cost).
        """
        try:
            path = nx.dijkstra_path(
                road_network.graph,
                source=source,
                target=target,
                weight=weight_attribute,
            )
            cost = nx.dijkstra_path_length(
                road_network.graph,
                source=source,
                target=target,
                weight=weight_attribute,
            )
            return path, cost
        except nx.NetworkXNoPath:
            logger.error(f"No Dijkstra path found between '{source}' and '{target}'.")
            raise ValueError(f"No valid route found between origin '{source}' and destination '{target}'.")
        except nx.NodeNotFound as err:
            logger.error(f"Invalid node specified: {err}")
            raise ValueError(f"Node '{source}' or '{target}' does not exist in road network graph.")
