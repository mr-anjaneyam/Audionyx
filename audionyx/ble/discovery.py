import asyncio
import platform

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


def _scanner_kwargs() -> dict:
    """Return platform-specific BleakScanner kwargs."""
    kwargs: dict = {}
    if platform.system() == "Linux":
        # On Linux/BlueZ, use passive scanning by default for broader compat.
        # Adapter can be overridden via AUDIONYX_BLE_ADAPTER env var (e.g. "hci1").
        import os
        adapter = os.environ.get("AUDIONYX_BLE_ADAPTER")
        if adapter:
            kwargs["adapter"] = adapter
    return kwargs


async def scan_devices(timeout: float = 10.0) -> list[dict]:
    logger.info(f"Scanning for BLE devices ({timeout}s)...")
    scanner_kwargs = _scanner_kwargs()
    try:
        devices = await BleakScanner.discover(timeout=timeout, **scanner_kwargs)
    except Exception as e:
        msg = str(e).lower()
        if platform.system() == "Linux" and ("permission" in msg or "access denied" in msg):
            logger.error(
                "BLE scan permission denied. On Linux, try one of:\n"
                "  1. Add your user to the bluetooth group:\n"
                "       sudo usermod -aG bluetooth $USER  (then log out/in)\n"
                "  2. Run with sudo (not recommended for regular use)\n"
                "  3. Ensure bluetoothd is running:\n"
                "       sudo systemctl start bluetooth"
            )
            return []
        raise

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


async def auto_discover_led(timeout: float = 10.0, retries: int = 2) -> dict | None:
    """Scan for LED devices with automatic retries.

    On Linux/BlueZ the first scan can sometimes miss devices,
    so we retry up to `retries` additional times.
    """
    for attempt in range(1 + retries):
        devices = await scan_devices(timeout)
        led_devices = [d for d in devices if d["is_led"]]
        if led_devices:
            logger.info(
                f"Auto-discovered LED device: [bold]{led_devices[0]['name']}[/bold] "
                f"({led_devices[0]['address']})"
            )
            return led_devices[0]
        if attempt < retries:
            logger.info("No LED devices found, retrying scan...")
            await asyncio.sleep(1)
    return None
