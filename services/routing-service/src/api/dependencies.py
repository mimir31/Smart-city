from src.services.routing_engine import EcoRoutingEngine, routing_engine


def get_routing_engine() -> EcoRoutingEngine:
    """
    Dependency injection provider for EcoRoutingEngine.
    """
    return routing_engine
