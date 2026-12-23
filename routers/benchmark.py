
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
)

from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import get_db

from schemas.benchmark import (
    BenchmarkCreate,
    BenchmarkUpdate,
    BenchmarkResponse,
)

from services import benchmark as service

from sqlalchemy import select

from database.models import (
    BenchmarkSample,
    BenchmarkResult,
)

from schemas.benchmark import (
    ActiveBenchmarkResponse,
    BenchmarkSampleResponse,
    BenchmarkResultResponse,
)

import json
import re

from typing import Literal
from services.export import get_export_data, generate_csv

router = APIRouter(
    prefix="/api/benchmarks",
    tags=["Benchmarks"],
)


@router.post(
    "",
    response_model=BenchmarkResponse,
    status_code=201,
)
async def create(
    data: BenchmarkCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    metrics = request.app.state.metrics

    if not metrics:
        raise HTTPException(
            status_code=503,
            detail="Hardware metrics not available",
        )

    return await service.create_benchmark(
        db,
        data,
        metrics,
    )


@router.get(
    "",
    response_model=list[BenchmarkResponse],
)
async def list_all(
    db: AsyncSession = Depends(get_db),
):
    return await service.list_benchmarks(db)


@router.get(
    "/active",
    response_model=ActiveBenchmarkResponse,
)
async def get_active(request: Request):
    recorder = request.app.state.recorder

    return ActiveBenchmarkResponse(
        recording=recorder.is_recording,
        benchmark_id=recorder.active_id,
        elapsed=recorder.elapsed,
    )


@router.get(
    "/{benchmark_id}",
    response_model=BenchmarkResponse,
)
async def get_one(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    benchmark = await service.get_benchmark(
        db,
        benchmark_id,
    )

    if benchmark is None:
        raise HTTPException(404, "Benchmark not found")

    return benchmark


@router.patch(
    "/{benchmark_id}",
    response_model=BenchmarkResponse,
)
async def update(
    benchmark_id: str,
    data: BenchmarkUpdate,
    db: AsyncSession = Depends(get_db),
):
    benchmark = await service.get_benchmark(
        db,
        benchmark_id,
    )

    if benchmark is None:
        raise HTTPException(404, "Benchmark not found")

    try:
        return await service.update_benchmark(
            db,
            benchmark,
            data,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.delete(
    "/{benchmark_id}",
    status_code=204,
)
async def delete(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    benchmark = await service.get_benchmark(
        db,
        benchmark_id,
    )

    if benchmark is None:
        raise HTTPException(404, "Benchmark not found")

    try:
        await service.delete_benchmark(db, benchmark)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc

    return Response(status_code=204)


@router.post(
    "/{benchmark_id}/start",
    response_model=BenchmarkResponse,
)
async def start_benchmark(
    benchmark_id: str,
    request: Request,
):
    recorder = request.app.state.recorder

    try:
        return await recorder.start(benchmark_id)

    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc

    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post(
    "/{benchmark_id}/stop",
    response_model=BenchmarkResponse,
)
async def stop_benchmark(
    benchmark_id: str,
    request: Request,
):
    recorder = request.app.state.recorder
    auto_recorder = request.app.state.auto_recorder

    async with auto_recorder.lock:

        if auto_recorder.active_benchmark_id == benchmark_id:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Automatic benchmarks are "
                    "managed by ComfyUI"
                ),
            )

        try:
            return await recorder.stop(benchmark_id)

        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc

        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc


@router.get(
    "/{benchmark_id}/results",
    response_model=BenchmarkResultResponse,
)
async def get_results(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    query = select(BenchmarkResult).where(
        BenchmarkResult.benchmark_id == benchmark_id
    )

    response = await db.execute(query)
    result = response.scalar_one_or_none()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Benchmark results not available",
        )

    return result


@router.get(
    "/{benchmark_id}/samples",
    response_model=list[BenchmarkSampleResponse],
)
async def get_samples(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    benchmark = await service.get_benchmark(
        db,
        benchmark_id,
    )

    if benchmark is None:
        raise HTTPException(404, "Benchmark not found")

    query = (
        select(BenchmarkSample)
        .where(
            BenchmarkSample.benchmark_id == benchmark_id
        )
        .order_by(BenchmarkSample.elapsed)
    )

    response = await db.execute(query)

    return list(response.scalars().all())



@router.get("/{benchmark_id}/export")
async def export_benchmark(
    benchmark_id: str,
    format: Literal["json", "csv"] = "json",
    db: AsyncSession = Depends(get_db),
):
    try:
        data = await get_export_data(db, benchmark_id)

    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc

    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc

    name = data["benchmark"]["name"]

    filename = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        name,
    ).strip("_") or "benchmark"

    filename = f"{filename}_{benchmark_id[:8]}"

    if format == "csv":
        content = generate_csv(data)
        media_type = "text/csv"

    else:
        content = json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
        )

        media_type = "application/json"

    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": (
                f'attachment; filename="{filename}.{format}"'
            )
        },
    )
