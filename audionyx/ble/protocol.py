from dataclasses import dataclass


DEFAULT_CHAR_UUID = "0000fff3-0000-1000-8000-00805f9b34fb"


@dataclass
class Packet:
    data: bytearray


def create_color_packet(r: int, g: int, b: int) -> bytearray:
    return bytearray([
        0x7E, 0x07, 0x05, 0x03,
        int(r) & 0xFF,
        int(g) & 0xFF,
        int(b) & 0xFF,
        0x10, 0xEF,
    ])


def create_power_on_packet() -> bytearray:
    return bytearray([0x7E, 0x04, 0x04, 0x01, 0xFF, 0xFF, 0xFF, 0x00, 0xEF])


def create_power_off_packet() -> bytearray:
    return bytearray([0x7E, 0x04, 0x04, 0x00, 0xFF, 0xFF, 0xFF, 0x00, 0xEF])
