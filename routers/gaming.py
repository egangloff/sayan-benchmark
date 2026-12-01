import asyncio
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import get_db

from schemas.benchmark import BenchmarkResponse
from schemas.gaming import (
    GamingImport,
    GamingSampleResponse,
    GamingResultResponse,
)

from services import gaming as service
from services.hardware import get_or_create_workstation
from services.mangohud_parser import MangoHudParseError


GAMING_DIR = Path.home() / "Benchmarks" / "Gaming"

router = APIRouter(
    prefix="/api/gaming",
    tags=["Gaming"],
)


def resolve_recording(filename: str) -> Path:
    root = GAMING_DIR.resolve()

    if (
        Path(filename).name != filename
        or not filename.endswith(".csv")
        or filename.endswith("_summary.csv")
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid recording filename",
        )

    path = (root / filename).resolve()

    if path.parent != root:
        raise HTTPException(
            status_code=400,
            detail="Invalid recording path",
        )

    if not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Recording file not found",
        )

    return path


@router.get("/files")
async def list_files():

    def scan():
        files = []

        for path in GAMING_DIR.glob("*.csv"):
            if (
                path.name.endswith("_summary.csv")
                or path.is_symlink()
                or not path.is_file()
            ):
                continue

            stat = path.stat()

            files.append({
                "filename": path.name,
                "size": stat.st_size,
                "modified_at": stat.st_mtime,
                "has_summary": path.with_name(
                    f"{path.stem}_summary.csv"
                ).is_file(),
            })

        return sorted(
            files,
            key=lambda item: item["modified_at"],
            reverse=True,
        )

    return await asyncio.to_thread(scan)


@router.post(
    "/import",
    response_model=BenchmarkResponse,
    status_code=201,
)
async def import_recording(
    data: GamingImport,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    path = resolve_recording(data.filename)

    metrics = request.app.state.metrics

    if not metrics:
        raise HTTPException(
            status_code=503,
            detail="Hardware metrics not available",
        )

    try:
        workstation = await get_or_create_workstation(
            db,
            metrics,
        )

        return await service.import_recording(
            db=db,
            workstation_id=workstation.id,
            name=data.name,
            game=data.game,
            path=path,
            parameters=data.parameters,
            notes=data.notes,
        )

    except MangoHudParseError as exc:
        await db.rollback()

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception:
        await db.rollback()
        raise


@router.get(
    "/{benchmark_id}/results",
    response_model=GamingResultResponse,
)
async def get_results(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await service.get_gaming_result(
        db,
        benchmark_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Gaming results not available",
        )

    return result


@router.get(
    "/{benchmark_id}/samples",
    response_model=list[GamingSampleResponse],
)
async def get_samples(
    benchmark_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await service.get_gaming_result(
        db,
        benchmark_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Gaming recording not found",
        )

    return await service.get_gaming_samples(
        db,
        benchmark_id,
    )