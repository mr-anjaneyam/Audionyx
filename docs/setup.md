# Setup Guide

## Prerequisites

- **OS:** Windows 10/11 (macOS/Linux with alternate loopback routing)
- **Hardware:** PC with Bluetooth adapter + BLE RGB LED strip
- **Python:** 3.10 or higher

## Installation

### From Source

```bash
git clone https://github.com/mr-anjaneyam/audionyx.git
cd audionyx
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -e ".[dev]"
```

### From pip (future)

```bash
pip install audionyx
```

## Finding Your LED Strip's BLE Address

### Option 1: Use Audionyx Scanner

```bash
audionyx scan
```

### Option 2: Smartphone BLE Scanner

1. Download **nRF Connect** or **BLE Scanner** on your phone
2. Turn on LED strip, scan for devices
3. Look for names like `ELK-BLEDOM`, `Triones`, `BLED`, `CLK-BLE`
4. Copy the MAC address (e.g., `BE:27:F7:00:2C:C6`)
5. Connect and find the Write characteristic UUID

## Configuration

### Quick Start

```bash
audionyx run --address BE:27:F7:00:2C:C6 --effect spectrum
```

### Config File

Create `audionyx.yaml`:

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

debug: false
```

Or generate defaults:

```bash
audionyx config --init
```
