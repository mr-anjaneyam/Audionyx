import asyncio
import queue
import threading

from audionyx.audio.capture import AudioCapture
from audionyx.audio.fft import FFTProcessor
from audionyx.audio.beat_detection import BeatDetector
from audionyx.audio.filters import AudioFilter, NormalizedAudio
from audionyx.ble.client import BLEClient
from audionyx.ble.devices import GenericBLEDevice, LEDDevice
from audionyx.ble.discovery import scan_devices, auto_discover_led
from audionyx.config.settings import Settings
from audionyx.visualizers.base import BaseVisualizer
from audionyx.visualizers.registry import get_visualizer
from audionyx.utils.logger import get_logger, setup_logger
from audionyx.utils.math_utils import apply_silence_gate
from audionyx.utils.timers import PerformanceTimer

logger = get_logger()


class Audionyx:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings()
        self.color_queue: queue.Queue = queue.Queue(maxsize=256)
        self._running = False
        self._audio_timer = PerformanceTimer()

    def run(
        self,
        effect: str | None = None,
        address: str | None = None,
        fps: int | None = None,
        debug: bool = False,
    ) -> None:
        level = "DEBUG" if debug or self.settings.debug else "INFO"
        setup_logger(level=level)

        effect = effect or self.settings.visualizer["mode"]
        fps = fps or self.settings.visualizer["fps"]
        address = address or self.settings.ble.get("address")
        char_uuid = self.settings.ble["char_uuid"]
        auto_connect = self.settings.ble.get("auto_connect", False)

        if not address and auto_connect:
            logger.info("No address specified — auto-scanning for LED devices...")
            discovered = None
            try:
                discovered = asyncio.run(
                    auto_discover_led(timeout=self.settings.ble.get("scan_timeout", 10.0))
                )
            except Exception as e:
                logger.error(f"Auto-scan failed: {e}")
                return
            if discovered:
                address = discovered["address"]
                logger.info(f"Auto-selected [bold]{discovered['name']}[/bold] ({address})")
            else:
                logger.error(
                    "Auto-scan found no LED devices. "
                    "Make sure your LED strip is powered on and in range.\n"
                    "You can also specify a device manually with --address."
                )
                return

        if not address:
            logger.error(
                "No BLE device address configured. "
                "Run [bold]audionyx scan[/bold] to find devices, "
                "or pass --address."
            )
            return

        visualizer = get_visualizer(effect)
        logger.info(f"Visualizer: [bold]{visualizer.name}[/bold] | {visualizer.description}")

        device = GenericBLEDevice(address=address, char_uuid=char_uuid)
        ble_client = BLEClient(device=device, color_queue=self.color_queue, fps=fps)

        self._running = True

        audio_thread = threading.Thread(
            target=self._audio_loop,
            args=(visualizer,),
            daemon=True,
        )
        audio_thread.start()

        try:
            asyncio.run(self._ble_main(ble_client))
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            self._running = False

    def _audio_loop(self, visualizer: BaseVisualizer) -> None:
        capture = AudioCapture(chunk_size=self.settings.audio["chunk_size"])
        fft_proc = FFTProcessor()
        beat_detector = BeatDetector()
        audio_filter = AudioFilter(decay=self.settings.smoothing["decay"])
        threshold = self.settings.visualizer["silence_threshold"]

        try:
            capture.open()
            fft_proc.sample_rate = capture.sample_rate
        except Exception as e:
            logger.error(f"Audio init failed: {e}")
            return

        try:
            while self._running:
                mono = capture.read()
                fft_result = fft_proc.process(mono)
                flux = beat_detector.compute_spectral_flux(fft_result)

                normalized = audio_filter.normalize(
                    energy=fft_result.energy,
                    bass=fft_result.bands.bass,
                    mids=fft_result.bands.mids,
                    treble=fft_result.bands.treble,
                    flux=flux,
                    centroid=fft_result.spectral_centroid,
                )

                r, g, b = visualizer.render(normalized)
                r, g, b = apply_silence_gate(r, g, b, threshold)

                if not self.color_queue.full():
                    self.color_queue.put((r, g, b))

                self._audio_timer.tick()
        except Exception as e:
            logger.error(f"Audio loop error: {e}")
        finally:
            capture.close()

    async def _ble_main(self, ble_client: BLEClient) -> None:
        await ble_client.connect()
        try:
            await ble_client.run()
        finally:
            await ble_client.disconnect()

    @staticmethod
    async def scan(timeout: float = 10.0) -> list[dict]:
        return await scan_devices(timeout=timeout)

    @property
    def audio_fps(self) -> float:
        return self._audio_timer.fps
