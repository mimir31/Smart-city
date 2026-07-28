from src.traci_client.traci_manager import TraCIManager, traci_manager


def get_traci_manager() -> TraCIManager:
    """
    Dependency provider for TraCIManager singleton.
    """
    return traci_manager
