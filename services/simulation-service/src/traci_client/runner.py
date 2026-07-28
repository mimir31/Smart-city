import asyncio
import logging
from src.config.settings import get_simulation_settings
from src.traci_client.traci_manager import traci_manager

logger = logging.getLogger("simulation_service.runner")


class SimulationRunner:
    """
    Background worker loop that continuously steps the simulation engine asynchronously.
    """

    def __init__(self) -> None:
        self.settings = get_simulation_settings()
        self._task: asyncio.Task | None = None
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        """
        Starts the background simulation loop task.
        """
        if self._task and not self._task.done():
            logger.warning("Simulation background task is already running.")
            return

        self._stop_event.clear()
        traci_manager.is_running = True
        step_interval = self.settings.SIMULATION_STEP_MS / 1000.0

        logger.info(f"Starting Simulation Stepping Loop (Interval: {step_interval}s)...")
        self._task = asyncio.create_task(self._run_loop(step_interval))

    async def stop(self) -> None:
        """
        Signals the simulation background task to halt gracefully.
        """
        logger.info("Stopping Simulation Stepping Loop...")
        self._stop_event.set()
        traci_manager.is_running = False
        if self._task:
            await asyncio.gather(self._task, return_exceptions=True)
            self._task = None
        logger.info("Simulation Stepping Loop stopped.")

    async def _run_loop(self, step_interval: float) -> None:
        """
        Internal loop stepping the simulation engine while not stopped.
        """
        while not self._stop_event.is_set():
            start_time = asyncio.get_running_loop().time()
            try:
                await traci_manager.step_simulation()
            except Exception as err:
                logger.error(f"Unhandled error in simulation step loop: {err}", exc_info=True)

            elapsed = asyncio.get_running_loop().time() - start_time
            sleep_time = max(0.01, step_interval - elapsed)
            try:
                await asyncio.sleep(sleep_time)
            except asyncio.CancelledError:
                break


# Global singleton runner instance
simulation_runner = SimulationRunner()
