# Changelog

All notable changes to this project will be documented in this file.

## [0.2.0] - 2026-05-21

### Added
- Complete project website (`docs/index.html`) with Apple-inspired design, LED simulator, hardware section, and interactive visualizer modes
- Mobile-responsive layout with hamburger nav, snap-scroll mode buttons, and adaptive typography
- Three theme modes: Dark, Light, Aurora Neon
- Animated hero background, pixel-strip canvas, waveform and LED strip simulation canvases
- Cinematic scroll storytelling section

### Changed
- All sections updated to reflect current year (2026)
- Improved documentation in `docs/` folder

### Added
- Modular project architecture
- 5 visualizer modes: spectrum, pulse, ambient, rainbow, beats
- Plugin-based visualizer registry system
- Auto BLE device discovery
- Device abstraction layer (Generic, Govee, ESP32)
- YAML configuration system with deep-merge
- Typer-based CLI with `run`, `scan`, `effects`, `config`, `benchmark` commands
- Rich-powered structured logging
- Performance monitoring (FPS, latency tracking)
- Adaptive gain normalization with rolling max
- Color smoothing with attack/decay lerping
- Spectral flux beat detection
- Silence gate
- Full test suite with pytest
- CI/CD with GitHub Actions
- Documentation (architecture, setup, BLE compatibility, developer guide)
- Example scripts (basic usage, custom visualizer, BLE discovery)
