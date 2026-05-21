# Contributing to Audionyx

Thanks for your interest in contributing to Audionyx!

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/audionyx.git
   cd audionyx
   ```
3. Create a virtual environment and install dev dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -e ".[dev]"
   ```

## Development Workflow

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes

3. Run tests and linting:
   ```bash
   pytest -v
   black audionyx/ tests/
   ruff check audionyx/ tests/
   isort audionyx/ tests/
   ```

4. Commit and push:
   ```bash
   git commit -m "Add your feature"
   git push origin feature/your-feature-name
   ```

5. Open a Pull Request

## What to Contribute

### High-Impact Contributions

- **New LED device support**: If you figure out the BLE protocol for a specific brand (Govee, Philips Hue BLE, etc.), submit a device adapter!
- **New visualizer modes**: Creative visualization effects are always welcome
- **Platform support**: macOS/Linux audio loopback integration
- **Performance improvements**: Lower latency, better frame rates

### Code Guidelines

- Follow existing code style (black, ruff, isort)
- Add tests for new functionality
- Keep visualizers in separate files
- Use the `BaseVisualizer` and `LEDDevice` abstractions
- Use `get_logger()` instead of `print()`

## Reporting Bugs

Use the GitHub issue templates. Include:
- OS and Python version
- LED strip model
- Debug logs (`audionyx run --debug`)

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).
