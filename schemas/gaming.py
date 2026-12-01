from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GamingImport(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    game: str = Field(min_length=1, max_length=100)
    filename: str = Field(min_length=1, max_length=255)

    parameters: dict = Field(default_factory=dict)
    notes: str | None = None


class GamingSampleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    benchmark_id: str

    elapsed: float
    fps: float
    frametime: float


class GamingResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    benchmark_id: str

    sample_count: int
    duration: float

    average_sampled_fps: float

    native_summary: dict[str, float]
    hardware_metadata: dict[str, str]

    source_file: str
    created_at: datetime