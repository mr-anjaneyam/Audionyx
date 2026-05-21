DEFAULT_CONFIG = {
    "audio": {
        "sample_rate": 44100,
        "chunk_size": 2048,
    },
    "visualizer": {
        "mode": "spectrum",
        "fps": 120,
        "silence_threshold": 10,
    },
    "ble": {
        "auto_connect": True,
        "scan_timeout": 10.0,
        "address": None,
        "char_uuid": "0000fff3-0000-1000-8000-00805f9b34fb",
    },
    "smoothing": {
        "attack_r": 0.30,
        "attack_g": 0.26,
        "attack_b": 0.22,
        "decay": 0.995,
    },
    "debug": False,
}
