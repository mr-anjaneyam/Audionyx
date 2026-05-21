# Troubleshooting

## Common Issues

### "Could not find default audio loopback device"

**Cause:** No active audio output detected.

**Fix:**
- Ensure speakers or headphones are connected
- Check system volume is not muted
- Verify Windows audio service is running

### BLE Connection Fails

**Cause:** Bluetooth not available or device already paired elsewhere.

**Fix:**
- Turn on PC Bluetooth
- Power cycle the LED strip
- Disconnect from any phone apps (nRF Connect, manufacturer app)
- Try `audionyx scan` to verify the device is visible

### Wrong Colors

**Cause:** LED strip uses GRB or BRG channel order instead of RGB.

**Fix:** Create a custom device class that swaps the channels:

```python
from audionyx.ble.devices import GenericBLEDevice
from audionyx.ble.protocol import create_color_packet

class GRBDevice(GenericBLEDevice):
    async def send_color(self, r: int, g: int, b: int) -> None:
        # Swap R and G for GRB strips
        packet = create_color_packet(g, r, b)
        await self._client.write_gatt_char(self._char_uuid, packet, response=False)
```

### LEDs Flicker or Flash

**Fix:**
- Lower the FPS: `audionyx run --fps 60`
- Increase smoothing in config:
  ```yaml
  smoothing:
    attack_r: 0.15
    attack_g: 0.13
    attack_b: 0.11
  ```

### No Reaction to Music

**Possible causes:**
- Audio is playing through a different output device
- Volume is too low for detection
- Wrong visualizer mode for the genre

**Fix:**
- Run `audionyx benchmark` to verify audio capture is working
- Try different effects: `audionyx effects`
