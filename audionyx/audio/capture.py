import numpy as np
import pyaudiowpatch as pyaudio

from audionyx.utils.logger import get_logger

logger = get_logger()

DEFAULT_CHUNK = 2048


class AudioCapture:
    def __init__(self, chunk_size: int = DEFAULT_CHUNK):
        self.chunk_size = chunk_size
        self._pyaudio: pyaudio.PyAudio | None = None
        self._stream = None
        self._sample_rate: int = 48000

    def open(self) -> None:
        self._pyaudio = pyaudio.PyAudio()
        loopback = self._find_loopback_device()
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

    def _find_loopback_device(self) -> dict | None:
        try:
            default_speaker = self._pyaudio.get_default_output_device_info()
        except Exception:
            return None

        for device in self._pyaudio.get_loopback_device_info_generator():
            if default_speaker["name"] in device["name"]:
                return device
        return None
