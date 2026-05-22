import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from audionyx.ble.devices import GenericBLEDevice, LEDDevice
from audionyx.ble.protocol import create_color_packet, create_power_on_packet, create_power_off_packet


class TestProtocol:
    def test_color_packet_format(self):
        packet = create_color_packet(255, 128, 64)
        assert packet[0] == 0x7E
        assert packet[1] == 0x07
        assert packet[2] == 0x05
        assert packet[3] == 0x03
        assert packet[4] == 255
        assert packet[5] == 128
        assert packet[6] == 64
        assert packet[7] == 0x10
        assert packet[8] == 0xEF
        assert len(packet) == 9

    def test_color_packet_clamps_values(self):
        packet = create_color_packet(300, -10, 256)
        assert packet[4] == 300 & 0xFF  # 44
        assert packet[5] == (-10) & 0xFF  # 246
        assert packet[6] == 256 & 0xFF  # 0

    def test_power_on_packet(self):
        packet = create_power_on_packet()
        assert packet[0] == 0x7E
        assert packet[3] == 0x01
        assert len(packet) == 9

    def test_power_off_packet(self):
        packet = create_power_off_packet()
        assert packet[0] == 0x7E
        assert packet[3] == 0x00
        assert len(packet) == 9


class TestGenericBLEDevice:
    @patch("bleak.BleakClient")
    def test_device_creation(self, mock_bleak):
        mock_bleak.return_value.is_connected = False
        device = GenericBLEDevice(
            address="AA:BB:CC:DD:EE:FF",
            char_uuid="0000fff3-0000-1000-8000-00805f9b34fb",
        )
        assert device.name == "Generic BLE LED"
        assert not device.is_connected

    @patch("bleak.BleakClient")
    @pytest.mark.asyncio
    async def test_connect_disconnect(self, mock_bleak_cls):
        mock_client = AsyncMock()
        mock_client.is_connected = True
        mock_bleak_cls.return_value = mock_client

        device = GenericBLEDevice(
            address="AA:BB:CC:DD:EE:FF",
            char_uuid="0000fff3-0000-1000-8000-00805f9b34fb",
        )

        await device.connect()
        assert device.is_connected
        mock_client.connect.assert_awaited_once()

        await device.disconnect()
        mock_client.disconnect.assert_awaited_once()
        mock_client.is_connected = False
        assert not device.is_connected
