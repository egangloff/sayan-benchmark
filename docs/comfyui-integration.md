
# ComfyUI Integration

**SAYAN Benchmark — v0.3.0**

## 1. Overview

SAYAN Benchmark provides automatic ComfyUI generation monitoring and execution timing.

The integration allows AI workstation operators and content creators to measure workflow execution duration without manually starting or stopping a timer.

Generation timing is available through a dedicated REST API endpoint and an independent OBS Browser Source overlay.

The integration supports ComfyUI workflows for image generation, video generation and other compatible workloads.

No modification of ComfyUI or installation of custom nodes is required.

## 2. Features

- Automatic ComfyUI connection detection.
- Automatic workflow execution detection.
- Automatic generation timer start and stop.
- Automatic timer reset for new generations.
- Live elapsed-time estimation.
- Final execution duration from ComfyUI history timestamps.
- Cached node count reporting.
- Execution queue monitoring.
- Generation status reporting.
- Execution error and interruption handling.
- Automatic connection recovery.
- Dedicated REST API endpoint.
- Independent OBS generation timer.
- Asynchronous backend monitoring.

## 3. Requirements

- Running SAYAN Benchmark backend.
- Running ComfyUI instance.
- Accessible ComfyUI HTTP API.
- HTTPX Python dependency.
- Running SAYAN Benchmark frontend for visual overlays.
- OBS Studio with Browser Source support for video recording.

ComfyUI is an optional integration.

Standard hardware monitoring and manual benchmark recording remain available when ComfyUI is not running.

## 4. Reference Environment

The integration was developed using the following environment:

| Component | Configuration |
|---|---|
| Operating System | Ubuntu 24.04.5 LTS |
| GPU | NVIDIA GeForce RTX 5090 |
| GPU Memory | 32 GB |
| System Memory | 64 GB DDR5 |
| ComfyUI | 0.45.0 |
| PyTorch | 2.9.1+cu130 |
| ComfyUI Python | 3.10.19 |
| OBS Studio | 32.2.0 |

These versions describe the reference development environment.

They are not mandatory requirements for every installation.

Compatibility with other ComfyUI versions depends on the availability and structure of the required API endpoints.

## 5. Configuration

The default ComfyUI API address is:

```text
http://127.0.0.1:8188
```

The monitoring service uses the following default configuration:

| Parameter | Value |
|---|---|
| Base URL | http://127.0.0.1:8188 |
| Polling interval | 0.5 seconds |
| HTTP timeout | 3 seconds |

Configuration is currently defined through the ComfyUIMonitor constructor.

Example:

```python
monitor = ComfyUIMonitor(
    base_url="http://127.0.0.1:8188",
    poll_interval=0.5,
)
```

The default monitor is initialized in the FastAPI lifespan.

Changing the monitored ComfyUI address currently requires updating the backend configuration and restarting the backend.

Only one ComfyUI instance is monitored at a time.

## 6. Architecture

The ComfyUI integration operates independently of the hardware monitoring and benchmark recording services.

```text
ComfyUI
    |
    | HTTP API
    |
    +-- /queue
    +-- /history
    |
    v
ComfyUIMonitor
    |
    v
In-Memory Generation State
    |
    v
FastAPI REST Endpoint
    |
    v
Vue / Pinia Store
    |
    v
OBS Generation Timer
```

The monitoring service runs as an asynchronous background task managed by the FastAPI lifespan.

The service uses HTTPX for asynchronous HTTP communication.

It does not execute workflows or modify the ComfyUI execution queue.

## 7. Backend Components

| File | Responsibility |
|---|---|
| `services/comfyui.py` | Connection and generation monitoring |
| `schemas/comfyui.py` | Generation status data model |
| `routers/comfyui.py` | REST API endpoint |
| `api.py` | Background service lifecycle |

### 7.1 Service Lifecycle

When the backend starts:

1. The ComfyUI monitoring service is initialized.
2. An asynchronous monitoring task is created.
3. The service attempts to connect to ComfyUI.
4. Existing execution history is inspected.
5. The current execution queue is monitored.

When the backend stops, the monitoring task is cancelled.

The HTTP client is closed through its asynchronous context manager.

## 8. ComfyUI API Endpoints

The integration uses the following ComfyUI endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/queue` | Detect running and pending executions |
| GET | `/history?max_items=1` | Inspect the latest history entry |
| GET | `/history/{prompt_id}` | Retrieve a specific execution result |

### 8.1 Execution Queue

Example response:

```json
{
  "queue_running": [],
  "queue_pending": []
}
```

The monitoring service inspects the running queue to identify the currently executing prompt.

Pending workflows are not considered active executions.

### 8.2 Execution History

Execution history contains information about completed workflows.

Relevant execution events include:

- `execution_start`
- `execution_cached`
- `execution_success`
- `execution_error`
- `execution_interrupted`

Event availability depends on the ComfyUI version and execution outcome.

### 8.3 WebSocket Considerations

ComfyUI also provides a WebSocket interface.

During integration development, an independent WebSocket connection received general queue status notifications but did not receive detailed execution events associated with the browser client that submitted the workflow.

For this reason, v0.3.0 uses HTTP queue and history polling.

This approach avoids interfering with the existing ComfyUI frontend connection.

## 9. Generation Detection

The monitoring service periodically retrieves the ComfyUI execution queue.

When a new running prompt is detected:

1. The prompt identifier is recorded.
2. The generation state changes to `generating`.
3. The estimated elapsed time is reset.
4. A monotonic clock is initialized.
5. The current generation becomes available through the REST API.

When the prompt leaves the running queue, the service retrieves its execution history.

The final state and duration are derived from the available history information.

### 9.1 Existing History

During initialization, the service records the latest existing history identifier.

This prevents an old completed generation from being automatically presented as a new generation after backend startup.

### 9.2 Short Generations

A workflow may start and finish between two polling operations.

When no workflow is running, the monitoring service also inspects the latest history entry.

This allows some short executions to be detected retrospectively.

Multiple short executions occurring between polling operations may not all be detected.

## 10. Generation States

| State | Description |
|---|---|
| `offline` | ComfyUI is unavailable |
| `idle` | No new generation detected |
| `generating` | Workflow execution detected |
| `completed` | Workflow completed successfully |
| `error` | Workflow execution failed |
| `interrupted` | Workflow execution was interrupted |

A completed generation remains visible until a new generation is detected or the monitoring state is reset.

The connection state is reported separately from the execution state.

## 11. Execution Timing

SAYAN Benchmark distinguishes between live elapsed-time estimation and final execution duration.

### 11.1 Live Elapsed Time

The backend initializes a monotonic clock when a running workflow is detected.

```text
Estimated Elapsed Time =
Current Monotonic Time - Detection Monotonic Time
```

A monotonic clock avoids errors caused by changes to the system wall clock during execution.

However, the workflow may already have been running before detection.

Live timing is therefore an estimate.

The polling interval, HTTP latency and system scheduling can affect detection accuracy.

### 11.2 Final Execution Duration

When execution history contains valid start and terminal timestamps, the final duration is calculated from these values.

```text
Execution Duration =
(End Timestamp - Start Timestamp) / 1000
```

ComfyUI event timestamps are expressed in milliseconds.

SAYAN Benchmark exposes timestamps and durations in seconds.

### 11.3 Example Execution

The following example was observed during development:

```json
{
  "start_timestamp": 1796122665449,
  "end_timestamp": 1796122668822
}
```

Calculation:

```text
1796122668822 - 1796122665449 = 3373 ms

3373 / 1000 = 3.373 seconds
```

Displayed duration:

```text
00:00:03.373
```

The final duration represents the execution interval reported by ComfyUI.

It does not necessarily include:

- Time spent waiting in the execution queue.
- ComfyUI service startup.
- Workflow preparation.
- Prompt submission latency.
- User interaction.
- Subsequent video editing or post-processing.

### 11.4 Missing Timestamps

If the required execution timestamps are unavailable, the final duration cannot be calculated reliably.

The API returns a null duration in this situation.

The current implementation may display a zero elapsed value when the final duration is unavailable.

A zero display must not automatically be interpreted as an instantaneous execution.

### 11.5 Floating-Point Precision

Timestamp subtraction may produce values such as:

```text
3.373000144958496
```

This is a normal floating-point representation effect.

The frontend formats durations to millisecond precision.

Display precision should not be confused with measurement accuracy.

## 12. Cached Nodes

ComfyUI can reuse previously calculated workflow node outputs.

The monitoring service counts nodes reported through `execution_cached` events.

Example:

```json
{
  "nodes": ["4", "5", "12"]
}
```

Reported cached node count:

```text
3
```

Cached node information helps explain differences between repeated workflow execution times.

However, the number of cached nodes does not directly indicate:

- The amount of computation avoided.
- The amount of VRAM occupied by models.
- Whether every model was already loaded.
- The percentage of workflow execution reused.
- The overall performance improvement.

Cached node count should be considered additional execution context rather than a standalone performance metric.

## 13. Benchmark Methodology

### 13.1 Cold Start

A cold-start benchmark measures execution under documented initial conditions where relevant models or resources are not already loaded.

Model loading may contribute significantly to execution duration.

Restarting ComfyUI does not necessarily clear operating system filesystem caches.

Cold-start conditions must therefore be documented explicitly.

### 13.2 Warm Start

A warm-start benchmark measures execution when relevant models or resources are already available.

Warm-start execution may benefit from:

- Models already loaded into memory.
- Initialized CUDA resources.
- Cached workflow nodes.
- Previously allocated GPU memory.
- Operating system filesystem caches.

### 13.3 Cached Execution

Repeated execution of an unchanged workflow may reuse previously calculated outputs.

A fully or partially cached execution should not automatically be compared with a complete uncached generation.

When measuring actual image or video generation performance, verify that the intended generation nodes are executed.

Changing the generation seed may help trigger a new sampling operation.

### 13.4 Reproducibility

Document the following parameters when applicable:

- ComfyUI version.
- Model name and version.
- Model precision.
- Quantization format.
- Workflow configuration.
- Image or video resolution.
- Frame count.
- Sampling steps.
- Sampler and scheduler.
- Batch size.
- Seed.
- Cached node count.
- Model loading conditions.
- GPU driver version.
- PyTorch version.
- GPU power limit.
- Background applications.
- OBS recording status.

The generation timer does not automatically extract or store these parameters.

## 14. SAYAN REST API

Backend base URL:

```text
http://localhost:8005
```

### Generation Status Endpoint

```text
GET /api/comfyui/status
```

Example request:

```bash
curl -s \
  http://localhost:8005/api/comfyui/status \
  | jq
```

### 14.1 Idle Response

```json
{
  "connected": true,
  "status": "idle",
  "prompt_id": null,
  "started_at": null,
  "finished_at": null,
  "elapsed": 0.0,
  "duration": null,
  "queue_running": 0,
  "queue_pending": 0,
  "cached_nodes": 0,
  "error": null
}
```

### 14.2 Generating Response

Illustrative response:

```json
{
  "connected": true,
  "status": "generating",
  "prompt_id": "example-prompt-id",
  "started_at": 1796122665.449,
  "finished_at": null,
  "elapsed": 1.5,
  "duration": null,
  "queue_running": 1,
  "queue_pending": 0,
  "cached_nodes": 0,
  "error": null
}
```

### 14.3 Completed Response

```json
{
  "connected": true,
  "status": "completed",
  "prompt_id": "example-prompt-id",
  "started_at": 1796122665.449,
  "finished_at": 1796122668.822,
  "elapsed": 3.373,
  "duration": 3.373,
  "queue_running": 0,
  "queue_pending": 0,
  "cached_nodes": 5,
  "error": null
}
```

### 14.4 Response Fields

| Field | Description |
|---|---|
| connected | ComfyUI connection availability |
| status | Current generation state |
| prompt_id | ComfyUI execution identifier |
| started_at | Estimated or reported start timestamp |
| finished_at | Reported terminal timestamp |
| elapsed | Current elapsed time in seconds |
| duration | Final history-derived duration in seconds |
| queue_running | Number of running workflows |
| queue_pending | Number of pending workflows |
| cached_nodes | Number of reported cached nodes |
| error | Execution error message when available |

During execution, `started_at` represents the detection time.

After execution, it is replaced by the history-derived start timestamp when available.

## 15. Frontend Architecture

| File | Responsibility |
|---|---|
| `types/comfyui.ts` | TypeScript status models |
| `stores/comfyui.ts` | Polling and timer synchronization |
| `views/GenerationOverlayView.vue` | Visual generation timer |
| `router/index.ts` | Overlay route registration |
| `App.vue` | Independent overlay rendering mode |
| `style.css` | Transparent overlay background |

Paths are relative to `frontend/src/`.

### 15.1 API Synchronization

The Pinia store retrieves the current generation state approximately every 500 milliseconds.

Requests are performed sequentially to avoid overlapping polling operations within the same store instance.

A request timeout is used to prevent indefinitely pending requests.

### 15.2 Visual Timer

The frontend updates the displayed timer approximately every 33 milliseconds during generation.

The elapsed time is interpolated using the browser's monotonic performance clock.

This provides smooth visual updates without requiring an HTTP request for every rendered frame.

### 15.3 Final Synchronization

When the backend reports a completed generation, the frontend stops interpolating the elapsed time.

The displayed value is replaced by the final execution duration when available.

### 15.4 Connection Recovery

If the backend becomes unavailable, the frontend reports an offline state and continues attempting to reconnect.

Polling is stopped when the overlay component is unmounted.

## 16. OBS Integration

The generation timer is available at:

```text
http://localhost:5173/overlay/generation
```

Recommended Browser Source configuration:

| Property | Value |
|---|---|
| Name | SAYAN Generation Timer |
| Width | 420 |
| Height | 140 |
| FPS | 30 |

Recommended position on a 1920 × 1080 canvas:

| Property | Value |
|---|---:|
| Position X | 1480 |
| Position Y | 20 |

The overlay can be combined with the hardware telemetry banner.

Hardware banner URL:

```text
http://localhost:5173/overlay?layout=banner
```

The generation timer operates independently of OBS recording controls.

For detailed OBS configuration, see the [OBS Integration Guide](obs-integration.md).

## 17. Running a Generation Benchmark

### 17.1 Start the Required Services

Start ComfyUI using the existing installation procedure.

Start the SAYAN backend:

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8005
```

Start the frontend:

```bash
cd ~/www/sayan-benchmark/frontend
pnpm dev
```

### 17.2 Verify Connectivity

```bash
curl -s http://localhost:8188/queue | jq
```

```bash
curl -s http://localhost:8005/api/comfyui/status | jq
```

### 17.3 Execute the Workflow

1. Open ComfyUI in the normal browser.
2. Prepare the desired workflow.
3. Open the SAYAN generation overlay.
4. Submit the workflow for execution.
5. Observe the automatic timer.
6. Wait for execution completion.
7. Record the final duration and cached node count.

### 17.4 Record Hardware Measurements

For persistent hardware performance measurements:

1. Create a manual benchmark in SAYAN Benchmark.
2. Start the benchmark recording.
3. Execute the ComfyUI workflow.
4. Wait for execution completion.
5. Stop the benchmark recording.
6. Review the hardware performance report.

The manual hardware benchmark and automatic generation timer are independent.

Their measured durations may differ.

## 18. Example Workloads

The monitoring service is workflow-independent and does not require model-specific integration.

Potential workloads include:

| Workload | Example |
|---|---|
| Text-to-image | FLUX |
| Image-to-image | FLUX or SDXL |
| Text-to-video | Wan 2.2 |
| Image-to-video | Wan 2.2 |
| Image upscaling | Compatible ComfyUI workflows |
| Custom processing | Other ComfyUI workflows |

These are supported use cases in principle.

Model-specific performance validation depends on the workflow and execution environment.

## 19. Troubleshooting

### 19.1 ComfyUI Is Offline

Verify the ComfyUI API:

```bash
curl -s http://localhost:8188/system_stats | jq
```

Check the execution queue:

```bash
curl -s http://localhost:8188/queue | jq
```

Verify that ComfyUI is listening on the expected port:

```bash
ss -ltnp | grep :8188
```

### 19.2 SAYAN Backend Is Unavailable

Check backend availability:

```bash
curl -s http://localhost:8005/api/health
```

Verify the backend listening port:

```bash
ss -ltnp | grep :8005
```

Restart the backend if necessary.

### 19.3 Timer Does Not Start

Possible causes include:

- ComfyUI is unavailable.
- The workflow has not started executing.
- The workflow is still pending in the queue.
- The execution completed between polling operations.
- The workflow reused cached outputs.
- The backend monitoring service is unavailable.

Inspect the queue and latest execution history.

### 19.4 Inspect Execution History

```bash
curl -s \
  'http://localhost:8188/history?max_items=1' \
  | jq '
    to_entries[] | {
      prompt_id: .key,
      status: .value.status
    }
  '
```

This command displays execution status and available history events without printing the complete workflow.

### 19.5 Timer Changes at Completion

This is expected.

Live elapsed time is estimated from execution detection.

The final value is calculated from ComfyUI history timestamps.

### 19.6 Unexpectedly Short Generation

Inspect the cached node count.

Verify that the intended generation nodes were executed.

Check whether the model was already loaded and whether the workflow reused previously generated outputs.

### 19.7 Timer Remains in Generating State

The monitoring service may still be waiting for the corresponding history entry.

Verify that the execution has completed and that its history entry is available.

The current implementation may remain in the generating state if the expected history entry never becomes available.

### 19.8 Monitor Status in the Terminal

```bash
watch -n 0.5 \
  'curl -s http://localhost:8005/api/comfyui/status | jq'
```

Press Ctrl+C to stop monitoring.

## 20. Validation

The following functionality has been validated during v0.3.0 development:

- ComfyUI HTTP API connectivity.
- Execution queue retrieval.
- Execution history retrieval.
- Generation completion detection.
- Execution timestamp extraction.
- Final duration calculation.
- Cached node count extraction.
- FastAPI status endpoint.
- Frontend timer rendering.
- OBS Browser Source integration.
- Automatic timer start and stop.

### Reference Image Generation Results

Two image generation executions were observed during integration development:

| Execution | Duration | Cached Nodes |
|---|---:|---:|
| Mortarion — Plan 1 | 3.469 seconds | 3 |
| Mortarion — Plan 2 | 3.373 seconds | 5 |

These measurements demonstrate successful execution history retrieval and duration calculation.

They are not controlled hardware performance comparisons.

The workflows and cache conditions may differ between executions.

### Pending Validation

- Long-running video generation timing.
- Consecutive queued executions.
- Execution interruption.
- Execution failure.
- Missing history entries.
- ComfyUI restart during execution.
- Backend restart during execution.
- Multiple short consecutive executions.
- Automated monitoring service unit tests.

## 21. Current Limitations

- Only one ComfyUI instance is monitored.
- The monitored API address is configured in the backend.
- Live elapsed time is estimated.
- Final duration depends on available execution history timestamps.
- Multiple short executions may be missed.
- Missing history entries may prevent generation finalization.
- Generation progress percentage is not available.
- Current node execution information is not available.
- Model and workflow metadata are not automatically extracted.
- Generation history is not persisted in SQLite.
- Automatic hardware benchmark recording is not implemented.
- Monitoring state is reset after connection failures.
- Generations completed during a disconnection may be missed.
- OBS recording is not automatically controlled.
- The application is intended for local use without authentication.

## 22. Future Improvements

Planned improvements include:

- Automatic hardware benchmark recording.
- Automatic benchmark creation for ComfyUI executions.
- Persistent generation history.
- Workflow and model identification.
- Automatic workload parameter extraction.
- Cold-start and warm-start benchmark profiles.
- Improved execution queue tracking.
- Improved handling of missing history entries.
- Generation progress monitoring.
- Multiple ComfyUI instance support.
- Automatic OBS recording control.
- Generation performance comparisons.
- Energy consumption analysis per generation.
- Automated AI benchmark profiles.

These improvements are candidates for future releases.

## 23. Related Documentation

- [Installation Guide](installation.md)
- [User Guide](user-guide.md)
- [System Architecture](architecture.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Gaming Integration](gaming.md)
- [OBS Integration](obs-integration.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.
