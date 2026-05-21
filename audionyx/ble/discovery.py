from bleak import BleakScanner

from audionyx.utils.logger import get_logger

logger = get_logger()

KNOWN_LED_PREFIXES = [
    "ELK-BLEDOM",
    "ELK-BLE",
    "BLED",
    "Triones",
    "LEDBlue",
    "LED",
    "MELK",
    "CLK-BLE",
    "Govee",
    "ihoment",
    "ESP32",
    "QHM",
    "KS03",
]


async def scan_devices(timeout: float = 10.0) -> list[dict]:
    logger.info(f"Scanning for BLE devices ({timeout}s)...")
    devices = await BleakScanner.discover(timeout=timeout)

    results = []
    for device in devices:
        name = device.name or "Unknown"
        results.append({
            "name": name,
            "address": device.address,
            "rssi": device.rssi if hasattr(device, "rssi") else None,
            "is_led": any(name.upper().startswith(p.upper()) for p in KNOWN_LED_PREFIXES),
        })

    results.sort(key=lambda d: (not d["is_led"], d["name"]))
    return results


async def auto_discover_led(timeout: float = 10.0) -> dict | None:
    devices = await scan_devices(timeout)
    led_devices = [d for d in devices if d["is_led"]]
    if led_devices:
        return led_devices[0]
    return None
