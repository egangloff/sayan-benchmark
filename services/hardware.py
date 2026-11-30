
import platform
import socket
from pathlib import Path

import psutil

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Workstation


def get_cpu_name() -> str:
    cpuinfo = Path("/proc/cpuinfo")

    if cpuinfo.exists():
        for line in cpuinfo.read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()

    return platform.processor() or "Unknown CPU"


def get_os_name() -> str:
    try:
        return platform.freedesktop_os_release().get(
            "PRETTY_NAME",
            platform.system(),
        )
    except OSError:
        return platform.system()


def detect_hardware(metrics: dict) -> dict:
    return {
        "name": socket.gethostname(),
        "gpu_name": metrics["gpu"]["name"],
        "gpu_vram": metrics["gpu"]["memory_total"],
        "cpu_name": get_cpu_name(),
        "cpu_cores": psutil.cpu_count(logical=False) or 0,
        "cpu_threads": psutil.cpu_count(logical=True) or 0,
        "ram_total": psutil.virtual_memory().total / (1024 ** 3),
        "os": get_os_name(),
    }


async def get_or_create_workstation(
    db: AsyncSession,
    metrics: dict,
) -> Workstation:

    hardware = detect_hardware(metrics)

    query = select(Workstation).filter_by(**hardware)

    result = await db.execute(query)
    workstation = result.scalars().first()

    if workstation is not None:
        return workstation

    workstation = Workstation(**hardware)

    db.add(workstation)
    await db.flush()

    return workstation
