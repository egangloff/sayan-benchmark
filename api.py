
import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from monitors.gpu import GPUMonitor
from monitors.cpu import CPUMonitor
from monitors.memory import MemoryMonitor

from routers.benchmark import router as benchmark_router
from routers.workstation import router as workstation_router
from routers.gaming import router as gaming_router
from routers.comfyui import router as comfyui_router

from services.recorder import BenchmarkRecorder
from services.comfyui import ComfyUIMonitor

from database.connection import engine

from services.auto_recorder import AutomaticBenchmarkRecorder


async def collect_metrics(app):
    while True:
        sampled_monotonic = time.monotonic()

        app.state.metrics = {
            "timestamp": time.time(),
            "gpu": app.state.gpu.get_stats(),
            "cpu": app.state.cpu.get_stats(),
            "memory": app.state.memory.get_stats(),
        }

        await app.state.recorder.record(
            app.state.metrics,
            sampled_monotonic,
        )

        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.gpu = GPUMonitor()
    app.state.cpu = CPUMonitor()
    app.state.memory = MemoryMonitor()
    app.state.metrics = {}

    app.state.recorder = BenchmarkRecorder()

    app.state.auto_recorder = AutomaticBenchmarkRecorder(
        recorder=app.state.recorder,
        metrics_provider=lambda: app.state.metrics,
    )

    app.state.comfyui = ComfyUIMonitor(
        auto_recorder=app.state.auto_recorder,
    )

    await app.state.recorder.recover()

    tasks = [
        asyncio.create_task(collect_metrics(app)),
        asyncio.create_task(app.state.comfyui.run()),
    ]

    try:
        yield

    finally:
        for task in tasks:
            task.cancel()

        try:
            await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )

        finally:
            app.state.gpu.close()
            await engine.dispose()


app = FastAPI(
    title="SAYAN Benchmark API",
    version="0.3.1",
    lifespan=lifespan,
)

app.include_router(benchmark_router)
app.include_router(workstation_router)
app.include_router(gaming_router)
app.include_router(comfyui_router)


@app.get("/api/health")
async def health():
    return {
        "status": "online",
        "version": app.version,
    }


@app.get("/api/metrics")
async def metrics():
    return app.state.metrics


@app.websocket("/ws/metrics")
async def websocket_metrics(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            if app.state.metrics:
                await websocket.send_json(app.state.metrics)

            await asyncio.sleep(1)

    except WebSocketDisconnect:
        pass
