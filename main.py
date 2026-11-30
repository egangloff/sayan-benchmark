
import time

from rich.live import Live

from monitors.gpu import GPUMonitor
from monitors.cpu import CPUMonitor
from monitors.memory import MemoryMonitor
from dashboard import build_dashboard


def main():
    gpu = GPUMonitor()
    cpu = CPUMonitor()
    memory = MemoryMonitor()

    start_time = time.monotonic()

    try:
        with Live(
            refresh_per_second=4,
            screen=True,
        ) as live:

            while True:
                elapsed = time.monotonic() - start_time

                dashboard = build_dashboard(
                    gpu.get_stats(),
                    cpu.get_stats(),
                    memory.get_stats(),
                    elapsed,
                )

                live.update(dashboard)
                time.sleep(1)

    except KeyboardInterrupt:
        pass

    finally:
        gpu.close()


if __name__ == "__main__":
    main()
