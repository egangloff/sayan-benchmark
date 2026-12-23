
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Benchmark
from schemas.benchmark import (
    BenchmarkCreate,
    BenchmarkUpdate,
)
from services.hardware import get_or_create_workstation


async def create_benchmark(
    db: AsyncSession,
    data: BenchmarkCreate,
    metrics: dict,
) -> Benchmark:

    workstation = await get_or_create_workstation(
        db,
        metrics,
    )

    benchmark = Benchmark(
        workstation_id=workstation.id,
        **data.model_dump(),
        status="pending",
    )

    db.add(benchmark)

    await db.commit()
    await db.refresh(benchmark)

    return benchmark


async def list_benchmarks(
    db: AsyncSession,
) -> list[Benchmark]:

    query = select(Benchmark).order_by(
        Benchmark.created_at.desc()
    )

    result = await db.execute(query)

    return list(result.scalars().all())


async def get_benchmark(
    db: AsyncSession,
    benchmark_id: str,
) -> Benchmark | None:

    return await db.get(Benchmark, benchmark_id)


async def update_benchmark(
    db: AsyncSession,
    benchmark: Benchmark,
    data: BenchmarkUpdate,
) -> Benchmark:

    changes = data.model_dump(exclude_unset=True)

    if "name" in changes and changes["name"] is None:
        raise ValueError("Benchmark name cannot be null")

    for key, value in changes.items():
        setattr(benchmark, key, value)

    await db.commit()
    await db.refresh(benchmark)

    return benchmark


async def delete_benchmark(
    db: AsyncSession,
    benchmark: Benchmark,
) -> None:

    if benchmark.status == "running":
        raise ValueError(
            "Cannot delete a running benchmark"
        )

    await db.delete(benchmark)
    await db.commit()
