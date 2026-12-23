import asyncio

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import (
    Benchmark,
    GamingSample,
    GamingResult,
)

from services.mangohud_parser import MangoHudParser


async def import_recording(
    db: AsyncSession,
    workstation_id: str,
    name: str,
    game: str,
    path: Path,
    parameters: dict | None = None,
    notes: str | None = None,
) -> Benchmark:

    parser = MangoHudParser()

    recording = await asyncio.to_thread(
        parser.parse,
        path,
    )

    try:
        benchmark = Benchmark(
            workstation_id=workstation_id,
            name=name,
            model=game,
            task="gaming",
            parameters=parameters or {},
            notes=notes,
            status="completed",
            duration=recording.duration,
        )

        db.add(benchmark)
        await db.flush()

        samples = [
            GamingSample(
                benchmark_id=benchmark.id,
                elapsed=sample.elapsed,
                fps=sample.fps,
                frametime=sample.frametime,
            )
            for sample in recording.samples
        ]

        db.add_all(samples)

        result = GamingResult(
            benchmark_id=benchmark.id,
            sample_count=recording.sample_count,
            duration=recording.duration,
            average_sampled_fps=recording.average_sampled_fps,
            native_summary=recording.summary,
            hardware_metadata=recording.metadata,
            source_file=recording.source.name,
        )

        db.add(result)

        await db.commit()

    except Exception:
        await db.rollback()
        raise

    await db.refresh(benchmark)

    return benchmark


async def get_gaming_result(
    db: AsyncSession,
    benchmark_id: str,
) -> GamingResult | None:

    query = select(GamingResult).where(
        GamingResult.benchmark_id == benchmark_id
    )

    response = await db.execute(query)

    return response.scalar_one_or_none()


async def get_gaming_samples(
    db: AsyncSession,
    benchmark_id: str,
) -> list[GamingSample]:

    query = (
        select(GamingSample)
        .where(
            GamingSample.benchmark_id == benchmark_id
        )
        .order_by(
            GamingSample.elapsed,
            GamingSample.id,
        )
    )

    response = await db.execute(query)

    return list(response.scalars().all())