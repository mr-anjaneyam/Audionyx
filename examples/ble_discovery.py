"""Example: Scanning for BLE devices and auto-connecting."""

import asyncio
from audionyx.ble.discovery import scan_devices, auto_discover_led


async def main():
    # Scan all nearby BLE devices
    print("Scanning for BLE devices...\n")
    devices = await scan_devices(timeout=10.0)

    for i, device in enumerate(devices, 1):
        led_marker = " [LED]" if device["is_led"] else ""
        print(f"  {i}. {device['name']} ({device['address']}){led_marker}")

    # Or auto-discover the first LED device
    print("\nAuto-discovering LED device...")
    led = await auto_discover_led()

    if led:
        print(f"Found: {led['name']} at {led['address']}")
        print(f"\nRun: audionyx run --address {led['address']}")
    else:
        print("No LED devices found.")


asyncio.run(main())
