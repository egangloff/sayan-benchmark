
import time
import unittest

from unittest.mock import AsyncMock, patch

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
)

from database.connection import Base
from database.models import (
    Benchmark,
    BenchmarkResult,
    Workstation,
)

from schemas.comfyui import (
    AutoRecordConfig,
    ComfyUIStatus,
)

from services.auto_recorder import (
    AutomaticBenchmarkRecorder,
)

from services.recorder import BenchmarkRecorder


class TestAutomaticBenchmarkRecorder(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        self.engine = create_async_engine(
            "sqlite+aiosqlite:///:memory:",
        )

        self.addAsyncCleanup(self.engine.dispose)

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )

        async with self.engine.begin() as conn:
            await conn.run_sync(
                Base.metadata.create_all
            )

        for target in (
            "services.recorder.AsyncSessionLocal",
            "services.auto_recorder.AsyncSessionLocal",
        ):
            patcher = patch(
                target,
                self.session_factory,
            )

            patcher.start()
            self.addCleanup(patcher.stop)

        async with self.session_factory() as db:

            workstation = Workstation(
                name="Test Workstation",
                gpu_name="RTX 5090",
                gpu_vram=32.0,
                cpu_name="Test CPU",
                cpu_cores=20,
                cpu_threads=28,
                ram_total=64.0,
                os="Linux",
            )

            db.add(workstation)
            await db.commit()

            self.workstation_id = workstation.id

        # Use the isolated test workstation.
        patcher = patch(
            "services.benchmark.get_or_create_workstation",
            new_callable=AsyncMock,
            return_value=workstation,
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        self.metrics = {
            "timestamp": time.time(),
            "gpu": {
                "utilization": 95.0,
                "temperature": 60.0,
                "clock": 2500.0,
                "power": 450.0,
                "power_limit": 600.0,
                "memory_used": 10.0,
            },
            "cpu": {
                "utilization": 15.0,
                "frequency": 4000.0,
            },
            "memory": {
                "used": 12.0,
            },
        }

        self.workflow = {
            "1": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {
                    "ckpt_name": (
                        "juggernautXL.safetensors"
                    ),
                },
            },
            "2": {
                "class_type": "EmptyLatentImage",
                "inputs": {
                    "width": 768,
                    "height": 1344,
                    "batch_size": 1,
                },
            },
            "3": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": 42,
                    "steps": 30,
                    "cfg": 8.0,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "model": ["1", 0],
                    "latent_image": ["2", 0],
                },
            },
        }

        self.recorder = BenchmarkRecorder()

        self.auto = AutomaticBenchmarkRecorder(
            recorder=self.recorder,
            metrics_provider=lambda: self.metrics,
        )

    async def enable(self, **kwargs):

        await self.auto.configure(
            AutoRecordConfig(
                enabled=True,
                **kwargs,
            )
        )

    async def get_benchmark(self, benchmark_id):

        async with self.session_factory() as db:
            return await db.get(
                Benchmark,
                benchmark_id,
            )

    async def count_benchmarks(self):

        async with self.session_factory() as db:

            result = await db.execute(
                select(Benchmark)
            )

            return len(result.scalars().all())

    async def record_sample(self):

        await self.recorder.record(
            self.metrics,
            time.monotonic(),
        )

    async def finish(
        self,
        prompt_id="prompt-1",
        status="completed",
    ):

        return await self.auto.finish(
            prompt_id,
            ComfyUIStatus(
                connected=True,
                status=status,
                prompt_id=prompt_id,
                duration=5.0,
                cached_nodes=2,
            ),
        )

    async def test_disabled_by_default(self):

        result = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        self.assertIsNone(result)
        self.assertFalse(self.recorder.is_recording)
        self.assertEqual(await self.count_benchmarks(), 0)

    async def test_automatic_start(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        self.assertIsNotNone(benchmark_id)
        self.assertTrue(self.recorder.is_recording)

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(benchmark.status, "running")
        self.assertEqual(
            benchmark.model,
            "juggernautXL",
        )
        self.assertEqual(
            benchmark.task,
            "text-to-image",
        )

        self.assertEqual(
            self.auto.run_count,
            1,
        )

    async def test_automatic_name(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertTrue(
            benchmark.name.startswith(
                "SDXL — juggernautXL — Run 001"
            )
        )

    async def test_custom_prefix(self):

        await self.enable(
            naming_strategy="custom",
            prefix="RTX 5090 — SDXL",
        )

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertTrue(
            benchmark.name.startswith(
                "RTX 5090 — SDXL — Run 001"
            )
        )

    async def test_workflow_parameters(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        params = benchmark.parameters

        self.assertTrue(params["automatic"])
        self.assertEqual(params["source"], "comfyui")
        self.assertEqual(
            params["prompt_id"],
            "prompt-1",
        )

        self.assertEqual(
            params["workflow"],
            self.workflow,
        )

        self.assertEqual(
            params["latents"][0]["width"],
            768,
        )

        self.assertEqual(
            params["samplers"][0]["steps"],
            30,
        )

    async def test_successful_completion(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.record_sample()
        await self.finish()

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(
            benchmark.status,
            "completed",
        )

        self.assertFalse(self.recorder.is_recording)
        self.assertIsNone(
            self.auto.active_benchmark_id
        )

        self.assertEqual(
            benchmark.parameters["generation"]["duration"],
            5.0,
        )

        async with self.session_factory() as db:

            response = await db.execute(
                select(BenchmarkResult).where(
                    BenchmarkResult.benchmark_id
                    == benchmark_id
                )
            )

            result = response.scalar_one()

            self.assertEqual(result.sample_count, 1)
            self.assertEqual(result.peak_vram, 10.0)
            self.assertEqual(result.peak_power, 450.0)

    async def test_failed_generation(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.record_sample()
        await self.finish(status="error")

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(benchmark.status, "failed")
        self.assertFalse(self.recorder.is_recording)

    async def test_interrupted_generation(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.record_sample()
        await self.finish(status="interrupted")

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(
            benchmark.status,
            "interrupted",
        )

        self.assertFalse(self.recorder.is_recording)

    async def test_offline_generation(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.finish(status="offline")

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(
            benchmark.status,
            "interrupted",
        )

    async def test_no_samples(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.finish()

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertEqual(
            benchmark.status,
            "failed",
        )

    async def test_duplicate_active_prompt(self):

        await self.enable()

        first = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        second = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        self.assertEqual(first, second)
        self.assertEqual(self.auto.run_count, 1)
        self.assertEqual(
            await self.count_benchmarks(),
            1,
        )

    async def test_consecutive_generations(self):

        await self.enable()

        first = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.record_sample()
        await self.finish("prompt-1")

        second = await self.auto.start(
            "prompt-2",
            self.workflow,
        )

        self.assertNotEqual(first, second)
        self.assertEqual(self.auto.run_count, 2)

        benchmark = await self.get_benchmark(second)

        self.assertIn("Run 002", benchmark.name)

    async def test_manual_session_protection(self):

        await self.enable()

        async with self.session_factory() as db:

            benchmark = Benchmark(
                workstation_id=self.workstation_id,
                name="Manual benchmark",
                model="None",
                task="Idle Monitoring",
                parameters={},
                status="pending",
            )

            db.add(benchmark)
            await db.commit()

            manual_id = benchmark.id

        await self.recorder.start(manual_id)

        result = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        self.assertIsNone(result)

        self.assertEqual(
            self.recorder.active_id,
            manual_id,
        )

        self.assertEqual(
            self.auto.last_error,
            "Hardware recorder is busy",
        )

        self.assertEqual(
            await self.count_benchmarks(),
            1,
        )

    async def test_unavailable_metrics(self):

        await self.enable()

        self.metrics = {}

        result = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        self.assertIsNone(result)

        self.assertEqual(
            self.auto.last_error,
            "Hardware metrics not available",
        )

        self.assertEqual(
            await self.count_benchmarks(),
            0,
        )

    async def test_reset_counter(self):

        await self.enable()

        await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        await self.record_sample()
        await self.finish()

        await self.auto.reset_counter()

        self.assertEqual(self.auto.run_count, 0)

        # Existing benchmarks must be preserved.
        self.assertEqual(
            await self.count_benchmarks(),
            1,
        )

        benchmark_id = await self.auto.start(
            "prompt-2",
            self.workflow,
        )

        benchmark = await self.get_benchmark(
            benchmark_id
        )

        self.assertIn("Run 001", benchmark.name)

    async def test_reset_during_recording(self):

        await self.enable()

        await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        with self.assertRaises(ValueError):
            await self.auto.reset_counter()

        self.assertEqual(self.auto.run_count, 1)
        self.assertTrue(self.recorder.is_recording)

    async def test_unrelated_prompt_completion(self):

        await self.enable()

        benchmark_id = await self.auto.start(
            "prompt-1",
            self.workflow,
        )

        result = await self.finish(
            prompt_id="other-prompt",
        )

        self.assertIsNone(result)

        self.assertEqual(
            self.recorder.active_id,
            benchmark_id,
        )

        self.assertTrue(self.recorder.is_recording)


if __name__ == "__main__":
    unittest.main()
