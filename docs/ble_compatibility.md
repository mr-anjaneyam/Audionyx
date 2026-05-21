# BLE Compatibility

## Tested Devices

| Brand/Model | Protocol | Status |
|---|---|---|
| Generic ELK-BLEDOM | 0x7E packet | ✅ Fully working |
| CLK-BLEDDM | 0x7E packet | ✅ Fully working |

## Known Compatible Protocols

### 0x7E Packet Format (Most Common)

```
Header: 0x7E
Length: 0x07
Command: 0x05
Sub-command: 0x03
Red: 0x00-0xFF
Green: 0x00-0xFF
Blue: 0x00-0xFF
Speed/Mode: 0x10
Footer: 0xEF
```

Used by: ELK-BLEDOM, CLK-BLE, many generic strips

### Adding Support for New Devices

1. Find your device's BLE protocol using nRF Connect
2. Create a new device class in `audionyx/ble/devices.py`
3. Override `send_color()` with your packet format
4. Submit a PR!

## Troubleshooting

- **Wrong colors**: Some strips use GRB or BRG. Swap channels in your device class.
- **No response**: Verify the characteristic UUID supports Write Without Response.
- **Connection drops**: Ensure no other app is connected to the LED strip.
