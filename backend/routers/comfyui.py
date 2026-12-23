
from fastapi import APIRouter, Request

from schemas.comfyui import (
    ComfyUIStatus,
    AutoRecordConfig,
    AutoRecordStatus,
)

from fastapi import APIRouter, HTTPException, Request

router = APIRouter(
    prefix="/api/comfyui",
    tags=["ComfyUI"],
)


@router.get(
    "/status",
    response_model=ComfyUIStatus,
)
async def get_comfyui_status(request: Request):
    return request.app.state.comfyui.get_status()


@router.get(
    "/auto-record",
    response_model=AutoRecordStatus,
)
async def get_auto_record_status(request: Request):
    return request.app.state.auto_recorder.get_status()


@router.put(
    "/auto-record",
    response_model=AutoRecordStatus,
)
async def configure_auto_record(
    config: AutoRecordConfig,
    request: Request,
):
    return await request.app.state.auto_recorder.configure(
        config,
    )


@router.post(
    "/auto-record/reset-counter",
    response_model=AutoRecordStatus,
)
async def reset_auto_record_counter(request: Request):

    try:
        return await (
            request.app.state.auto_recorder.reset_counter()
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc