from src.services.signal_engine import AdaptiveSignalEngine, signal_engine


def get_signal_engine() -> AdaptiveSignalEngine:
    """
    Dependency injection provider for AdaptiveSignalEngine.
    """
    return signal_engine
