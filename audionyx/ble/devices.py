from abc import ABC, abstractmethod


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


class GenericBLEDevice(LEDDevice):
    def __init__(self, address: str, char_uuid: str, device_name: str = "Generic BLE LED"):
        from bleak import BleakClient
        from audionyx.ble.protocol import create_color_packet, create_power_on_packet, create_power_off_packet

        self._address = address
        self._char_uuid = char_uuid
        self._device_name = device_name
        self._client = BleakClient(address)
        self._connected = False
        self._create_color_packet = create_color_packet
        self._create_power_on_packet = create_power_on_packet
        self._create_power_off_packet = create_power_off_packet

    async def connect(self) -> None:
        await self._client.connect()
        self._connected = True

    async def disconnect(self) -> None:
        if self._connected:
            await self._client.disconnect()
            self._connected = False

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
        return self._connected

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
