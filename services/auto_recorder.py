
import asyncio
import logging

from collections.abc import Callable
from datetime import datetime, timezone

from database.connection import AsyncSessionLocal
from database.models import Benchmark

from schemas.benchmark import BenchmarkCreate
from schemas.comfyui import (
    AutoRecordConfig,
    AutoRecordStatus,
    ComfyUIStatus,
)

from services.benchmark import create_benchmark
from services.recorder import BenchmarkRecorder
from services.workflow_parser import parse_workflow


logger = logging.getLogger(__name__)


class AutomaticBenchmarkRecorder:

    def __init__(
        self,
        recorder: BenchmarkRecorder,
        metrics_provider: Callable[[], dict],
    ):
        self.recorder = recorder
        self.metrics_provider = metrics_provider

        self.config = AutoRecordConfig()

        self.active_benchmark_id: str | None = None
        self.active_prompt_id: str | None = None

        self.run_count = 0
        self.last_error: str | None = None

        self.lock = asyncio.Lock()

    def get_status(self) -> AutoRecordStatus:

        return AutoRecordStatus(
            config=self.config.model_copy(),
            recording=(
                self.active_benchmark_id is not None
                and self.recorder.active_id
                == self.active_benchmark_id
            ),
            benchmark_id=self.active_benchmark_id,
            prompt_id=self.active_prompt_id,
            run_count=self.run_count,
            last_error=self.last_error,
        )

    async def configure(
        self,
        config: AutoRecordConfig,
    ) -> AutoRecordStatus:

        async with self.lock:
            self.config = config.model_copy()

            return self.get_status()

    def build_name(
        self,
        parameters: dict,
        run_number: int,
    ) -> str:

        if self.config.naming_strategy == "custom":
            prefix = self.config.prefix

        else:
            family = parameters.get(
                "model_family",
                "Unknown",
            )

            model = parameters.get(
                "model_name",
                "Unknown",
            )

            if family == "Unknown":
                prefix = f"ComfyUI — {model}"
            else:
                prefix = f"{family} — {model}"

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d-%H%M%S")

        suffix = (
            f" — Run {run_number:03d}"
            f" — {timestamp}"
        )

        return prefix[:200 - len(suffix)] + suffix

    async def start(
        self,
        prompt_id: str,
        workflow: dict,
    ) -> str | None:

        async with self.lock:

            if not self.config.enabled:
                return None

            if self.active_prompt_id == prompt_id:
                return self.active_benchmark_id

            if self.active_benchmark_id is not None:
                self.last_error = (
                    "An automatic benchmark "
                    "is already active"
                )

                return None

            if self.recorder.is_recording:
                self.last_error = (
                    "Hardware recorder is busy"
                )

                logger.warning(self.last_error)

                return None

            metrics = self.metrics_provider()

            if not metrics:
                self.last_error = (
                    "Hardware metrics not available"
                )

                return None

            benchmark_id = None

            try:
                parameters = parse_workflow(workflow)

                parameters["prompt_id"] = prompt_id
                parameters["automatic"] = True

                run_number = self.run_count + 1

                data = BenchmarkCreate(
                    name=self.build_name(
                        parameters,
                        run_number,
                    ),
                    model=parameters[
                        "model_name"
                    ][:100],
                    task=parameters["task"][:100],
                    parameters=parameters,
                    notes=(
                        "Automatically recorded "
                        "from ComfyUI"
                    ),
                )

                async with AsyncSessionLocal() as db:

                    benchmark = await create_benchmark(
                        db,
                        data,
                        metrics,
                    )

                    benchmark_id = benchmark.id

                await self.recorder.start(benchmark_id)

                self.active_benchmark_id = benchmark_id
                self.active_prompt_id = prompt_id

                self.run_count = run_number
                self.last_error = None

                logger.info(
                    "Automatic benchmark started: %s "
                    "(prompt: %s)",
                    benchmark_id,
                    prompt_id,
                )

                return benchmark_id

            except Exception as exc:
                self.last_error = str(exc)

                logger.exception(
                    "Unable to start automatic benchmark"
                )

                if benchmark_id is not None:
                    try:
                        async with AsyncSessionLocal() as db:
                            benchmark = await db.get(
                                Benchmark,
                                benchmark_id,
                            )

                            if (
                                benchmark is not None
                                and benchmark.status
                                == "pending"
                            ):
                                benchmark.status = "failed"

                                await db.commit()

                    except Exception:
                        logger.exception(
                            "Benchmark cleanup failed"
                        )

                return None

    async def finish(
        self,
        prompt_id: str,
        generation: ComfyUIStatus,
    ) -> str | None:

        async with self.lock:

            if self.active_prompt_id != prompt_id:
                return None

            benchmark_id = self.active_benchmark_id

            if benchmark_id is None:
                return None

            status = {
                "completed": "completed",
                "error": "failed",
                "interrupted": "interrupted",
                "offline": "interrupted",
            }.get(
                generation.status,
                "interrupted",
            )

            try:
                if self.recorder.active_id == benchmark_id:
                    await self.recorder.stop(
                        benchmark_id,
                        status=status,
                    )

                async with AsyncSessionLocal() as db:

                    benchmark = await db.get(
                        Benchmark,
                        benchmark_id,
                    )

                    if benchmark is not None:

                        parameters = dict(
                            benchmark.parameters
                        )

                        parameters["generation"] = {
                            "status": generation.status,
                            "duration": generation.duration,
                            "started_at": generation.started_at,
                            "finished_at": generation.finished_at,
                            "cached_nodes": generation.cached_nodes,
                            "error": generation.error,
                        }

                        benchmark.parameters = parameters

                        await db.commit()

                self.active_benchmark_id = None
                self.active_prompt_id = None
                self.last_error = None

                logger.info(
                    "Automatic benchmark finished: %s (%s)",
                    benchmark_id,
                    status,
                )

                return benchmark_id

            except Exception as exc:
                self.last_error = str(exc)

                logger.exception(
                    "Unable to finish automatic benchmark"
                )

                return 

    
    async def reset_counter(self) -> AutoRecordStatus:

        async with self.lock:

            if self.active_benchmark_id is not None:
                raise ValueError(
                    "Cannot reset counter during "
                    "an automatic benchmark"
                )

            self.run_count = 0

            return self.get_status()