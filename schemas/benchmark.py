
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class BenchmarkCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    model: str = Field(min_length=1, max_length=100)
    task: str = Field(min_length=1, max_length=100)

    parameters: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class BenchmarkUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    notes: str | None = None


class BenchmarkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workstation_id: str

    name: str
    model: str
    task: str

    parameters: dict[str, Any]
    notes: str | None

    status: Literal[
        "pending",
        "running",
        "completed",
        "interrupted",
        "failed",
    ]

    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    duration: float | None


class WorkstationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str

    gpu_name: str
    gpu_vram: float

    cpu_name: str
    cpu_cores: int
    cpu_threads: int

    ram_total: float
    os: str

    created_at: datetime


class BenchmarkResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    benchmark_id: str
    sample_count: int

    peak_vram: float
    peak_ram: float
    max_temperature: float

    average_gpu_utilization: float
    average_cpu_utilization: float

    peak_power: float
    average_power: float
    energy_wh: float

    created_at: datetime


class ActiveBenchmarkResponse(BaseModel):
    recording: bool
    benchmark_id: str | None
    elapsed: float


class BenchmarkSampleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    benchmark_id: str

    timestamp: float
    elapsed: float

    gpu_utilization: float
    gpu_temperature: float
    gpu_clock: float
    gpu_power: float
    gpu_power_limit: float

    vram_used: float

    cpu_utilization: float
    cpu_frequency: float

    ram_used: float