
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import get_db
from database.models import Workstation
from schemas.benchmark import WorkstationResponse
from services.hardware import get_or_create_workstation


router = APIRouter(
    prefix="/api/workstations",
    tags=["Workstations"],
)


@router.get("/current", response_model=WorkstationResponse)
async def get_current_workstation(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    metrics = request.app.state.metrics

    if not metrics:
        raise HTTPException(
            status_code=503,
            detail="Hardware metrics not available yet",
        )

    workstation = await get_or_create_workstation(
        db,
        metrics,
    )

    await db.commit()
    await db.refresh(workstation)

    return workstation


@router.get("", response_model=list[WorkstationResponse])
async def list_workstations(
    db: AsyncSession = Depends(get_db),
):
    query = select(Workstation).order_by(
        Workstation.created_at.desc()
    )

    response = await db.execute(query)

    return list(response.scalars().all())


@router.get(
    "/{workstation_id}",
    response_model=WorkstationResponse,
)
async def get_workstation(
    workstation_id: str,
    db: AsyncSession = Depends(get_db),
):
    workstation = await db.get(
        Workstation,
        workstation_id,
    )

    if workstation is None:
        raise HTTPException(
            status_code=404,
            detail="Workstation not found",
        )

    return workstation
