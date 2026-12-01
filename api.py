
import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from monitors.gpu import GPUMonitor
from monitors.cpu import CPUMonitor
from monitors.memory import MemoryMonitor

from routers.benchmark import router as benchmark_router

from services.recorder import BenchmarkRecorder
from database.connection import engine

from routers.workstation import router as workstation_router
from routers.gaming import router as gaming_router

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

    await app.state.recorder.recover()

    task = asyncio.create_task(collect_metrics(app))

    try:
        yield
    finally:
        task.cancel()

        try:
            await task
        except asyncio.CancelledError:
            pass
        finally:
            app.state.gpu.close()
            await engine.dispose()


app = FastAPI(
    title="SAYAN Benchmark API",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(benchmark_router)
app.include_router(workstation_router)
app.include_router(benchmark_router)
app.include_router(workstation_router)
app.include_router(gaming_router)

@app.get("/api/health")
async def health():
    return {
        "status": "online",
        "version": "0.1.0",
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
