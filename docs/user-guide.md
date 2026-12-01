# User Guide

**SAYAN Benchmark — v0.3.0**

SAYAN Technology — AI Performance Lab

## 1. Introduction

SAYAN Benchmark is a local hardware monitoring and benchmarking application designed for AI and gaming workstations.

It allows users to monitor hardware performance, record workloads, analyze resource consumption and preserve benchmark results for future reference.

Supported use cases include image and video generation, large language model inference, music generation, text-to-speech, model training and general GPU-intensive workloads. Gaming recordings can be imported from MangoHud. Dedicated browser overlays provide hardware telemetry and automatic ComfyUI execution timing for OBS Studio.

SAYAN Benchmark observes workloads without directly controlling their execution.

## 2. Getting Started

Start the backend and frontend as described in the [Installation Guide](installation.md).

Open http://localhost:5173 in your browser.

| Section | Purpose |
|---|---|
| Monitoring | Observe real-time hardware performance |
| Benchmark | Configure and record a workload |
| Gaming | Import and analyze gaming recordings |
| Results | Explore and manage recorded hardware benchmarks |

The application header displays the current monitoring connection status. ComfyUI, MangoHud and OBS are optional integrations.

## 3. Live Monitoring

### Workstation Information

The application automatically detects the GPU model and memory capacity, CPU model, physical cores, logical threads, system memory capacity, operating system and workstation hostname.

Workstation profiles are stored locally and associated with benchmark sessions.

### Hardware Metrics

| Metric | Unit | Description |
|---|---|---|
| GPU Load | % | GPU utilization |
| VRAM Usage | GiB | Allocated GPU memory |
| GPU Temperature | °C | Current GPU temperature |
| GPU Power Draw | W | Current GPU power consumption |
| CPU Load | % | Overall CPU utilization |
| System Memory | GiB | Current system memory usage |
| GPU Clock | MHz | GPU operating frequency |
| CPU Frequency | MHz | Reported CPU operating frequency |

Hardware measurements are collected approximately once per second.

### Live Performance Charts

The monitoring dashboard displays recent GPU utilization, VRAM utilization and CPU utilization history. Live monitoring does not automatically create a persistent benchmark. Start a benchmark session to preserve measurements.

## 4. Creating a Benchmark

Open the Benchmark section.

| Field | Required | Description |
|---|---|---|
| Name | Yes | Descriptive benchmark name |
| Model | Yes | AI model or application being tested |
| Task | Yes | Type of workload |
| Parameters | JSON object | Workload configuration |
| Notes | No | Additional information |

### Benchmark Naming Convention

Recommended format:

```text
Hardware — Model — Task — Run Type
```

Examples:

```text
RTX 5090 — Wan 2.2 — I2V — Cold Start
RTX 5090 — Wan 2.2 — I2V — Warm Start
RTX 5090 — FLUX — Text to Image
RTX 5090 — Ollama — LLM Inference
RTX 5090 — ACE-Step — Music Generation
RTX 5090 — XTTS — Voice Generation
```

### Model and Task

Specify the model or application, including its version and quantization where possible (for example, Wan 2.2 14B FP8, FLUX, XTTS v2 or ACE-Step). Describe the task, such as Image to Video, Text to Video, Text to Image, LLM Inference, Music Generation or Text to Speech.

### Parameters

The Parameters field accepts a valid JSON object:

```json
{
  "engine": "ComfyUI",
  "run_type": "cold_start",
  "duration_seconds": 5,
  "batch_size": 1
}
```

Document model precision, output resolution, frame count, sampling steps, sampler, scheduler, seed, batch size, workflow version and optimization settings as applicable. In this example, duration_seconds describes the intended output video length, not measured execution time.

Parameters are stored as metadata and do not configure or execute the workload. An empty JSON object (`{}`) is also valid.

### Notes

Document relevant execution conditions, for example:

```text
First generation after starting ComfyUI.
Models were not loaded into GPU memory before execution.
No other GPU-intensive workloads were running.
```

## 5. Recording a Benchmark

### Before Recording

Prepare the workload before starting the benchmark. For ComfyUI, start the application, open the workflow, select the model, configure generation parameters, prepare inputs and verify that the workflow is ready.

Avoid including unrelated preparation time unless measuring the complete application startup process.

### Start Recording

Click **Start Benchmark**. The application creates a persistent benchmark session and starts recording hardware measurements. The recording panel displays recording status, elapsed time, GPU utilization, VRAM usage, temperature and power consumption.

### Execute the Workload

Immediately execute the prepared workload, for example by queuing a ComfyUI workflow, submitting an Ollama inference request, generating music with ACE-Step or generating speech with XTTS.

SAYAN Benchmark records hardware activity in the background.

### Stop Recording

When the workload completes, click **Stop Benchmark**. The backend calculates aggregated performance statistics when samples are available and stores the completed benchmark. The application opens the corresponding performance report.

Only one manual hardware benchmark session can be active at a time. The automatic ComfyUI timer does not start or stop this recorder.

## 6. Cold Start and Warm Start

### Cold Start

A Cold Start benchmark measures execution when required models are not already loaded by the AI application. It may include model loading, memory allocation, workload initialization, generation or inference and output processing. The application itself may already be running.

Restarting an application does not necessarily clear operating system filesystem caches. Document the initial conditions explicitly.

### Warm Start

A Warm Start benchmark measures execution after a previous run, when models, GPU memory allocations, cached resources or initialized components may remain available.

Ensure that the workload actually executes rather than simply returning cached output. For ComfyUI, record the cached node count and verify that the intended sampling nodes run. Changing the seed may trigger a new sampling operation.

### Full Startup

A Full Startup benchmark includes application or service initialization, model loading, execution and output production.

Cold Start, Warm Start, cached execution and Full Startup measurements should be clearly identified and not treated as equivalent. See the [Benchmark Methodology](benchmark-methodology.md).

## 7. Benchmark History

Open Results to access previously recorded hardware benchmarks. Gaming benchmarks are listed separately in Gaming.

The history displays benchmark name, model, task, creation date, duration, status and available actions.

### Search and Filtering

Use the search field to find benchmarks by name, model or task. Use the status filter to display a particular recording status.

### Benchmark Status

| Status | Description |
|---|---|
| Pending | Created but recording has not started |
| Running | Hardware measurements are being recorded |
| Completed | Recording finished successfully |
| Interrupted | Recording interrupted by backend shutdown or restart |
| Failed | Recording ended without sufficient data to produce a result |

### Editing and Deleting a Benchmark

Use Edit to modify the name or notes without changing recorded samples or statistics.

Use Delete and confirm the operation to permanently remove benchmark metadata, samples and aggregated statistics. The workstation profile is preserved. An active benchmark cannot be deleted.

## 8. Performance Reports

Select a benchmark in Results to open its detailed report. The session summary includes name, model, task, status, workstation configuration, duration, sample count and estimated GPU energy consumption when available.

### Performance Statistics

| Metric | Description |
|---|---|
| Peak VRAM | Highest recorded GPU memory usage |
| Peak RAM | Highest recorded system memory usage |
| Maximum Temperature | Highest recorded GPU temperature |
| Average GPU Utilization | Arithmetic mean of GPU utilization samples |
| Average CPU Utilization | Arithmetic mean of CPU utilization samples |
| Peak GPU Power | Highest recorded GPU power consumption |
| Average GPU Power | Arithmetic mean of GPU power samples |
| GPU Energy | Estimated energy consumed between recorded samples |

Peak values are the highest observed samples, not necessarily absolute hardware peaks.

### Historical Charts

Reports visualize GPU and CPU utilization, VRAM and system memory usage, GPU power and power limit, GPU temperature, GPU clock and CPU frequency. These charts help identify workload phases and resource utilization patterns.

### Interpreting GPU Utilization

High GPU utilization indicates active GPU processing. Low utilization may reflect model loading, CPU processing, memory transfers, storage operations, initialization, output encoding or waiting between stages. GPU utilization alone cannot identify a bottleneck.

### Interpreting VRAM Usage

Peak VRAM helps estimate observed memory requirements but may include allocations from other applications and the operating environment. Lower peak VRAM does not necessarily imply faster or more efficient execution.

### Interpreting GPU Energy Consumption

GPU energy is estimated by integrating sampled GPU power over time and is expressed in watt-hours (Wh). It excludes CPU, RAM, storage, cooling, power supply losses and peripherals. It is not total workstation electricity consumption.

## 9. Exporting Benchmark Data

### JSON Export

The hardware benchmark JSON export contains the schema version, application identification, benchmark metadata, workstation configuration, aggregated statistics when available and recorded samples. Use it for archiving, programmatic analysis, custom reporting and sharing structured results.

### CSV Export

CSV contains individual hardware samples in tabular format for spreadsheets, Python analysis, custom charts and statistical analysis.

### Exporting Results

Open Results or a hardware benchmark report and select JSON or CSV. Active sessions cannot be exported until recording stops. Review hostnames, hardware information, parameters and personal notes before sharing exported files publicly.

Gaming-specific export serialization is not available in v0.3.0. Retain original MangoHud CSV files and optional summary files for external analysis. ComfyUI timer results are not automatically persisted or exported.

## 10. Connection Recovery

### Browser Refresh

Recording is backend-controlled. Refreshing or closing the browser does not stop an active hardware benchmark while the backend remains operational. Reopening the interface synchronizes its state.

### Temporary Connection Loss

The Benchmark section displays a connection warning and disables Start and Stop until synchronization succeeds. Automatic reconnection attempts continue. A frontend connection failure does not necessarily mean the backend stopped recording.

### Backend Interruption

On restart, previously running hardware sessions are marked interrupted. Committed samples and historical charts remain available, and a new benchmark can be started. Interrupted sessions are not resumed automatically and do not receive reconstructed final statistics or duration.

### ComfyUI and Overlay Recovery

The generation overlay retries its status endpoint when the backend becomes unavailable. The backend also retries communication with ComfyUI independently of the hardware recorder. A disconnection resets ComfyUI tracking state; generations completed during the outage may be missed. The hardware overlay uses the monitoring WebSocket reconnection mechanism.

## 11. Terminal Dashboard

From the project root:

```bash
source .venv/bin/activate
python main.py
```

The terminal dashboard displays real-time hardware measurements independently of the web interface. Press Ctrl+C to exit. Persistent session management is provided through the web interface and REST API.

## 12. Recording with OBS Studio

SAYAN Benchmark can support AI workstation demonstrations, hardware performance videos, benchmark comparisons, AI workflow tutorials and technical product presentations.

### Browser Sources

Add the desired Browser Source in OBS Studio while the SAYAN backend and frontend are running.

| Source | URL | Width | Height |
|---|---|---:|---:|
| Full dashboard | http://localhost:5173 | 1920 | 1080 |
| Vertical telemetry | http://localhost:5173/overlay | 340 | 600 |
| Horizontal telemetry | http://localhost:5173/overlay?layout=horizontal | 1120 | 260 |
| Full HD telemetry banner | http://localhost:5173/overlay?layout=banner | 1920 | 200 |
| Generation timer | http://localhost:5173/overlay/generation | 420 | 140 |

Use 30 FPS as a starting point. Dedicated overlay routes have transparent document backgrounds and omit the standard navigation and footer. The full dashboard may require scrolling for detailed reports.

### Recommended Full HD Scene

For a 1920 × 1080 canvas, capture the workload application and position the telemetry banner at X=0, Y=880. Position the generation timer at X=1480, Y=20 using top-left alignment. On GNOME Wayland, the tested ComfyUI capture method uses Screen Capture (PipeWire).

### Recording Workflow

1. Present the workstation hardware and workflow.
2. Start OBS recording manually.
3. Start a manual hardware benchmark if persistent measurements are required.
4. Execute the workload and observe telemetry and automatic ComfyUI timing.
5. Stop the hardware benchmark when execution completes.
6. Present the final performance report and stop OBS recording.

OBS consumes system resources. Document its recording settings and consider separate runs without OBS for controlled performance comparisons. See the [OBS Integration Guide](obs-integration.md).

## 13. Best Practices

- Use consistent benchmark names and exact model versions.
- Document workload parameters, precision, cache conditions and run type.
- Minimize unrelated workloads and keep software, drivers and power limits consistent.
- Start manual recording immediately before execution and stop immediately afterward.
- Repeat important benchmarks to evaluate variability.
- Use comparable gaming scenes, resolutions, graphics settings and recording durations.
- Distinguish startup recordings from representative gameplay.
- Document OBS recording status.
- Export important hardware results and retain original gaming logs.
- Back up the local database regularly.

## 14. Current Limitations

SAYAN Benchmark v0.3.0 has the following operational limitations:

- One active manual hardware benchmark and one monitored NVIDIA GPU.
- Manual workload execution and hardware recording controls.
- Approximately one-second hardware sampling and estimated GPU-only energy consumption.
- No automatic resumption or final statistics reconstruction for interrupted sessions.
- Manual gaming CSV import; no live gaming FPS stream or gaming-specific export.
- Sample-based gaming statistics rather than per-frame analysis.
- No automatic duplicate gaming import detection.
- One monitored ComfyUI instance; live timing is estimated.
- Final ComfyUI duration depends on available history timestamps.
- Short consecutive generations may be missed; missing history may prevent finalization.
- No persistent ComfyUI execution history or automatic hardware recording synchronization.
- No automatic OBS recording control.
- No built-in benchmark comparison dashboard.
- No authentication or remote access management.

Automated AI benchmarks, advanced analytics and hardware comparisons are planned for future versions.

## 15. Gaming Benchmarks

### Prepare a Recording

Install and configure MangoHud for the game environment as described in the [Gaming Integration Guide](gaming.md). The default import directory is:

```text
~/Benchmarks/Gaming/
```

Create a completed CSV recording before importing it. Keep the corresponding summary CSV alongside the main recording when available. Automatic startup logging has been tested, but it may capture loading screens instead of representative gameplay. Manual logging behavior depends on the runtime and MangoHud version.

### Import a Recording

1. Open Gaming and open the import form.
2. Select the recording CSV (not the summary CSV).
3. Enter a descriptive benchmark name and game name.
4. Document resolution, graphics quality, upscaling, frame generation, capture type and notes as applicable.
5. Submit the import and open the resulting report.

The backend validates and imports the recording, creating a completed gaming benchmark with persistent samples and results. No manual hardware recorder session is required. The associated workstation profile describes the importing machine; original recording metadata is preserved separately.

### Gaming Performance Reports

The report provides average sampled FPS, peak sampled FPS, recording duration, sample count, FPS and frametime charts, source metadata, configuration and available native MangoHud summary values.

Average sampled FPS is the arithmetic mean of recorded FPS samples, not necessarily total frames divided by duration. Native minimum and percentile values retain their source meaning and should not automatically be treated as conventional 1% or 0.1% lows. Missing or zero hardware readings may reflect runtime limitations.

Use the Gaming history to locate and delete imported benchmarks. Deleting an imported benchmark removes its database records, not the original source CSV. Avoid importing the same recording repeatedly unless intentional.

## 16. Automatic ComfyUI Generation Timer

### Start Monitoring

Start ComfyUI, SAYAN Benchmark backend and frontend. The default monitored ComfyUI API is http://127.0.0.1:8188.

Open http://localhost:5173/overlay/generation in a browser or OBS Browser Source.

### Execute a Workflow

Prepare a workflow in the normal ComfyUI interface and click Run. The timer starts when the backend detects execution, updates during generation and stops when completion is detected. Pending queue time is not counted as execution time.

| Overlay label | Meaning |
|---|---|
| WAITING | No new generation detected |
| GENERATING | Workflow execution detected |
| COMPLETED | Workflow completed successfully |
| ERROR | Execution failed |
| INTERRUPTED | Execution interrupted |
| OFFLINE | Connection unavailable |

The completed duration and cached node count remain available until another generation is detected or the monitor resets.

### Interpret the Timer

Live timing is estimated from detection using monotonic clocks. When available, final execution duration is derived from ComfyUI history timestamps. The displayed value may adjust at completion. Millisecond display precision does not imply millisecond live accuracy. Missing timestamps can result in an unavailable duration or zero display; this does not prove instantaneous execution.

### Combine Timing and Hardware Recording

For a persistent AI benchmark, start the manual hardware recorder before clicking Run and stop it after execution finishes. Record the final ComfyUI duration and cached node count separately, for example in the benchmark notes. Manual recording duration includes the operator's start and stop intervals and may differ from ComfyUI execution duration.

### Troubleshooting

Check ComfyUI and SAYAN connectivity:

```bash
curl -s http://localhost:8188/queue
curl -s http://localhost:8005/api/health
curl -s http://localhost:8005/api/comfyui/status
```

If the timer remains in the generating state after execution ends, inspect the corresponding ComfyUI history entry. Very short workflows may finish between polling cycles. See the [ComfyUI Integration Guide](comfyui-integration.md) for detailed timing behavior and limitations.

## 17. Further Documentation

- [Installation Guide](installation.md)
- [System Architecture](architecture.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Gaming Integration](gaming.md)
- [OBS Integration](obs-integration.md)
- [ComfyUI Integration](comfyui-integration.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.
