# Audionyx Architecture

## Overview

Audionyx uses a **producer-consumer** architecture with two main execution threads:

1. **Audio Thread**: captures system audio, performs FFT analysis, generates RGB values
2. **BLE Async Loop**: consumes RGB values and transmits them to the LED strip via BLE

These communicate through a thread-safe `queue.Queue`.

## Module Structure

```
audionyx/
├── audio/           # Audio capture and DSP pipeline
│   ├── capture.py       # WASAPI loopback audio capture
│   ├── fft.py           # FFT processing and frequency band extraction
│   ├── beat_detection.py # Spectral flux and transient detection
│   └── filters.py       # Normalization, smoothing, adaptive gain
│
├── ble/             # Bluetooth Low Energy communication
│   ├── client.py        # BLE client with send loop
│   ├── discovery.py     # Auto-discovery of BLE LED devices
│   ├── protocol.py      # Packet format definitions
│   └── devices.py       # Device adapter layer (Generic, Govee, ESP32)
│
├── visualizers/     # Pluggable visualization modes
│   ├── base.py          # BaseVisualizer abstract class
│   ├── spectrum.py      # Cinematic spectrum analyzer
│   ├── pulse.py         # Bass-only pulse mode
│   ├── ambient.py       # Vocal/acoustic ambient mode
│   ├── rainbow.py       # Party RGB mode
│   ├── beats.py         # Beat-focused visualizer
│   └── registry.py      # Plugin registry system
│
├── config/          # Configuration management
│   ├── settings.py      # YAML config loader/saver
│   └── defaults.py      # Default configuration values
│
├── utils/           # Shared utilities
│   ├── logger.py        # Rich-powered structured logging
│   ├── timers.py        # FPS and latency tracking
│   └── math_utils.py    # Clamp, lerp, palette, normalization
│
├── main.py          # Audionyx orchestrator class
└── cli.py           # Typer CLI entry point
```

## Data Flow

```
┌─────────────────────────────────────────────────┐
│                  Audio Thread                    │
│                                                  │
│  System Audio → WASAPI Loopback → PCM Buffer    │
│       ↓                                          │
│  FFT (numpy) → Frequency Bands (bass/mid/treble)│
│       ↓                                          │
│  Beat Detection (spectral flux)                  │
│       ↓                                          │
│  Adaptive Normalization (rolling max)            │
│       ↓                                          │
│  Visualizer.render() → (R, G, B)                │
│       ↓                                          │
│  Silence Gate → Queue.put()                      │
└──────────────────────┬──────────────────────────┘
                       │ thread-safe queue
┌──────────────────────▼──────────────────────────┐
│                   BLE Loop                       │
│                                                  │
│  Queue.get() → Color Smoother (lerp)            │
│       ↓                                          │
│  Protocol Packet (0x7E...0xEF)                   │
│       ↓                                          │
│  BLE GATT Write → LED Strip                     │
└─────────────────────────────────────────────────┘
```

## Adding a New Visualizer

1. Create a new file in `audionyx/visualizers/`
2. Subclass `BaseVisualizer`
3. Implement `render(audio: NormalizedAudio) -> tuple[int, int, int]`
4. Register in `registry.py`

## Adding a New Device

1. Subclass `GenericBLEDevice` in `audionyx/ble/devices.py`
2. Override the characteristic UUID and packet format if needed
