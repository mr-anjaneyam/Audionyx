import asyncio
import queue
import time

from audionyx.ble.devices import LEDDevice
from audionyx.audio.filters import ColorSmoother
from audionyx.utils.logger import get_logger
from audionyx.utils.timers import PerformanceTimer, LatencyTracker

logger = get_logger()

MAX_RECONNECT_ATTEMPTS = 5
RECONNECT_DELAY_S = 2.0


class BLEClient:
    def __init__(
        self,
        device: LEDDevice,
        color_queue: queue.Queue,
        fps: int = 120,
    ):
        self.device = device
        self.color_queue = color_queue
        self.fps = fps
        self._smoother = ColorSmoother()
        self._timer = PerformanceTimer()
        self._latency = LatencyTracker()
        self._running = False

    async def connect(self) -> None:
        logger.info(f"Connecting to [bold]{self.device.name}[/bold]...")
        await self.device.connect()
        logger.info("Connected!")

    async def _reconnect(self) -> bool:
        for attempt in range(1, MAX_RECONNECT_ATTEMPTS + 1):
            logger.warning(f"Connection lost — reconnect attempt {attempt}/{MAX_RECONNECT_ATTEMPTS}...")
            try:
                await self.device.disconnect()
            except Exception:
                pass
            await asyncio.sleep(RECONNECT_DELAY_S)
            try:
                await self.device.connect()
                logger.info("Reconnected!")
                return True
            except Exception as e:
                logger.warning(f"Reconnect failed: {e}")
        logger.error("Could not reconnect after multiple attempts. Stopping.")
        return False

    async def disconnect(self) -> None:
        await self.device.disconnect()
        logger.info("Disconnected from BLE device")

    async def run(self) -> None:
        self._running = True
        interval = 1.0 / self.fps

        while self._running:
            if not self.color_queue.empty():
                r, g, b = self.color_queue.get()
                sr, sg, sb = self._smoother.smooth(r, g, b)

                start = time.perf_counter()
                try:
                    await self.device.send_color(sr, sg, sb)
                except Exception as e:
                    logger.warning(f"BLE write error: {e}")
                    if not self.device.is_connected:
                        if not await self._reconnect():
                            self._running = False
                            break
                        continue
                elapsed = (time.perf_counter() - start) * 1000
                self._latency.record(elapsed)
                self._timer.tick()

            await asyncio.sleep(interval)

    def stop(self) -> None:
        self._running = False

    @property
    def stats(self) -> dict:
        return {
            "fps": round(self._timer.fps, 1),
            "ble_latency_ms": round(self._latency.avg_ms, 1),
            "ble_latency_max_ms": round(self._latency.max_ms, 1),
            "queue_size": self.color_queue.qsize(),
        }
