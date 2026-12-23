
import asyncio
import time

from datetime import datetime, timezone

from sqlalchemy import select, update

from database.connection import AsyncSessionLocal
from database.models import (
    Benchmark,
    BenchmarkSample,
    BenchmarkResult,
)
from typing import Literal


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class BenchmarkRecorder:

    def __init__(self):
        self.active_id: str | None = None
        self.started_monotonic: float | None = None
        self.lock = asyncio.Lock()

    @property
    def is_recording(self) -> bool:
        return self.active_id is not None

    @property
    def elapsed(self) -> float:
        if self.started_monotonic is None:
            return 0.0

        return time.monotonic() - self.started_monotonic

    async def recover(self):
        async with self.lock:
            async with AsyncSessionLocal() as db:
                await db.execute(
                    update(Benchmark)
                    .where(Benchmark.status == "running")
                    .values(
                        status="interrupted",
                        finished_at=utc_now(),
                    )
                )

                await db.commit()

    async def start(self, benchmark_id: str):
        async with self.lock:

            if self.is_recording:
                raise ValueError(
                    "A benchmark is already running"
                )

            async with AsyncSessionLocal() as db:

                benchmark = await db.get(
                    Benchmark,
                    benchmark_id,
                )

                if benchmark is None:
                    raise LookupError("Benchmark not found")

                if benchmark.status != "pending":
                    raise ValueError(
                        "Only pending benchmarks can be started"
                    )

                benchmark.status = "running"
                benchmark.started_at = utc_now()

                await db.commit()

                self.active_id = benchmark_id
                self.started_monotonic = time.monotonic()

                return benchmark

    async def record(
        self,
        metrics: dict,
        sampled_monotonic: float,
    ):
        async with self.lock:

            if not self.is_recording:
                return

            if sampled_monotonic < self.started_monotonic:
                return

            elapsed = (
                sampled_monotonic - self.started_monotonic
            )

            gpu = metrics["gpu"]
            cpu = metrics["cpu"]
            memory = metrics["memory"]

            sample = BenchmarkSample(
                benchmark_id=self.active_id,
                timestamp=metrics["timestamp"],
                elapsed=elapsed,

                gpu_utilization=gpu["utilization"],
                gpu_temperature=gpu["temperature"],
                gpu_clock=gpu["clock"],
                gpu_power=gpu["power"],
                gpu_power_limit=gpu["power_limit"],

                vram_used=gpu["memory_used"],

                cpu_utilization=cpu["utilization"],
                cpu_frequency=cpu["frequency"],

                ram_used=memory["used"],
            )

            async with AsyncSessionLocal() as db:
                db.add(sample)
                await db.commit()

    
    async def stop(
        self,
        benchmark_id: str,
        status: Literal[
            "completed",
            "failed",
            "interrupted",
        ] = "completed",
    ):
        async with self.lock:

            if self.active_id != benchmark_id:
                raise ValueError(
                    "This benchmark is not running"
                )

            duration = self.elapsed

            async with AsyncSessionLocal() as db:

                benchmark = await db.get(
                    Benchmark,
                    benchmark_id,
                )

                if benchmark is None:
                    raise LookupError("Benchmark not found")

                query = (
                    select(BenchmarkSample)
                    .where(
                        BenchmarkSample.benchmark_id
                        == benchmark_id
                    )
                    .order_by(BenchmarkSample.elapsed)
                )

                response = await db.execute(query)
                samples = list(response.scalars().all())

                if samples:
                    result = self.calculate_results(
                        benchmark_id,
                        samples,
                    )

                    db.add(result)

                benchmark.status = (
                    "failed"
                    if status == "completed" and not samples
                    else status
                )

                benchmark.finished_at = utc_now()
                benchmark.duration = duration

                await db.commit()

                self.active_id = None
                self.started_monotonic = None

                return benchmark


    @staticmethod
    def calculate_results(
        benchmark_id: str,
        samples: list[BenchmarkSample],
    ) -> BenchmarkResult:

        count = len(samples)

        energy_wh = 0.0

        for previous, current in zip(
            samples,
            samples[1:],
        ):
            delta = current.elapsed - previous.elapsed

            average_power = (
                previous.gpu_power + current.gpu_power
            ) / 2

            energy_wh += average_power * delta / 3600

        return BenchmarkResult(
            benchmark_id=benchmark_id,
            sample_count=count,

            peak_vram=max(s.vram_used for s in samples),
            peak_ram=max(s.ram_used for s in samples),

            max_temperature=max(
                s.gpu_temperature for s in samples
            ),

            average_gpu_utilization=sum(
                s.gpu_utilization for s in samples
            ) / count,

            average_cpu_utilization=sum(
                s.cpu_utilization for s in samples
            ) / count,

            peak_power=max(s.gpu_power for s in samples),

            average_power=sum(
                s.gpu_power for s in samples
            ) / count,

            energy_wh=energy_wh,
        )
