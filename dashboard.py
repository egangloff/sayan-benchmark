
from datetime import timedelta

from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.progress_bar import ProgressBar
from rich.text import Text


def metric_row(table, label, value, percent, color="cyan"):
    table.add_row(
        label,
        ProgressBar(
            total=100,
            completed=max(0, min(100, percent)),
            width=30,
            complete_style=color,
            finished_style=color,
            style="grey23",
        ),
        Text(value, style=f"bold {color}"),
    )


def create_table():
    table = Table.grid(padding=(0, 2))
    table.add_column(width=20)
    table.add_column(ratio=1)
    table.add_column(justify="right", width=24)
    return table


def build_dashboard(gpu, cpu, memory, elapsed):
    gpu_table = create_table()

    temperature_color = (
        "green" if gpu["temperature"] < 70
        else "yellow" if gpu["temperature"] < 85
        else "red"
    )

    metric_row(
        gpu_table,
        "GPU utilization",
        f'{gpu["utilization"]:.1f} %',
        gpu["utilization"],
        "green",
    )

    metric_row(
        gpu_table,
        "VRAM usage",
        f'{gpu["memory_used"]:.2f} / {gpu["memory_total"]:.2f} GiB',
        gpu["memory_used"] / gpu["memory_total"] * 100,
        "cyan",
    )

    metric_row(
        gpu_table,
        "Temperature",
        f'{gpu["temperature"]} °C',
        gpu["temperature"],
        temperature_color,
    )

    metric_row(
        gpu_table,
        "Power draw",
        f'{gpu["power"]:.2f} / {gpu["power_limit"]:.0f} W',
        gpu["power"] / gpu["power_limit"] * 100,
        "magenta",
    )

    gpu_table.add_row(
        "GPU clock",
        "",
        f'{gpu["clock"]} MHz',
    )

    system_table = create_table()

    metric_row(
        system_table,
        "CPU utilization",
        f'{cpu["utilization"]:.1f} %',
        cpu["utilization"],
        "green",
    )

    metric_row(
        system_table,
        "System memory",
        f'{memory["used"]:.2f} / {memory["total"]:.2f} GiB',
        memory["utilization"],
        "cyan",
    )

    system_table.add_row(
        "CPU frequency",
        "",
        f'{cpu["frequency"]:.0f} MHz',
    )

    header = Text()
    header.append("SAYAN BENCHMARK\n", style="bold bright_cyan")
    header.append(
        "SAYAN TECHNOLOGY / AI PERFORMANCE LAB",
        style="dim",
    )

    footer = Text(
        f"Elapsed: {timedelta(seconds=int(elapsed))}"
        "  |  Refresh: 1s  |  v0.1.0  |  CTRL+C to exit",
        style="dim",
    )

    return Group(
        Panel(header, border_style="bright_cyan"),
        Panel(
            gpu_table,
            title=gpu["name"],
            title_align="left",
            border_style="cyan",
        ),
        Panel(
            system_table,
            title=(
                f'SYSTEM — {cpu["physical_cores"]} cores'
                f' / {cpu["logical_cores"]} threads'
            ),
            title_align="left",
            border_style="blue",
        ),
        Panel(footer, border_style="grey37"),
    )
