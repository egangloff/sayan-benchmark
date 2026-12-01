# Benchmark Methodology

**SAYAN Benchmark — v0.3.0**

SAYAN Technology — AI Performance Lab

## 1. Purpose

This document defines the methodology used by SAYAN Benchmark to measure, analyze and compare AI and gaming workstation performance.

The objectives are to provide:

- Reproducible performance measurements.
- Transparent testing procedures.
- Consistent workload definitions.
- Reliable hardware utilization measurements.
- Meaningful energy consumption estimates.
- Comparable benchmark results.
- Documented testing conditions.

SAYAN Benchmark measures hardware behavior during workload execution rather than relying exclusively on theoretical hardware specifications.

This methodology is an initial framework and will evolve as additional AI workloads and hardware configurations are validated.

## 2. Benchmark Scope

SAYAN Benchmark is designed to evaluate real-world AI workloads and imported gaming performance recordings.

Supported measurement scenarios include:

| Workload | Example Application |
|---|---|
| Image generation | FLUX, Stable Diffusion |
| Video generation | Wan 2.2 |
| Large language model inference | Ollama |
| Music generation | ACE-Step |
| Voice generation | XTTS |
| Model training | PyTorch-based workflows |
| Custom GPU workloads | User-defined applications |
| Gaming | MangoHud CSV recordings |

The current implementation records hardware performance independently of the application executing the workload.

ComfyUI execution timing is monitored automatically through its HTTP API. Gaming recordings are imported from MangoHud. Direct workload execution and automatic synchronization of hardware recording with AI execution remain future work.

## 3. Measurement Principles

All benchmark results should follow these principles.

### Reproducibility

A benchmark must include sufficient information to reproduce the workload under comparable conditions.

### Transparency

Hardware configuration, software versions, workload parameters and measurement limitations must be documented.

### Consistency

Comparable benchmarks should use equivalent execution conditions and measurement boundaries.

### Independence

Manual hardware benchmark recording is performed independently of the monitored AI application. Gaming measurements originate from MangoHud; ComfyUI final timing originates from application history. Each source and measurement boundary must be identified.

### Accuracy

Measurements must be interpreted according to their sampling frequency, hardware sensor capabilities and calculation methods.

### Fairness

Hardware comparisons must avoid undocumented changes in model quality, workload complexity, optimization settings or execution conditions.

## 4. Hardware Configuration

Each benchmark is associated with a detected workstation profile.

Automatically recorded hardware information includes:

- Workstation hostname
- GPU model
- GPU memory capacity
- CPU model
- Physical CPU cores
- Logical CPU threads
- System memory capacity
- Operating system

Additional hardware information should be documented manually when relevant:

- GPU manufacturer and model variant
- Motherboard
- Memory type and frequency
- Storage device
- Power supply
- Cooling configuration
- GPU driver version
- GPU power limit
- GPU overclocking or undervolting settings
- CPU power configuration
- Ambient temperature

These additional properties are not all detected automatically in v0.3.0.

For gaming imports, distinguish the importing workstation profile from the original recording hardware metadata. They may describe different machines. Verify the actual test hardware before publishing results.

## 5. Reference Workstation

The initial SAYAN Technology reference workstation is the SAYAN AI Station.

| Component | Specification |
|---|---|
| GPU | NVIDIA GeForce RTX 5090 |
| VRAM | 32 GB |
| GPU Power Limit | 600 W (reference configuration; verify per run) |
| CPU | Intel Core i7-14700K |
| Physical CPU Cores | 20 |
| Logical CPU Threads | 28 |
| System Memory | 64 GB DDR5 |
| Operating System | Ubuntu 24.04.5 LTS |

Nominal hardware capacities may differ slightly from the usable capacities reported by the operating system and hardware monitoring libraries.

This workstation serves as the initial development and validation platform.

It does not represent a universal performance baseline for all AI workloads.

## 6. Software Configuration

Software configuration can significantly influence AI performance.

The following information should be recorded whenever applicable:

- Operating system version
- NVIDIA driver version
- CUDA runtime version
- Python version
- PyTorch version
- AI application version
- Model version
- Model precision
- Quantization format
- Attention implementation
- Memory optimization settings
- Workflow version
- Custom node versions

Software versions should remain consistent when comparing hardware configurations unless the software configuration itself is the subject of the benchmark.

For gaming, additionally document game build, graphics API, operating system and kernel, Proton or Wine version where applicable, MangoHud version, graphics driver, resolution, graphics preset, ray tracing, upscaling mode, frame generation, VSync and frame rate limits.

## 7. Benchmark Categories

### 7.1 Cold Start

A Cold Start benchmark measures workload execution when the required models are not already loaded by the AI application.

The application may already be running and configured.

The measured interval may include:

- Model loading
- GPU memory allocation
- Workload initialization
- AI generation or inference
- Output processing
- Output file creation

The benchmark does not normally include:

- Operating system startup
- Manual workflow configuration
- Prompt preparation
- Model downloads
- User interaction before execution

Cold Start does not necessarily mean that operating system file caches are empty.

The model loading state and relevant cache conditions should be documented.

### 7.2 Warm Start

A Warm Start benchmark measures workload execution after a previous execution, when reusable resources may remain initialized.

Potential advantages include:

- Models already loaded into memory
- Existing GPU memory allocations
- Initialized execution components
- Cached model files
- Reusable runtime resources

The workload must actually execute.

A previously generated output returned directly from an application cache is not considered a valid Warm Start generation benchmark.

When necessary, change the seed or invalidate the relevant execution cache while keeping workload complexity comparable.

### 7.3 Full Startup

A Full Startup benchmark measures the complete operational startup process.

The measured interval may include:

- AI service activation
- Runtime initialization
- Model loading
- Workload execution
- Output processing

The exact starting and stopping conditions must be documented.

Manual configuration time should be excluded from controlled hardware comparisons or explicitly identified when included.

### 7.4 Sustained Workload

A Sustained Workload benchmark measures hardware behavior during repeated or continuous execution.

This category is useful for evaluating:

- Thermal stability
- Sustained GPU utilization
- Long-duration power consumption
- Memory behavior
- Performance consistency
- Potential thermal or power-related throttling

The workload duration and number of iterations must be documented.

### 7.5 Idle Baseline

An Idle Baseline benchmark measures workstation activity without an intentionally active AI workload.

It can help establish:

- Baseline GPU power consumption
- Baseline memory usage
- Idle GPU temperature
- Background CPU activity

Idle measurements should not be interpreted as AI workload performance results.

### 7.6 Gaming Startup and Gameplay

Startup recordings include application initialization, loading screens and potentially shader compilation. They must be labeled separately from representative gameplay recordings.

A gameplay benchmark should use a repeatable route, replay or built-in benchmark with defined start and end conditions. Record the scene, duration, settings and relevant cache conditions. Do not compare a startup capture with a gameplay capture as if they measure the same workload.

## 8. Benchmark Preparation

Before starting a controlled benchmark:

1. Verify that the workstation is operating normally.
2. Confirm the intended hardware configuration.
3. Verify the GPU driver and AI runtime.
4. Prepare the AI application and workflow.
5. Configure the intended model and parameters.
6. Prepare all required input files.
7. Disable or document unrelated GPU-intensive applications.
8. Confirm the intended Cold Start or Warm Start condition.
9. Record relevant environmental and software information.
10. Verify that SAYAN Benchmark is connected to the backend.

Avoid modifying workload parameters after recording has started unless the benchmark explicitly evaluates interactive usage.

## 9. Benchmark Execution Protocol

### Step 1 — Configure the Benchmark

Create a benchmark with:

- Descriptive name
- AI model
- Workload type
- JSON parameters
- Relevant execution notes

### Step 2 — Prepare the Workload

The AI application must be ready to execute.

For example, a ComfyUI workflow should already be configured with the required models, input images and generation settings.

### Step 3 — Start Recording

Click **Start Benchmark** in SAYAN Benchmark.

### Step 4 — Execute the Workload

Immediately launch the prepared workload.

For ComfyUI, submit the workflow to the execution queue.

### Step 5 — Wait for Completion

Allow the workload to finish without introducing unrelated activity.

The workload completion condition should be defined before testing.

For generation workloads, completion normally means that the intended output has been generated and saved.

### Step 6 — Stop Recording

Click **Stop Benchmark** immediately after workload completion.

### Step 7 — Review Results

Verify:

- Benchmark status
- Recording duration
- Number of recorded samples
- Historical performance charts
- Aggregated performance statistics
- Output validity

### Step 8 — Export Results

Export the benchmark as JSON for complete structured archiving.

CSV may also be exported for external statistical analysis.

## 10. Measurement Boundaries

SAYAN Benchmark v0.3.0 uses manual recording controls for persistent hardware benchmarks. ComfyUI execution timing is monitored automatically and independently.

The measured duration includes the interval between the backend recording start and stop operations.

Consequently, the recorded duration may include a small amount of user interaction time before workload execution and after workload completion.

This limitation must be considered when comparing short workloads.

Application-reported execution times may be recorded separately when available.

The following measurements must not be treated as interchangeable:

| Measurement | Definition |
|---|---|
| Benchmark Duration | Complete SAYAN Benchmark recording interval |
| Application Execution Time | Duration reported by the AI application |
| Model Loading Time | Time required to initialize or load model resources |
| Inference Time | Time spent performing the intended inference operation |
| Output Processing Time | Time required to process, encode or save the output |

### 10.1 ComfyUI Timing

The live timer starts when the backend detects a running prompt through queue polling. It uses a monotonic clock and is therefore an estimate; polling delay, HTTP latency and scheduling affect its accuracy.

When execution history provides valid start and terminal timestamps, the final duration is calculated as:

```text
Execution duration (seconds) = (Terminal timestamp - Start timestamp) / 1000
```

ComfyUI timestamps are expressed in milliseconds. The final duration describes the application-reported execution interval, not queue waiting time or manual preparation. Millisecond display precision does not imply millisecond measurement accuracy.

Record the prompt identifier, final status, duration and cached node count. Verify that the intended generation actually executed. A cached node count is contextual information, not a measure of computation saved or model residency.

If timestamps are missing, the final duration is unavailable; a zero timer display is not evidence of instantaneous execution. Failed and interrupted workflows must not be counted as successful generations.

The timer does not automatically persist generation history or start and stop hardware recording. Manually recorded hardware energy and duration may cover a different interval from the ComfyUI execution duration. Do not combine them into an execution-specific efficiency claim without documenting the boundaries.

### 10.2 Gaming Timing

MangoHud elapsed timestamps are normalized from nanoseconds to seconds. Imported duration is the final elapsed timestamp. This is the recording timeline, not necessarily time spent in active gameplay.

The original recording interval, capture method and any loading or menu activity must be documented.

## 11. Hardware Sampling

Hardware metrics are collected approximately once per second.

The actual sampling interval includes:

- Hardware monitoring operations
- Database recording operations
- Background task scheduling
- Configured collection delay

Each sample contains a timestamp and elapsed recording time.

The actual elapsed time between samples is used for energy integration.

### Sampling Limitations

A one-second sampling interval may not capture:

- Short GPU utilization spikes
- Brief power consumption peaks
- Rapid memory allocation changes
- Short CPU activity bursts
- Transient frequency changes

Recorded peak values represent the highest observed measurements.

They should not be described as guaranteed absolute hardware peaks.

Very short workloads may require a higher sampling frequency or automated repeated execution to produce meaningful results.

Gaming sampling is controlled by MangoHud, independently of the approximately one-second SAYAN hardware collector. The tested configuration uses a 100 ms logging interval. Actual sample spacing may vary. A sampled FPS log is not a complete per-frame trace.

## 12. Performance Metrics

### 12.1 Benchmark Duration

Unit: seconds.

The completed recording duration is calculated using a monotonic clock.

This prevents system clock adjustments from affecting elapsed recording measurements.

### 12.2 GPU Utilization

Unit: percent.

GPU utilization represents the activity reported by NVIDIA NVML.

Average GPU utilization is calculated from recorded samples.

GPU utilization should not be interpreted directly as computational efficiency or percentage of theoretical GPU performance.

### 12.3 Peak VRAM Usage

Unit: GiB.

Peak VRAM usage represents the highest recorded GPU memory allocation during the benchmark.

It includes memory allocated by the monitored workload and other GPU processes.

### 12.4 CPU Utilization

Unit: percent.

CPU utilization represents overall system CPU activity.

It is not limited to the monitored AI application.

### 12.5 Peak System Memory Usage

Unit: GiB.

Peak system memory usage represents the highest recorded system memory usage during the benchmark.

It may include memory consumed by background applications and operating system activity.

### 12.6 Maximum GPU Temperature

Unit: degrees Celsius.

Maximum GPU temperature represents the highest observed GPU temperature during recording.

Temperature comparisons should consider:

- Ambient temperature
- Cooling configuration
- Initial GPU temperature
- Workload duration
- Fan configuration
- GPU power settings

### 12.7 GPU Power Consumption

Unit: watts.

GPU power consumption is obtained from NVIDIA NVML.

The exact measurement scope depends on the GPU and its supported power sensors.

The benchmark records:

- Current GPU power
- GPU power limit
- Peak observed GPU power
- Average recorded GPU power

### 12.8 Clock Frequencies

Unit: megahertz.

GPU and CPU clock frequencies are recorded for historical analysis.

Clock frequency changes may help identify different workload phases, power management behavior or potential performance limitations.

Frequency measurements alone are not sufficient to diagnose thermal throttling.

### 12.9 Gaming FPS and Frametime

FPS is reported in frames per second. Frametime is reported in milliseconds.

Average sampled FPS is calculated as:

```text
Average sampled FPS = Sum of imported FPS samples / Sample count
```

Peak sampled FPS is the maximum imported FPS value. Neither statistic necessarily represents the true frame-count-based average or absolute peak across all rendered frames.

Frametime charts help reveal fluctuations and potential stutter, but sampled values may miss brief events. Native MangoHud summary values are preserved separately with their original labels. Do not reinterpret native minimum or percentile values as conventional 1% or 0.1% lows without verifying their calculation method.

Zero or missing GPU telemetry in an external recording may indicate unavailable instrumentation rather than zero hardware activity. Investigate discrepancies between native summary values and sampled statistics; do not silently substitute one for the other.

## 13. GPU Energy Consumption

SAYAN Benchmark estimates GPU energy consumption using trapezoidal integration between consecutive recorded power measurements.

For each consecutive sample pair:

```text
Interval Energy (Wh) =
    ((Previous Power + Current Power) / 2)
    × Elapsed Time Difference (seconds)
    / 3600
```

Total estimated GPU energy is calculated as the sum of all interval energy values.

### Example

A GPU operating at a constant power of 500 W for 300 seconds would consume approximately:

```text
Energy = 500 × 300 / 3600

Energy = 41.67 Wh
```

Equivalent energy in kilowatt-hours:

```text
41.67 Wh = 0.04167 kWh
```

This is an illustrative calculation, not a measured benchmark result.

### Energy Measurement Boundaries

Energy integration covers the interval between the first and last recorded samples.

Energy consumed before the first sample or after the last sample is not included.

A benchmark containing fewer than two samples does not provide a meaningful integration interval.

### GPU Energy vs. Workstation Energy

GPU energy consumption must not be confused with total workstation electricity consumption.

The current measurement excludes:

- CPU energy consumption
- System memory energy consumption
- Storage devices
- Motherboard components
- Cooling systems
- Power supply conversion losses
- External peripherals

An external power meter is required to measure total workstation electricity consumption at the power outlet.

## 14. Performance Efficiency Indicators

The following indicators are proposed for future SAYAN Benchmark analytics.

They are not currently calculated automatically in v0.3.0.

### Workload Throughput

```text
Throughput = Completed Work Units / Execution Time
```

Possible units include:

- Images per minute
- Generated video frames per second
- Tokens per second
- Audio seconds per execution second

### Energy per Work Unit

```text
Energy per Work Unit =
    Estimated GPU Energy / Completed Work Units
```

Possible units include:

- Wh per image
- Wh per generated video second
- Wh per 1,000 generated tokens
- Wh per generated audio minute

### Energy Efficiency

```text
Energy Efficiency =
    Completed Work Units / Estimated GPU Energy
```

### Performance-to-Cost Ratio

```text
Performance-to-Cost Ratio =
    Workload Throughput / Hardware Acquisition Cost
```

Hardware cost comparisons must use consistent currency, tax treatment, acquisition conditions and hardware scope.

### Real-Time Factor

For audio and video generation:

```text
Real-Time Factor =
    Execution Duration / Generated Media Duration
```

A real-time factor of 1 means that one second of media requires one second of execution.

A lower value indicates faster generation relative to the output duration.

These indicators should only be compared between equivalent workloads and output quality settings.

## 15. Repeated Measurements

A single benchmark provides an individual performance observation.

It does not establish the complete performance characteristics of a workstation.

For controlled comparisons, the following procedure is recommended:

- Perform at least three valid runs per benchmark condition.
- Prefer five or more runs when practical.
- Record each run independently.
- Report the median execution duration.
- Report minimum and maximum observed durations.
- Document significant performance variations.
- Investigate failed or abnormal runs.
- Preserve original benchmark exports.

Cold Start and Warm Start runs must be analyzed separately.

For repeated Cold Start measurements, restore the defined unloaded model condition before each run.

Do not discard unfavorable results without documenting the reason.

These statistical procedures are currently performed manually or through external analysis tools.

## 16. Benchmark Comparability

Two benchmarks are directly comparable only when their workload definitions and execution conditions are sufficiently equivalent.

Important comparison criteria include:

| Category | Required Information |
|---|---|
| Model | Model name and version |
| Precision | FP32, FP16, BF16, FP8 or quantization format |
| Workload | Equivalent task and complexity |
| Input | Equivalent input data |
| Output | Equivalent resolution, duration and quality settings |
| Runtime | Application and runtime versions |
| Optimization | Attention and memory optimization settings |
| Execution State | Cold Start or Warm Start |
| Power Configuration | Documented power limits |
| Recording | Equivalent start and stop boundaries |

Changing model precision or generation settings may produce a useful optimization benchmark.

However, such a result must not be presented as a pure hardware performance comparison.

A faster result is not necessarily better if it produces lower-quality output or performs less computational work.

## 17. Workload-Specific Benchmark Profiles

The following profiles define recommended metadata for future reference benchmarks.

They are proposed templates, not validated performance results.

### 17.1 Image Generation — FLUX

Recommended parameters:

```json
{
  "engine": "ComfyUI",
  "model": "FLUX",
  "task": "text_to_image",
  "run_type": "warm_start",
  "width": 1024,
  "height": 1024,
  "batch_size": 1,
  "steps": 20,
  "seed": 42
}
```

Additional information:

- Exact model variant
- Model precision
- Sampler
- Scheduler
- Guidance settings
- Prompt
- Workflow version

Recommended performance indicators:

- Generation duration
- Images per minute
- Peak VRAM usage
- Estimated GPU energy per image

### 17.2 Video Generation — Wan 2.2

Recommended parameters:

```json
{
  "engine": "ComfyUI",
  "model": "Wan 2.2 14B FP8",
  "task": "image_to_video",
  "run_type": "cold_start",
  "duration_seconds": 5,
  "batch_size": 1
}
```

Additional information:

- Exact model files
- Input image
- Output resolution
- Frame count
- Frame rate
- Sampling steps
- Sampler
- Scheduler
- Seed
- Workflow version
- Video encoding settings
- Memory optimization settings

Recommended performance indicators:

- Total generation duration
- Generated frames per execution second
- Execution time per generated video second
- Peak VRAM usage
- Estimated GPU energy per generated video second

### 17.3 Large Language Model Inference — Ollama

Recommended metadata:

- Model name and version
- Quantization format
- Context size
- Input token count
- Output token count
- Prompt
- Sampling parameters
- GPU offloading configuration
- Number of concurrent requests

Recommended performance indicators:

- Time to first token
- Prompt processing throughput
- Generation tokens per second
- Total inference duration
- Peak VRAM usage
- Estimated GPU energy per 1,000 generated tokens

Token counts and inference-specific timing must currently be obtained from the AI application.

### 17.4 Music Generation — ACE-Step

Recommended metadata:

- Model version
- Generation duration
- Sampling steps
- Seed
- Prompt
- Lyrics
- Output format
- Runtime configuration

Recommended performance indicators:

- Generation duration
- Real-time factor
- Peak VRAM usage
- Estimated GPU energy per generated audio minute

### 17.5 Voice Generation — XTTS

Recommended metadata:

- Model version
- Language
- Input text
- Input text length
- Reference voice configuration
- Generated audio duration
- Runtime configuration

Recommended performance indicators:

- Generation duration
- Real-time factor
- Peak VRAM usage
- Estimated GPU energy per generated audio minute

Reference voice files should only be used and shared with appropriate authorization.

### 17.6 Gaming — MangoHud

Recommended metadata:

```json
{
  "resolution": "1920x1080",
  "quality": "Ultra",
  "upscaling": "off",
  "frame_generation": "off",
  "capture_type": "gameplay"
}
```

These values are illustrative, not a validated game configuration. Record the exact game version, scene or route, graphics API, ray tracing, frame rate limit, VSync, runtime versions, recording interval and capture duration.

Prepare a repeatable gameplay sequence, start MangoHud logging at the defined boundary, execute the sequence, stop logging, and import the resulting CSV through the Gaming dashboard. Use a capture method verified in the target runtime; automatic startup logging is not a substitute for a gameplay capture.

Review the FPS and frametime charts, sample count, duration, native summary and original hardware metadata. Preserve the original CSV and companion summary file when available.

Recommended indicators are average sampled FPS, peak sampled FPS, frametime behavior and native summary metrics with verified definitions. Repeat equivalent captures and report variability. Gaming-specific exports and live FPS streaming are not implemented in this release.

## 18. Screen Recording and Monitoring Overhead

SAYAN Benchmark can be used alongside OBS Studio to produce technical demonstrations and benchmark videos.

Screen recording may introduce additional resource consumption.

Potential effects include:

- Increased GPU utilization
- Increased VRAM usage
- Increased CPU utilization
- Video encoding activity
- Additional storage operations
- Increased system power consumption

When recording a benchmark video, document:

- OBS version
- Recording resolution
- Recording frame rate
- Video encoder
- Recording format
- Relevant encoder settings

For controlled hardware comparisons, benchmarks without screen recording are recommended.

Demonstration benchmarks and controlled performance benchmarks should be identified separately when their execution conditions differ.

Dedicated OBS hardware and generation overlays are available in v0.3.0. Document whether these overlays, browser sources, preview rendering and screen capture were active. Keep OBS configuration and recording state consistent across comparison runs. Monitoring and browser rendering also have overhead even when video recording is disabled.

## 19. Benchmark Validation

A benchmark should be considered valid when:

- The intended workload completed successfully.
- The generated output meets the defined requirements.
- The benchmark recording completed successfully.
- The recorded samples cover the intended execution interval.
- The hardware configuration is documented.
- The workload parameters are documented.
- No unexpected background workload materially affected the result.
- Relevant anomalies are documented.

A completed SAYAN Benchmark session does not automatically guarantee that the AI workload itself completed successfully.

Workload success must currently be verified by the user.

### Invalid or Interrupted Benchmarks

Interrupted benchmarks should not be included in completed workload performance comparisons.

Their recorded samples may still be useful for:

- Troubleshooting
- Failure analysis
- Thermal behavior analysis
- Memory allocation analysis
- System stability investigation

Interrupted sessions preserve previously committed hardware samples but do not contain final aggregated performance statistics.

### Integration Validation

ComfyUI image generation timing and MangoHud CSV import have been functionally validated during development. The observed image execution durations and the imported game startup capture demonstrate integration behavior, not controlled comparative performance.

Representative gameplay, long-running video timing and integration interruption edge cases require further validation. For gaming, successful import alone does not establish a valid gameplay benchmark. For ComfyUI, successful timer completion alone does not establish output quality or reproducibility.

## 20. Result Archiving

Important benchmark results should be archived using the JSON export format.

A complete benchmark archive may include:

```text
benchmark-archive/
├── benchmark.json
├── samples.csv
├── workflow.json
├── parameters.json
├── environment.txt
├── notes.md
└── output/
```

The additional files are manually maintained and are not automatically generated by SAYAN Benchmark v0.3.0.

Where practical, preserve:

- Exact workflow configuration
- Model identifiers
- Input files
- Output files
- Software versions
- Driver information
- Benchmark exports

Model and input files should only be redistributed when their respective licenses and permissions allow it.

For gaming, archive the original MangoHud CSV, companion summary (if present), capture metadata and game settings. The standard hardware JSON/CSV export does not serialize gaming-specific results in v0.3.0.

For ComfyUI, manually preserve the prompt identifier, final status, execution duration, cached node count and relevant history events alongside the workflow and hardware benchmark export. Review workflow metadata for private information before sharing.

## 21. Publishing Benchmark Results

Published SAYAN Technology benchmark reports should include:

- Workstation configuration
- Benchmark application version
- AI application and model version, or game version and graphics settings
- Workload definition and measurement source
- Execution conditions
- Number of valid runs
- Performance results
- Energy measurement scope
- Relevant limitations
- Testing date

The distinction between measured values, calculated estimates and theoretical specifications must remain clear.

Benchmark results must not be generalized beyond the tested conditions without supporting evidence.

## 22. Benchmark Naming Convention

Recommended format:

```text
Hardware — Model — Task — Run Type
```

Examples:

```text
RTX 5090 — Wan 2.2 — I2V — Cold Start
RTX 5090 — Wan 2.2 — I2V — Warm Start
RTX 4090 — FLUX — T2I — Warm Start
RTX 3090 — Ollama — LLM Inference
```

For repeated measurements, an iteration identifier may be added:

```text
RTX 5090 — Wan 2.2 — I2V — Warm Start — Run 01
```

Naming conventions should remain consistent across benchmark datasets.

For gaming, use a consistent naming convention such as:

```text
RTX 5090 — Game Name — 1080p Ultra — Gameplay — Run 01
RTX 5090 — Game Name — 1080p Ultra — Startup — Run 01
```

## 23. Current Methodology Limitations

SAYAN Benchmark v0.3.0 currently has the following limitations:

- Manual benchmark start and stop.
- Manual workload execution.
- Single NVIDIA GPU monitoring.
- Approximately one-second hardware sampling.
- System-wide rather than process-specific resource measurements.
- Sample-based arithmetic averages.
- Estimated GPU-only energy consumption.
- Incomplete energy coverage at recording boundaries.
- No automatic workload success verification.
- No automatic output quality evaluation.
- No automated statistical analysis of repeated runs.
- Limited automatic workload-specific metrics through ComfyUI timing and MangoHud imports.
- ComfyUI live timing is estimated and final timing depends on available history.
- No persistent ComfyUI execution history or automatic synchronized hardware recording.
- Short consecutive ComfyUI executions may be missed.
- Missing history entries may prevent generation finalization.
- Gaming statistics are sample-based rather than complete per-frame measurements.
- No gaming-specific export serialization or automatic duplicate import detection.
- No validated cross-workstation gaming reference suite.
- No built-in hardware comparison dashboard.
- No standardized AI reference workload suite validated across multiple workstations.

These limitations must be considered when interpreting and publishing benchmark results.

## 24. Future Methodology Development

Future SAYAN Benchmark versions are expected to introduce:

### v0.4.0 — Automated AI Benchmarks

- Automated recording boundaries and benchmark creation
- Persistent execution metadata
- Standardized workload profiles
- Automatic iteration management
- Improved reproducibility

### v0.5.0 — Performance Analytics

- Benchmark comparison and statistical analysis
- Time-weighted performance metrics
- Energy efficiency and workload throughput analysis
- Performance variability analysis

### v0.6.0 — Hardware Comparison

- Cross-workstation benchmark datasets
- Standardized hardware comparison profiles
- Performance-to-cost analysis and comparative reporting

### v0.7.0 — Multi-Engine Integration

- Additional AI application adapters
- Application-specific performance metrics
- Unified benchmark profiles

### v1.0.0 — First Stable Release

- Stable methodology and data contracts
- Expanded automated testing and reference workload validation

The methodology will evolve alongside the application.

Changes affecting benchmark comparability should be documented and versioned.

## 25. Methodology Version

| Property | Value |
|---|---|
| Methodology Version | 1.1 |
| Application Version | 0.3.0 |
| Organization | SAYAN Technology |
| Laboratory | AI Performance Lab |
| Status | Integration validation completed for basic image timing and gaming import; controlled comparative validation ongoing |

This revised methodology establishes the foundation for future SAYAN Technology hardware performance evaluations.

It is not currently an independently certified benchmarking standard.

## 26. Further Documentation

- [Installation Guide](installation.md)
- [User Guide](user-guide.md)
- [System Architecture](architecture.md)
- [Gaming Integration](gaming.md)
- [OBS Integration](obs-integration.md)
- [ComfyUI Integration](comfyui-integration.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.