import platform
import numpy as np

from audionyx.utils.logger import get_logger

logger = get_logger()

DEFAULT_CHUNK = 2048
_IS_LINUX = platform.system() == "Linux"


class AudioCapture:
    def __init__(self, chunk_size: int = DEFAULT_CHUNK):
        self.chunk_size = chunk_size
        self._pyaudio = None
        self._stream = None
        self._sample_rate: int = 48000

    def open(self) -> None:
        if _IS_LINUX:
            self._open_linux()
        else:
            self._open_windows()

    def _open_windows(self) -> None:
        import pyaudiowpatch as pyaudio

        self._pa_module = pyaudio
        self._pyaudio = pyaudio.PyAudio()
        loopback = self._find_loopback_device_windows()
        if loopback is None:
            raise RuntimeError(
                "Could not find default audio loopback device. "
                "Ensure an audio output (speakers/headphones) is active."
            )

        self._sample_rate = int(loopback["defaultSampleRate"])
        logger.info(f"Listening to: [bold]{loopback['name']}[/bold]")

        self._stream = self._pyaudio.open(
            format=pyaudio.paInt16,
            channels=2,
            rate=self._sample_rate,
            input=True,
            input_device_index=loopback["index"],
            frames_per_buffer=self.chunk_size,
        )

    def _open_linux(self) -> None:
        import pyaudio

        self._pa_module = pyaudio
        self._pyaudio = pyaudio.PyAudio()
        monitor = self._find_monitor_device_linux()
        if monitor is None:
            raise RuntimeError(
                "Could not find a PulseAudio/PipeWire monitor device. "
                "Ensure an audio output is active and PulseAudio or PipeWire is running.\n"
                "You may need to load the monitor module:\n"
                "  pactl load-module module-loopback"
            )

        self._sample_rate = int(monitor["defaultSampleRate"])
        logger.info(f"Listening to: [bold]{monitor['name']}[/bold]")

        self._stream = self._pyaudio.open(
            format=pyaudio.paInt16,
            channels=2,
            rate=self._sample_rate,
            input=True,
            input_device_index=monitor["index"],
            frames_per_buffer=self.chunk_size,
        )

    def read(self) -> np.ndarray:
        if self._stream is None:
            raise RuntimeError("Audio stream not opened. Call open() first.")
        raw = np.frombuffer(
            self._stream.read(self.chunk_size, exception_on_overflow=False),
            dtype=np.int16,
        )
        # Stereo to mono (take left channel)
        return raw[::2]

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    def close(self) -> None:
        if self._stream is not None:
            self._stream.stop_stream()
            self._stream.close()
            self._stream = None
        if self._pyaudio is not None:
            self._pyaudio.terminate()
            self._pyaudio = None

    def _find_loopback_device_windows(self) -> dict | None:
        try:
            default_speaker = self._pyaudio.get_default_output_device_info()
        except Exception:
            return None

        for device in self._pyaudio.get_loopback_device_info_generator():
            if default_speaker["name"] in device["name"]:
                return device
        return None

    def _find_monitor_device_linux(self) -> dict | None:
        info = self._pyaudio.get_host_api_info_by_index(0)
        device_count = info.get("deviceCount", 0)

        monitor_device = None
        for i in range(device_count):
            dev = self._pyaudio.get_device_info_by_index(i)
            if dev.get("maxInputChannels", 0) < 2:
                continue
            name = dev.get("name", "").lower()
            # PulseAudio/PipeWire monitor sources contain "monitor" in the name
            if "monitor" in name:
                monitor_device = dev
                break

        # Fallback: try the default input device (may be a monitor on some setups)
        if monitor_device is None:
            try:
                default_input = self._pyaudio.get_default_input_device_info()
                if default_input.get("maxInputChannels", 0) >= 2:
                    monitor_device = default_input
            except Exception:
                pass

        return monitor_device
