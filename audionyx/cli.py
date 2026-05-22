import asyncio
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from audionyx.config.settings import Settings, load_config, save_config
from audionyx.main import Audionyx
from audionyx.utils.logger import setup_logger
from audionyx.visualizers.registry import list_visualizers

app = typer.Typer(
    name="audionyx",
    help="Real-time BLE LED music visualizer",
    add_completion=False,
)
console = Console()


@app.command()
def run(
    effect: str = typer.Option("spectrum", "--effect", "-e", help="Visualizer effect mode"),
    address: Optional[str] = typer.Option(None, "--address", "-a", help="BLE device MAC address"),
    char_uuid: Optional[str] = typer.Option(None, "--uuid", "-u", help="BLE characteristic UUID"),
    fps: int = typer.Option(120, "--fps", "-f", help="Target frames per second"),
    auto: bool = typer.Option(True, "--auto/--no-auto", help="Auto-scan and connect if no address given"),
    debug: bool = typer.Option(False, "--debug", "-d", help="Enable debug logging"),
):
    """Run the music visualizer."""
    setup_logger(level="DEBUG" if debug else "INFO")
    settings = Settings()

    overrides = {}
    if char_uuid:
        overrides["ble"] = {"char_uuid": char_uuid}
    if auto and not address:
        overrides.setdefault("ble", {})["auto_connect"] = True

    if overrides:
        settings.update(overrides)

    nyx = Audionyx(settings=settings)
    nyx.run(effect=effect, address=address, fps=fps, debug=debug)


@app.command()
def scan(
    timeout: float = typer.Option(10.0, "--timeout", "-t", help="Scan timeout in seconds"),
):
    """Scan for nearby BLE LED devices."""
    setup_logger(level="INFO")

    devices = asyncio.run(Audionyx.scan(timeout=timeout))

    if not devices:
        console.print("[yellow]No BLE devices found.[/yellow]")
        return

    table = Table(title="BLE Devices Found")
    table.add_column("#", style="cyan", width=4)
    table.add_column("Name", style="bold")
    table.add_column("Address", style="green")
    table.add_column("RSSI", justify="right")
    table.add_column("LED?", justify="center")

    for i, device in enumerate(devices, 1):
        rssi = str(device["rssi"]) if device["rssi"] else "N/A"
        is_led = "[green]✓[/green]" if device["is_led"] else ""
        table.add_row(str(i), device["name"], device["address"], rssi, is_led)

    console.print(table)

    led_devices = [d for d in devices if d["is_led"]]
    if led_devices:
        console.print(f"\n[bold green]Found {len(led_devices)} potential LED device(s)![/bold green]")
        console.print(
            f"\nTo connect, run:\n  [bold]audionyx run --address {led_devices[0]['address']}[/bold]"
        )


@app.command()
def effects():
    """List available visualizer effects."""
    table = Table(title="Available Effects")
    table.add_column("Name", style="bold cyan")
    table.add_column("Description")

    for viz in list_visualizers():
        table.add_row(viz["name"], viz["description"])

    console.print(table)


@app.command()
def config(
    show: bool = typer.Option(False, "--show", "-s", help="Show current configuration"),
    init: bool = typer.Option(False, "--init", "-i", help="Create default config file"),
    path: Optional[str] = typer.Option(None, "--path", "-p", help="Config file path"),
):
    """Manage Audionyx configuration."""
    if init:
        from audionyx.config.defaults import DEFAULT_CONFIG

        saved_path = save_config(DEFAULT_CONFIG, config_path=path)
        console.print(f"[green]Config file created at:[/green] {saved_path}")
        return

    if show:
        import yaml

        cfg = load_config(config_path=path)
        console.print("[bold]Current Configuration:[/bold]\n")
        console.print(yaml.dump(cfg, default_flow_style=False, sort_keys=False))
        return

    console.print("Use [bold]--show[/bold] to view or [bold]--init[/bold] to create config.")


@app.command()
def benchmark(
    duration: int = typer.Option(10, "--duration", "-d", help="Benchmark duration in seconds"),
):
    """Run audio processing benchmark (no BLE required)."""
    import time

    setup_logger(level="INFO")
    console.print(f"[bold]Running audio benchmark for {duration}s...[/bold]\n")

    from audionyx.audio.capture import AudioCapture
    from audionyx.audio.fft import FFTProcessor
    from audionyx.audio.beat_detection import BeatDetector
    from audionyx.audio.filters import AudioFilter
    from audionyx.utils.timers import PerformanceTimer

    capture = AudioCapture()
    fft_proc = FFTProcessor()
    beat = BeatDetector()
    filt = AudioFilter()
    timer = PerformanceTimer()

    try:
        capture.open()
        fft_proc.sample_rate = capture.sample_rate
    except Exception as e:
        console.print(f"[red]Audio init failed: {e}[/red]")
        return

    frames = 0
    start = time.perf_counter()

    try:
        while time.perf_counter() - start < duration:
            mono = capture.read()
            result = fft_proc.process(mono)
            flux = beat.compute_spectral_flux(result)
            filt.normalize(
                energy=result.energy,
                bass=result.bands.bass,
                mids=result.bands.mids,
                treble=result.bands.treble,
                flux=flux,
                centroid=result.spectral_centroid,
            )
            timer.tick()
            frames += 1
    except KeyboardInterrupt:
        pass
    finally:
        capture.close()

    elapsed = time.perf_counter() - start

    console.print(f"[green]Benchmark Complete[/green]")
    console.print(f"  Frames processed: {frames}")
    console.print(f"  Duration: {elapsed:.1f}s")
    console.print(f"  Average FPS: {timer.fps:.1f}")
    console.print(f"  Avg frame time: {timer.avg_frame_ms:.2f}ms")


def main():
    app()


if __name__ == "__main__":
    main()
