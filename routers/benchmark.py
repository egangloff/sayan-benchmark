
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
