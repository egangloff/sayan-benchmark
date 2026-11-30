# User Guide

**SAYAN Benchmark — v0.2.0**

SAYAN Technology — AI Performance Lab

## 1. Introduction

SAYAN Benchmark is a local hardware monitoring and benchmarking application designed for AI workstations.

It allows users to monitor hardware performance, record AI workloads, analyze resource consumption and preserve benchmark results for future reference.

The application can be used with a wide range of AI workloads, including:

- Image generation
- Video generation
- Large language model inference
- Music generation
- Text-to-speech generation
- Model training
- General GPU-intensive workloads

SAYAN Benchmark currently measures workloads without directly controlling their execution.

## 2. Getting Started

Start the backend and frontend as described in the [Installation Guide](installation.md).

Open the application in your browser:

http://localhost:5173

The main navigation provides three sections:

| Section | Purpose |
|---|---|
| Monitoring | Observe real-time hardware performance |
| Benchmark | Configure and record a workload |
| Results | Explore and manage recorded benchmarks |

The application header displays the current monitoring connection status.

## 3. Live Monitoring

The Monitoring section provides a real-time overview of the workstation.

### Workstation Information

The application automatically detects and displays:

- GPU model
- GPU memory capacity
- CPU model
- Physical CPU cores
- Logical CPU threads
- System memory capacity
- Operating system
- Workstation hostname

Workstation information is stored locally and associated with benchmark sessions.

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

The monitoring dashboard displays recent performance history, including:

- GPU utilization
- VRAM utilization
- CPU utilization

These charts provide a continuously updated overview of workstation activity.

Live monitoring does not automatically create a persistent benchmark.

To preserve measurements, start a benchmark session.

## 4. Creating a Benchmark

Open the Benchmark section.

The benchmark configuration form contains the following fields:

| Field | Required | Description |
|---|---|---|
| Name | Yes | Descriptive benchmark name |
| Model | Yes | AI model or application being tested |
| Task | Yes | Type of workload |
| Parameters | JSON object | Workload configuration |
| Notes | No | Additional information |

### Benchmark Naming Convention

A consistent naming convention makes historical results easier to identify.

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

These names are recommendations rather than mandatory requirements.

### Model

Specify the model or application being evaluated.

Examples:

```text
Wan 2.2 14B FP8
FLUX
XTTS v2
ACE-Step
```

Include the model version and quantization format whenever possible.

### Task

Describe the workload being performed.

Examples:

```text
Image to Video
Text to Video
Text to Image
LLM Inference
Music Generation
Text to Speech
```

### Parameters

The Parameters field accepts a valid JSON object.

Example:

```json
{
  "engine": "ComfyUI",
  "run_type": "cold_start",
  "duration_seconds": 5,
  "batch_size": 1
}
```

Additional parameters may include:

- Model precision
- Output resolution
- Number of frames
- Sampling steps
- Sampler
- Scheduler
- Seed
- Batch size
- Workflow version
- Optimization settings

Parameters are stored as benchmark metadata. They do not automatically configure or execute the AI workload.

An empty JSON object is also valid:

```json
{}
```

### Notes

Use the Notes field to document relevant execution conditions.

Example:

```text
First generation after starting ComfyUI.
Models were not loaded into GPU memory before execution.
No other GPU-intensive workloads were running.
```

Detailed notes improve benchmark reproducibility.

## 5. Recording a Benchmark

### Before Recording

Prepare the workload before starting the benchmark.

For example, when benchmarking ComfyUI:

1. Start ComfyUI.
2. Open the intended workflow.
3. Select the model.
4. Configure generation parameters.
5. Prepare input images or prompts.
6. Verify that the workload is ready to execute.

Avoid including unrelated preparation time unless the purpose of the benchmark is to measure the complete application startup process.

### Start Recording

Click **Start Benchmark**.

The application creates a persistent benchmark session and starts recording hardware measurements.

The recording panel displays:

- Recording status
- Elapsed time
- GPU utilization
- VRAM usage
- GPU temperature
- GPU power consumption

### Execute the Workload

Immediately after starting the benchmark, execute the prepared AI workload.

For example:

- Queue a ComfyUI workflow.
- Submit an Ollama inference request.
- Generate music using ACE-Step.
- Generate speech using XTTS.

SAYAN Benchmark records hardware activity in the background.

### Stop Recording

When the workload has completed, click **Stop Benchmark**.

The backend calculates aggregated performance statistics and stores the completed benchmark.

The application then opens the corresponding performance report.

Only one benchmark session can be active at a time.

## 6. Cold Start and Warm Start

### Cold Start

A Cold Start benchmark measures workload execution when the required models are not already loaded by the AI application.

It may include:

- Model loading
- Memory allocation
- Workload initialization
- AI generation or inference
- Output processing

The AI application itself may already be running.

### Warm Start

A Warm Start benchmark measures workload execution after a previous execution, when models or other reusable resources may remain loaded.

Warm Start measurements may benefit from:

- Models already loaded into memory
- Existing GPU memory allocations
- Cached resources
- Previously initialized execution components

Ensure that the workload actually executes rather than simply returning a cached output.

### Full Startup

A Full Startup benchmark includes application or service initialization.

This may include:

- Starting the AI service
- Initializing the execution environment
- Loading models
- Executing the workload
- Producing the final output

Cold Start, Warm Start and Full Startup results should be clearly identified and should not be treated as equivalent measurements.

See the [Benchmark Methodology](benchmark-methodology.md) for further details.

## 7. Benchmark History

Open the Results section to access previously recorded benchmarks.

The benchmark history displays:

- Benchmark name
- AI model
- Workload type
- Creation date
- Recorded duration
- Benchmark status
- Available actions

### Search and Filtering

Use the search field to find benchmarks by name, model or task.

Use the status filter to display benchmarks matching a specific recording status.

### Benchmark Status

| Status | Description |
|---|---|
| Pending | Benchmark created but recording has not started |
| Running | Hardware measurements are being recorded |
| Completed | Recording finished successfully |
| Interrupted | Recording was interrupted by a backend shutdown or restart |
| Failed | Recording ended without sufficient data to produce a result |

### Editing a Benchmark

Use the Edit action to modify:

- Benchmark name
- Benchmark notes

Recorded hardware samples and calculated performance statistics are not modified by this operation.

### Deleting a Benchmark

Use the Delete action and confirm the operation.

Deleting a benchmark permanently removes:

- Benchmark metadata
- Recorded hardware samples
- Aggregated performance statistics

The associated workstation profile is preserved.

An active benchmark cannot be deleted.

## 8. Performance Reports

Select a benchmark from the Results section to open its detailed performance report.

### Session Summary

The report displays:

- Benchmark name
- Model and workload type
- Recording status
- Workstation configuration
- Benchmark duration
- Number of recorded samples
- Estimated GPU energy consumption

### Performance Statistics

| Metric | Description |
|---|---|
| Peak VRAM | Highest recorded GPU memory usage |
| Peak RAM | Highest recorded system memory usage |
| Maximum Temperature | Highest recorded GPU temperature |
| Average GPU Utilization | Arithmetic mean of recorded GPU utilization |
| Average CPU Utilization | Arithmetic mean of recorded CPU utilization |
| Peak GPU Power | Highest recorded GPU power consumption |
| Average GPU Power | Arithmetic mean of recorded GPU power measurements |
| GPU Energy | Estimated energy consumed between recorded samples |

Peak values represent the highest observed samples, not necessarily the absolute hardware peaks during execution.

### Historical Charts

Performance reports provide historical charts for:

- GPU and CPU utilization
- VRAM and system memory usage
- GPU power consumption and power limit
- GPU temperature
- GPU clock frequency
- CPU frequency

These charts help identify different workload phases and resource utilization patterns.

### Interpreting GPU Utilization

High GPU utilization indicates that the GPU is actively processing work.

Low GPU utilization may be associated with:

- Model loading
- CPU-side processing
- Memory transfers
- Storage operations
- Workload initialization
- Output encoding
- Waiting between execution stages

GPU utilization alone is not sufficient to identify a performance bottleneck.

Other hardware metrics and workload-specific information should also be considered.

### Interpreting VRAM Usage

Peak VRAM usage helps estimate the GPU memory requirements observed during a workload.

However, recorded VRAM usage may also include memory allocated by other applications and the operating environment.

A workload with lower peak VRAM usage is not necessarily faster or more efficient.

### Interpreting GPU Energy Consumption

GPU energy consumption is estimated by integrating recorded GPU power measurements over time.

The result is expressed in watt-hours (Wh).

This measurement does not include:

- CPU energy consumption
- System memory energy consumption
- Storage devices
- Cooling systems
- Power supply losses
- External peripherals

It must not be interpreted as total workstation electricity consumption.

## 9. Exporting Benchmark Data

SAYAN Benchmark supports two export formats.

### JSON Export

The JSON export provides a structured benchmark report containing:

- Export schema version
- Application identification
- Benchmark metadata
- Workstation configuration
- Aggregated performance statistics, when available
- Recorded hardware samples

JSON is recommended for:

- Benchmark archiving
- Programmatic analysis
- Custom reporting tools
- Future data processing
- Sharing structured performance results

### CSV Export

The CSV export contains recorded hardware samples in tabular format.

CSV is recommended for:

- Spreadsheet applications
- Python data analysis
- Custom charts
- Statistical analysis
- External reporting tools

### Exporting Results

Open the Results section or an individual benchmark report.

Select the desired JSON or CSV export action.

Active benchmark sessions cannot be exported until recording has stopped.

Exported files may contain workstation hostnames, hardware information, benchmark parameters and personal notes. Review their contents before sharing them publicly.

## 10. Connection Recovery

### Browser Refresh

Benchmark recording is managed by the backend.

Refreshing or closing the browser does not stop an active benchmark while the backend remains operational.

When the web interface is reopened, it automatically synchronizes with the backend recording state.

### Temporary Connection Loss

If the frontend loses its connection to the backend, the Benchmark section displays a connection warning.

Start and Stop controls are temporarily disabled until the recording state can be synchronized.

The application automatically attempts to reconnect.

When the connection is restored, the warning disappears and the current benchmark state is retrieved.

A frontend connection failure does not necessarily mean that the backend has stopped recording.

### Backend Interruption

If the backend stops during an active benchmark, recording is interrupted.

When the backend restarts:

- The previous running session is marked as interrupted.
- Previously committed hardware samples are preserved.
- The interrupted session remains available in benchmark history.
- Historical charts remain available for recorded samples.
- A new benchmark can be started.

Interrupted sessions do not currently resume automatically.

They do not generate final aggregated performance statistics or a final recording duration.

## 11. Terminal Dashboard

SAYAN Benchmark also provides a terminal-based monitoring interface.

From the project root:

```bash
source .venv/bin/activate
python main.py
```

The terminal dashboard displays real-time hardware measurements without requiring the web interface.

Press `Ctrl+C` to exit.

Persistent benchmark session management is currently provided through the web interface and REST API.

## 12. Recording with OBS Studio

The SAYAN Benchmark web dashboard is designed to support desktop screen recording.

It can be used to create:

- AI workstation demonstrations
- Hardware performance videos
- Benchmark comparisons
- AI workflow tutorials
- Technical product presentations

### Browser Source

In OBS Studio, add a Browser Source using the following configuration:

| Setting | Recommended Value |
|---|---|
| URL | http://localhost:5173 |
| Width | 1920 |
| Height | 1080 |
| Frame Rate | 30 FPS |

The Monitoring and Benchmark views are designed to fit a desktop viewport.

Detailed performance reports may require scrolling.

### Recording Workflow

A typical benchmark video may include:

1. Workstation hardware presentation.
2. AI model and workflow presentation.
3. Benchmark recording start.
4. AI workload execution.
5. Live hardware monitoring.
6. Benchmark completion.
7. Final performance report.

OBS Studio itself consumes system resources. Record its configuration in the benchmark notes when capturing performance measurements.

For controlled performance comparisons, consider running separate benchmarks without OBS recording.

## 13. Best Practices

For reliable and reproducible benchmark results:

- Use consistent benchmark naming conventions.
- Record exact model versions and precision formats.
- Document all relevant workload parameters.
- Distinguish Cold Start and Warm Start measurements.
- Minimize unrelated background workloads.
- Keep software and driver configurations consistent.
- Avoid changing hardware power limits between comparable runs.
- Start recording immediately before workload execution.
- Stop recording immediately after workload completion.
- Repeat important benchmarks to evaluate variability.
- Export important benchmark results.
- Back up the local database regularly.

## 14. Current Limitations

SAYAN Benchmark v0.2.0 has the following operational limitations:

- One active benchmark session at a time.
- Single NVIDIA GPU monitoring.
- Manual workload execution.
- Manual benchmark start and stop controls.
- Approximately one-second hardware sampling.
- Estimated GPU-only energy consumption.
- No automatic resumption of interrupted sessions.
- No final aggregated statistics for interrupted sessions.
- No built-in benchmark comparison dashboard.
- No automatic AI workload execution.
- No authentication or remote access management.

Advanced analytics, hardware comparisons and automated benchmark execution are planned for future versions.

## 15. Further Documentation

- [Installation Guide](installation.md)
- [System Architecture](architecture.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — All rights reserved.