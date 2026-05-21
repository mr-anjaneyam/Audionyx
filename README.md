<div align="center">

# 🎵 Audionyx

**Real-Time BLE Music Visualizer for Analog RGB LED Strips**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/mr-anjaneyam/audionyx/actions/workflows/ci.yml/badge.svg)](https://github.com/mr-anjaneyam/audionyx/actions)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

Audionyx is a modular, real-time Python music visualizer that synchronizes your PC's audio output with Bluetooth Low Energy (BLE) **analog** RGB LED strips. Zero latency, fully wireless.

**[🌐 Website](https://mr-anjaneyam.github.io/audionyx)** · [Features](#-features) · [Hardware](#-hardware) · [Install](#%EF%B8%8F-installation) · [Quick Start](#-quick-start) · [CLI](#-cli-reference) · [Architecture](#%EF%B8%8F-architecture) · [Contributing](#-contributing)

</div>

---

## 💡 Why Audionyx?

The built-in mobile apps for cheap BLE LED strips are terrible. Their "music sync" uses a phone microphone, suffers from awful latency, and barely reacts to the beat.

<div align="center">
  <img src="assets/generic%20app%20screenshot.jpg" width="280" alt="Generic LED app screenshot" />
  <br/>
  <em>The kind of terrible app Audionyx replaces</em>
</div>

<br/>

**Audionyx** bypasses all of that. It reads your PC's internal audio loopback directly, runs real-time FFT analysis, and sends custom BLE commands to your LED strip, giving you dead-accurate, zero-latency visualization for any audio on your computer.

---

## 🔌 Hardware

### Analog vs Digital LED Strips

Audionyx is built for **analog (non-addressable) RGB LED strips**. These are the cheap, common strips that come with a small BLE controller box. It is important to understand the difference:

<div align="center">
  <img src="assets/analog%20vs%20digital%20strip.webp" width="600" alt="Analog vs Digital LED strip comparison" />
</div>

<br/>

| Feature | Analog Strip (Audionyx) | Digital Strip (WS2812B, etc.) |
|---------|------------------------|-------------------------------|
| **Terminals** | 4 pins: **+5V, R, G, B** | 3 pins: +5V, GND, Data |
| **Control** | Entire strip = one color | Each LED individually addressable |
| **Controller** | BLE controller box (ELK-BLEDOM, etc.) | Microcontroller (Arduino, ESP32) |
| **Protocol** | BLE GATT writes (0x7E packet) | WS2812B signal protocol |
| **Price** | Very cheap (~$5-10) | More expensive (~$15-30) |
| **Use Case** | Room ambient lighting | Complex patterns, pixel art |

### Required Hardware

<div align="center">
  <table>
    <tr>
      <td align="center" width="50%">
        <img src="assets/Strip%20showing%204%20terminals%20+V%20R%20G%20B.jpg" width="300" alt="4-terminal analog strip (+V, R, G, B)" /><br/>
        <em>Analog strip with 4 terminals: +V, R, G, B</em>
      </td>
      <td align="center" width="50%">
        <img src="assets/5V%20controller%20board%20with%20usb.jpg" width="300" alt="5V BLE controller board" /><br/>
        <em>5V BLE controller board (USB powered)</em>
      </td>
    </tr>
  </table>
</div>

The controller receives BLE commands from your PC and modulates the R, G, B voltage lines to set the strip color. The entire strip lights up as one uniform color, which changes in real-time with your music.

<div align="center">
  <img src="assets/LED%20Strip%20glowing%20green.jpg" width="500" alt="LED strip glowing green" /><br/>
  <em>Strip in action, glowing a solid color driven by Audionyx</em>
</div>

---

## ✨ Features

- **Zero-Latency Audio Capture** / Hooks into Windows WASAPI loopback via `pyaudiowpatch`
- **Advanced DSP Pipeline** / FFT, spectral flux, adaptive normalization, rolling averages
- **5 Visualizer Modes** / Spectrum, Pulse, Ambient, Rainbow, Beats
- **Plugin Architecture** / Create and register custom visualizers in minutes
- **Auto BLE Discovery** / Scans and identifies compatible LED devices
- **Device Abstraction** / Adapters for Generic BLE, Govee, ESP32
- **YAML Configuration** / Centralized config with defaults and runtime overrides
- **Professional CLI** / `run`, `scan`, `effects`, `config`, `benchmark` commands
- **Performance Monitoring** / FPS tracking, BLE latency measurement
- **Structured Logging** / Rich-powered colored console output
- **Installable Package** / `pip install` with CLI entry point

### 🎨 Visualizer Modes

| Mode | Description | Best For |
|------|-------------|----------|
| **Spectrum** | Cinematic analyzer with mood palette | All genres |
| **Pulse** | Deep bass pulses, warm red tones | EDM, Trap, Hip-Hop |
| **Beats** | Sharp beat differentiation | High-energy tracks |
| **Ambient** | Smooth vocal/acoustic colors | Vocals, Acoustic, Lo-fi |
| **Rainbow** | Hyper-colorful RGB transitions | Party mode |

---

## ⚙️ Installation

### Prerequisites

- **OS:** Windows 10/11
- **Hardware:** PC with Bluetooth adapter + analog BLE RGB LED strip (4-terminal)
- **Python:** 3.10+

### Install from Source

```bash
git clone https://github.com/mr-anjaneyam/audionyx.git
cd audionyx
python -m venv venv
venv\Scripts\activate
pip install -e ".[dev]"
```

### Install from pip (future)

```bash
pip install audionyx
```

---

## 🚀 Quick Start

### 1. Find your LED strip

```bash
audionyx scan
```

```
┌─────────────────────────────────────────────────┐
│               BLE Devices Found                  │
├────┬──────────────┬───────────────────┬──────┬───┤
│ #  │ Name         │ Address           │ RSSI │LED│
├────┼──────────────┼───────────────────┼──────┼───┤
│ 1  │ ELK-BLEDOM   │ BE:27:F7:00:2C:C6│  -45 │ ✓ │
│ 2  │ iPhone       │ AA:BB:CC:DD:EE:FF│  -72 │   │
└────┴──────────────┴───────────────────┴──────┴───┘

Found 1 potential LED device(s)!
To connect, run:
  audionyx run --address BE:27:F7:00:2C:C6
```

### 2. Run the visualizer

```bash
audionyx run --address BE:27:F7:00:2C:C6 --effect spectrum
```

### 3. Play music and watch your room light up!

---

## 📋 CLI Reference

```bash
audionyx run      --effect spectrum --address XX:XX:XX --fps 120 --debug
audionyx scan     --timeout 10
audionyx effects
audionyx config   --show | --init
audionyx benchmark --duration 10
```

| Command | Description |
|---------|-------------|
| `run` | Start the visualizer |
| `scan` | Discover BLE LED devices |
| `effects` | List available visualizer modes |
| `config` | Show or create configuration |
| `benchmark` | Audio processing performance test |

### Run Options

| Flag | Default | Description |
|------|---------|-------------|
| `--effect, -e` | `spectrum` | Visualizer mode |
| `--address, -a` | (config) | BLE device MAC address |
| `--uuid, -u` | (auto) | BLE characteristic UUID |
| `--fps, -f` | `120` | Target frame rate |
| `--debug, -d` | `false` | Enable debug logging |

---

## 🏗️ Architecture

```
audionyx/
├── audio/           # Audio capture & DSP pipeline
│   ├── capture.py       # WASAPI loopback capture
│   ├── fft.py           # FFT & frequency bands
│   ├── beat_detection.py # Spectral flux & transients
│   └── filters.py       # Normalization & smoothing
│
├── ble/             # Bluetooth Low Energy
│   ├── client.py        # BLE send loop
│   ├── discovery.py     # Auto device scanning
│   ├── protocol.py      # Packet formats
│   └── devices.py       # Device adapters
│
├── visualizers/     # Pluggable effects
│   ├── spectrum.py, pulse.py, ambient.py, rainbow.py, beats.py
│   ├── base.py          # Abstract base class
│   └── registry.py      # Plugin registry
│
├── config/          # YAML configuration
├── utils/           # Logger, timers, math
├── main.py          # Orchestrator
└── cli.py           # Typer CLI
```

### Data Flow

```
System Audio -> WASAPI Loopback -> FFT -> Frequency Bands
    -> Beat Detection -> Normalization -> Visualizer -> (R,G,B)
    -> [Queue] -> Color Smoothing -> BLE Packet -> LED Strip
```

The BLE controller receives a 9-byte packet `[0x7E, 0x07, 0x05, 0x03, R, G, B, 0x10, 0xEF]` and modulates the analog voltage on the R, G, B output lines accordingly. The entire strip changes color uniformly since there is no per-LED addressing.

See [docs/architecture.md](docs/architecture.md) for detailed documentation.

---

## 🔧 Configuration

Create `audionyx.yaml` or run `audionyx config --init`:

```yaml
audio:
  sample_rate: 44100
  chunk_size: 2048

visualizer:
  mode: spectrum
  fps: 120
  silence_threshold: 10

ble:
  auto_connect: true
  address: "BE:27:F7:00:2C:C6"
  char_uuid: "0000fff3-0000-1000-8000-00805f9b34fb"

smoothing:
  attack_r: 0.30
  attack_g: 0.26
  attack_b: 0.22

debug: false
```

---

## 🧩 Extensibility

### Custom Visualizer

```python
from audionyx.visualizers.base import BaseVisualizer
from audionyx.visualizers.registry import register_visualizer
from audionyx.audio.filters import NormalizedAudio
from audionyx.utils.math_utils import clamp

class FireVisualizer(BaseVisualizer):
    name = "fire"
    description = "Bass-driven fire effect"

    def render(self, audio: NormalizedAudio) -> tuple[int, int, int]:
        intensity = min(1.0, audio.bass ** 1.3 * 1.5)
        return (clamp(255 * intensity), clamp(80 * intensity), clamp(10 * intensity))

register_visualizer("fire", FireVisualizer)
```

### Custom Device Adapter

```python
from audionyx.ble.devices import GenericBLEDevice

class MyStrip(GenericBLEDevice):
    def __init__(self, address: str):
        super().__init__(address, char_uuid="your-uuid", device_name="My Strip")
```

---

## 🧪 Testing

```bash
pytest                       # Run all tests
pytest -v                    # Verbose output
pytest tests/test_audio.py   # Specific module
```

---

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

**High-impact contributions:**
- BLE protocols for new LED strip brands (Govee, Philips, etc.)
- New visualizer effects
- macOS/Linux audio loopback support
- Performance optimizations

---

## 📄 License

MIT License. See [LICENSE](LICENSE).

---

## 🗺️ Roadmap

- [x] Modular architecture
- [x] Plugin visualizer system
- [x] Auto BLE discovery
- [x] YAML configuration
- [x] CLI with Typer
- [x] Test suite & CI
- [ ] GUI (PyQt6 / DearPyGUI)
- [ ] Real-time performance dashboard (Rich Live)
- [ ] macOS/Linux support
- [ ] Govee native protocol support
- [ ] WebSocket streaming mode
- [ ] Multi-strip synchronization

---

<div align="center">

*Built with ❤️ by [mr-anjaneyam](https://github.com/mr-anjaneyam)*

</div>
