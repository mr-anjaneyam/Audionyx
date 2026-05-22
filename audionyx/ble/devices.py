from abc import ABC, abstractmethod
import os
import platform


class LEDDevice(ABC):
    @abstractmethod
    async def connect(self) -> None:
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        ...

    @abstractmethod
    async def send_color(self, r: int, g: int, b: int) -> None:
        ...

    @abstractmethod
    async def power_on(self) -> None:
        ...

    @abstractmethod
    async def power_off(self) -> None:
        ...

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        ...


def _bleak_client_kwargs() -> dict:
    """Platform-specific kwargs for BleakClient."""
    kwargs: dict = {}
    if platform.system() == "Linux":
        adapter = os.environ.get("AUDIONYX_BLE_ADAPTER")
        if adapter:
            kwargs["adapter"] = adapter
    return kwargs


class GenericBLEDevice(LEDDevice):
    def __init__(self, address: str, char_uuid: str, device_name: str = "Generic BLE LED"):
        from bleak import BleakClient
        from audionyx.ble.protocol import create_color_packet, create_power_on_packet, create_power_off_packet

        self._address = address
        self._char_uuid = char_uuid
        self._device_name = device_name
        self._client = BleakClient(address, **_bleak_client_kwargs())
        self._create_color_packet = create_color_packet
        self._create_power_on_packet = create_power_on_packet
        self._create_power_off_packet = create_power_off_packet

    async def connect(self) -> None:
        try:
            await self._client.connect()
        except Exception as e:
            msg = str(e).lower()
            if platform.system() == "Linux" and ("permission" in msg or "access denied" in msg):
                raise RuntimeError(
                    "BLE permission denied. On Linux, try one of:\n"
                    "  1. Add your user to the bluetooth group:  sudo usermod -aG bluetooth $USER\n"
                    "  2. Run with sudo (not recommended for regular use)\n"
                    "  3. Grant capabilities:  sudo setcap cap_net_admin,cap_net_raw+ep $(which python3)"
                ) from e
            raise

    async def disconnect(self) -> None:
        if self.is_connected:
            await self._client.disconnect()

    async def send_color(self, r: int, g: int, b: int) -> None:
        packet = self._create_color_packet(r, g, b)
        await self._client.write_gatt_char(self._char_uuid, packet, response=False)

    async def power_on(self) -> None:
        packet = self._create_power_on_packet()
        await self._client.write_gatt_char(self._char_uuid, packet, response=False)

    async def power_off(self) -> None:
        packet = self._create_power_off_packet()
        await self._client.write_gatt_char(self._char_uuid, packet, response=False)

    @property
    def is_connected(self) -> bool:
        return self._client.is_connected

    @property
    def name(self) -> str:
        return self._device_name


class GoveeDevice(GenericBLEDevice):
    def __init__(self, address: str):
        super().__init__(
            address=address,
            char_uuid="00010203-0405-0607-0809-0a0b0c0d2b11",
            device_name="Govee LED",
        )


class ESP32Device(GenericBLEDevice):
    def __init__(self, address: str, char_uuid: str = "beb5483e-36e1-4688-b7f5-ea07361b26a8"):
        super().__init__(
            address=address,
            char_uuid=char_uuid,
            device_name="ESP32 RGB",
        )
