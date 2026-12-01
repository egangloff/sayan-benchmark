
from typing import Literal

from pydantic import BaseModel


GenerationStatus = Literal[
    "offline",
    "idle",
    "generating",
    "completed",
    "error",
    "interrupted",
]


class ComfyUIStatus(BaseModel):
    connected: bool = False
    status: GenerationStatus = "offline"

    prompt_id: str | None = None

    started_at: float | None = None
    finished_at: float | None = None

    elapsed: float = 0.0
    duration: float | None = None

    queue_running: int = 0
    queue_pending: int = 0

    cached_nodes: int = 0

    error: str | None = None
