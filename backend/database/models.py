
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    String,
    Float,
    Integer,
    ForeignKey,
    DateTime,
    Text,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def generate_id():
    return str(uuid4())


class Workstation(Base):
    __tablename__ = "workstations"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_id,
    )

    name: Mapped[str] = mapped_column(String(200))
    gpu_name: Mapped[str] = mapped_column(String(200))
    gpu_vram: Mapped[float] = mapped_column(Float)

    cpu_name: Mapped[str] = mapped_column(String(200))
    cpu_cores: Mapped[int] = mapped_column(Integer)
    cpu_threads: Mapped[int] = mapped_column(Integer)

    ram_total: Mapped[float] = mapped_column(Float)
    os: Mapped[str] = mapped_column(String(200))

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )


class Benchmark(Base):
    __tablename__ = "benchmarks"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_id,
    )

    workstation_id: Mapped[str] = mapped_column(
        ForeignKey("workstations.id", ondelete="RESTRICT"),
        index=True,
    )

    name: Mapped[str] = mapped_column(String(200))
    model: Mapped[str] = mapped_column(String(100))
    task: Mapped[str] = mapped_column(String(100))

    parameters: Mapped[dict] = mapped_column(
        JSON,
        default=dict,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    duration: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )


class BenchmarkSample(Base):
    __tablename__ = "benchmark_samples"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    benchmark_id: Mapped[str] = mapped_column(
        ForeignKey("benchmarks.id", ondelete="CASCADE"),
        index=True,
    )

    timestamp: Mapped[float] = mapped_column(Float)
    elapsed: Mapped[float] = mapped_column(Float)

    gpu_utilization: Mapped[float] = mapped_column(Float)
    gpu_temperature: Mapped[float] = mapped_column(Float)
    gpu_clock: Mapped[float] = mapped_column(Float)
    gpu_power: Mapped[float] = mapped_column(Float)
    gpu_power_limit: Mapped[float] = mapped_column(Float)

    vram_used: Mapped[float] = mapped_column(Float)

    cpu_utilization: Mapped[float] = mapped_column(Float)
    cpu_frequency: Mapped[float] = mapped_column(Float)

    ram_used: Mapped[float] = mapped_column(Float)


class BenchmarkResult(Base):
    __tablename__ = "benchmark_results"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    benchmark_id: Mapped[str] = mapped_column(
        ForeignKey("benchmarks.id", ondelete="CASCADE"),
        unique=True,
    )

    sample_count: Mapped[int] = mapped_column(Integer)

    peak_vram: Mapped[float] = mapped_column(Float)
    peak_ram: Mapped[float] = mapped_column(Float)

    max_temperature: Mapped[float] = mapped_column(Float)

    average_gpu_utilization: Mapped[float] = mapped_column(Float)
    average_cpu_utilization: Mapped[float] = mapped_column(Float)

    peak_power: Mapped[float] = mapped_column(Float)
    average_power: Mapped[float] = mapped_column(Float)

    energy_wh: Mapped[float] = mapped_column(Float)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )


class GamingSample(Base):
    __tablename__ = "gaming_samples"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    benchmark_id: Mapped[str] = mapped_column(
        ForeignKey("benchmarks.id", ondelete="CASCADE"),
        index=True,
    )

    elapsed: Mapped[float] = mapped_column(Float)
    fps: Mapped[float] = mapped_column(Float)
    frametime: Mapped[float] = mapped_column(Float)


class GamingResult(Base):
    __tablename__ = "gaming_results"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    benchmark_id: Mapped[str] = mapped_column(
        ForeignKey("benchmarks.id", ondelete="CASCADE"),
        unique=True,
    )

    sample_count: Mapped[int] = mapped_column(Integer)
    duration: Mapped[float] = mapped_column(Float)

    average_sampled_fps: Mapped[float] = mapped_column(Float)

    native_summary: Mapped[dict] = mapped_column(
        JSON,
        default=dict,
    )

    hardware_metadata: Mapped[dict] = mapped_column(
        JSON,
        default=dict,
    )

    source_file: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )