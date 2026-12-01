
from fastapi import APIRouter, Request

from schemas.comfyui import ComfyUIStatus


router = APIRouter(
    prefix="/api/comfyui",
    tags=["ComfyUI"],
)


@router.get("/status", response_model=ComfyUIStatus)
async def get_comfyui_status(request: Request):
    return request.app.state.comfyui.get_status()
