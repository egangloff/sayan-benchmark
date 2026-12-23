
import csv
import io

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import (
    Benchmark,
    BenchmarkSample,
    BenchmarkResult,
    Workstation,
)

from schemas.benchmark import (
    BenchmarkResponse,
    BenchmarkSampleResponse,
    BenchmarkResultResponse,
    WorkstationResponse,
)


async def get_export_data(
    db: AsyncSession,
    benchmark_id: str,
) -> dict:

    benchmark = await db.get(Benchmark, benchmark_id)

    if benchmark is None:
        raise LookupError("Benchmark not found")

    if benchmark.status == "running":
        raise ValueError("Cannot export a running benchmark")

    workstation = await db.get(
        Workstation,
        benchmark.workstation_id,
    )

    result_query = select(BenchmarkResult).where(
        BenchmarkResult.benchmark_id == benchmark_id
    )

    result = (
        await db.execute(result_query)
    ).scalar_one_or_none()

    samples_query = (
        select(BenchmarkSample)
        .where(
            BenchmarkSample.benchmark_id == benchmark_id
        )
        .order_by(BenchmarkSample.elapsed)
    )

    samples = (
        await db.execute(samples_query)
    ).scalars().all()

    return {
        "schema_version": 1,
        "application": "SAYAN Benchmark",
        "benchmark": BenchmarkResponse.model_validate(
            benchmark
        ).model_dump(mode="json"),

        "workstation": WorkstationResponse.model_validate(
            workstation
        ).model_dump(mode="json"),

        "results": (
            BenchmarkResultResponse.model_validate(
                result
            ).model_dump(mode="json")
            if result is not None
            else None
        ),

        "samples": [
            BenchmarkSampleResponse.model_validate(
                sample
            ).model_dump(mode="json")
            for sample in samples
        ],
    }


def generate_csv(data: dict) -> str:
    output = io.StringIO()

    fields = list(BenchmarkSampleResponse.model_fields)

    writer = csv.DictWriter(
        output,
        fieldnames=fields,
    )

    writer.writeheader()
    writer.writerows(data["samples"])

    return output.getvalue()
