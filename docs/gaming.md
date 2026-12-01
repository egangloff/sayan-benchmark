
# Gaming Integration

**SAYAN Benchmark — v0.3.0**

## 1. Overview

SAYAN Benchmark supports gaming performance analysis through MangoHud CSV recording imports.

The gaming integration allows users to record game performance, import measurements into the local database and analyze historical FPS and frametime statistics through a dedicated web interface.

Gaming benchmarks complement the existing AI and hardware benchmarking capabilities.

## 2. Features

- MangoHud CSV recording import.
- Automatic recording file discovery.
- Native MangoHud summary import.
- Persistent gaming benchmark history.
- Game and graphics configuration metadata.
- Average sampled FPS calculation.
- Peak sampled FPS calculation.
- Historical FPS charts.
- Historical frametime charts.
- Hardware metadata display.
- Gaming benchmark deletion.

## 3. Architecture

Gaming performance recording is handled by MangoHud.

SAYAN Benchmark does not inject monitoring code into games or directly control the MangoHud logging process.

The integration follows this data flow:

```text
Game
  |
  v
MangoHud
  |
  v
CSV Recording
  |
  v
MangoHud Parser
  |
  v
Gaming Import Service
  |
  v
SQLite Database
  |
  v
Gaming API
  |
  v
Vue Gaming Dashboard
```

This architecture separates game performance recording from performance analysis.

It also allows existing compatible recordings to be imported after a gaming session has ended.

## 4. Requirements

- Linux workstation.
- Compatible GPU drivers.
- MangoHud.
- A game compatible with MangoHud.
- Running SAYAN Benchmark backend and frontend.

MangoHud is an optional integration.

It is not required for standard hardware monitoring or AI benchmarks.

## 5. Installing MangoHud

On Ubuntu:

```bash
sudo apt update
sudo apt install mangohud
```

Verify the installation:

```bash
mangohud --version
```

Steam installations using containerized runtimes may provide their own MangoHud version.

The MangoHud version used inside a game may therefore differ from the version installed on the host operating system.

## 6. Recording Directory

SAYAN Benchmark searches for gaming recordings in:

```text
~/Benchmarks/Gaming/
```

Create the directory:

```bash
mkdir -p ~/Benchmarks/Gaming
```

The directory is resolved relative to the home directory of the user running the backend.

The backend currently uses a fixed import directory.

## 7. MangoHud Configuration

Create the configuration directory if necessary:

```bash
mkdir -p ~/.config/MangoHud
```

The standard configuration file is:

```text
~/.config/MangoHud/MangoHud.conf
```

Example configuration:

```ini
gpu_name
gpu_stats
gpu_temp
gpu_power
gpu_core_clock
vram

cpu_stats
cpu_temp
cpu_mhz
ram

fps
frametime
frame_timing
resolution
vulkan_driver

position=top-left
font_size=22
background_alpha=0.5

output_folder=/home/USERNAME/Benchmarks/Gaming
log_interval=100

toggle_logging=Shift_R+F2
```

Replace `USERNAME` with the actual Linux username.

The example requests a logging interval of 100 milliseconds.

Actual sampling intervals may vary depending on the game, runtime and MangoHud implementation.

## 8. Steam Integration

Open the game properties in Steam and locate the Launch Options field.

A standard MangoHud launch command is:

```bash
mangohud %command%
```

To explicitly select a configuration file:

```bash
MANGOHUD_CONFIGFILE=/home/USERNAME/.config/MangoHud/MangoHud.conf mangohud %command%
```

Replace `USERNAME` with the actual Linux username.

Launch options may require adjustments depending on the game, Proton version and Steam runtime.

### 8.1 Proton Compatibility

MangoHud can be used with compatible games running through Proton.

However, logging behavior and hardware metric availability may differ between native Linux games and Proton-based games.

Steam Snap installations may use a bundled MangoHud implementation.

### 8.2 Logging Controls

The example configuration uses the following shortcut:

```text
Right Shift + F2
```

This shortcut requests the start or stop of MangoHud logging.

Shortcut behavior depends on the installed MangoHud version and runtime environment.

Verify that a recording file is actually created before beginning a benchmark.

Direct logging control through SAYAN Benchmark is not currently supported.

## 9. Recording a Gaming Benchmark

### 9.1 Prepare the Workload

Before recording, document:

- Game name and version.
- Graphics API.
- Rendering resolution.
- Graphics quality preset.
- Ray tracing settings.
- Upscaling technology and quality mode.
- Frame generation settings.
- VSync configuration.
- Frame rate limit.
- Driver version.
- Proton version, if applicable.

### 9.2 Start the Game

Launch the game with MangoHud enabled.

Allow the game to complete its initial loading sequence.

For gameplay benchmarks, wait until the selected gameplay scenario is ready.

### 9.3 Record Performance

1. Start MangoHud logging.
2. Execute the selected gameplay scenario.
3. Maintain consistent graphics settings.
4. Stop logging after the selected duration.
5. Verify the generated CSV recording.

Recommended initial recording duration:

```text
60 seconds
```

Longer recordings may be useful for workloads with variable performance.

### 9.4 Automatic Startup Recording

MangoHud also supports automatic recording on startup.

Example configuration:

```ini
autostart_log=1
log_duration=60
```

This configuration may capture application startup, loading screens and menu performance.

Such recordings must be identified as startup benchmarks rather than representative gameplay benchmarks.

## 10. Recording Files

MangoHud generates CSV files containing sampled performance measurements.

Example:

```text
Benchmarks/Gaming/
├── game_2026-12-01_09-59-13.csv
└── game_2026-12-01_09-59-13_summary.csv
```

The primary CSV contains recording metadata and sampled performance data.

The optional summary CSV contains native MangoHud performance statistics.

SAYAN Benchmark automatically imports the matching summary file when available.

A summary file cannot be imported independently.

## 11. Importing a Recording

Start SAYAN Benchmark and open:

```text
http://localhost:5173/gaming
```

To import a recording:

1. Open the Gaming section.
2. Open the recording import interface.
3. Select an available MangoHud CSV file.
4. Enter a benchmark name.
5. Enter the game name.
6. Document the graphics configuration.
7. Add optional benchmark notes.
8. Import the recording.

The imported benchmark becomes available in the Gaming dashboard.

Imported samples are stored in SQLite.

The original recording is not required for subsequent analysis, although retaining it is recommended for reproducibility.

## 12. Benchmark Metadata

Example benchmark configuration:

```json
{
  "resolution": "1920x1080",
  "quality": "Ultra",
  "upscaling": "Disabled",
  "frame_generation": "Disabled",
  "capture_type": "Gameplay"
}
```

These values are illustrative.

Benchmark configuration metadata is provided by the user.

SAYAN Benchmark does not automatically verify that the game was executed using the specified settings.

## 13. Performance Metrics

### 13.1 Average Sampled FPS

Average sampled FPS is calculated using the arithmetic mean of imported FPS samples.

```text
Average Sampled FPS = Sum of FPS Samples / Sample Count
```

This statistic describes the imported sample values.

It is not necessarily equivalent to the actual number of rendered frames divided by the total recording duration.

### 13.2 Peak Sampled FPS

Peak sampled FPS represents the highest FPS value found in the imported samples.

Short performance peaks occurring between samples may not be captured.

### 13.3 Frametime

Frametime represents the time associated with rendering a frame.

It is expressed in milliseconds.

Illustrative relationships:

| FPS | Frametime |
|---:|---:|
| 30 | 33.33 ms |
| 60 | 16.67 ms |
| 90 | 11.11 ms |
| 120 | 8.33 ms |
| 144 | 6.94 ms |
| 240 | 4.17 ms |

These relationships assume a constant frame rate.

Lower and more consistent frametimes generally indicate smoother rendering.

### 13.4 Recording Duration

The recording duration is derived from the final elapsed timestamp in the imported CSV.

MangoHud elapsed timestamps are converted from nanoseconds to seconds.

### 13.5 Sample Count

The sample count represents the number of imported performance measurements.

It does not represent the number of rendered frames.

### 13.6 Native MangoHud Statistics

When a matching summary file is available, SAYAN Benchmark preserves the native statistics provided by MangoHud.

These may include:

- Average FPS.
- Minimum FPS statistics.
- Percentile FPS statistics.
- GPU utilization.
- CPU utilization.
- GPU temperature.
- CPU temperature.
- VRAM usage.
- System memory usage.

Native summary values are displayed separately from statistics calculated by SAYAN Benchmark.

Their interpretation depends on the MangoHud version and recording methodology.

Native minimum FPS statistics should not automatically be interpreted as conventional 1% or 0.1% low FPS measurements without verifying their calculation method.

## 14. Performance Reports

The Gaming detail view provides:

- Benchmark identification.
- Game information.
- Recording duration.
- Average sampled FPS.
- Peak sampled FPS.
- Sample count.
- Historical FPS chart.
- Historical frametime chart.
- Native MangoHud summary statistics.
- Hardware metadata.
- User-defined benchmark configuration.

FPS and frametime charts use elapsed recording time as their horizontal axis.

## 15. Hardware Information

Gaming recordings may contain hardware metadata such as:

- CPU identification.
- GPU identification.
- Operating system.
- System memory.
- Kernel version.
- Driver information.
- CPU scheduler information.

Imported hardware metadata originates from the recording file.

It may describe the game runtime environment rather than the host operating system.

Missing or zero-valued hardware measurements must not automatically be interpreted as actual zero hardware utilization.

The workstation profile associated with an imported benchmark is detected from the machine running SAYAN Benchmark.

When importing recordings created on another workstation, this profile may differ from the hardware described in the original recording.

## 16. API Endpoints

Backend base URL:

```text
http://localhost:8005
```

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/gaming/files` | List available recordings |
| POST | `/api/gaming/import` | Import a recording |
| GET | `/api/gaming/{id}/results` | Retrieve gaming statistics |
| GET | `/api/gaming/{id}/samples` | Retrieve gaming samples |

### 16.1 List Recordings

```bash
curl -s http://localhost:8005/api/gaming/files | jq
```

### 16.2 Import a Recording

```bash
curl -X POST \
  http://localhost:8005/api/gaming/import \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Game - Ultra 1080p",
    "game": "Example Game",
    "filename": "example.csv",
    "parameters": {
      "resolution": "1920x1080",
      "quality": "Ultra",
      "capture_type": "Gameplay"
    },
    "notes": "60-second gameplay benchmark"
  }'
```

Replace the example filename with an available recording.

### 16.3 Retrieve Results

```bash
curl -s \
  http://localhost:8005/api/gaming/BENCHMARK_ID/results \
  | jq
```

### 16.4 Retrieve Samples

```bash
curl -s \
  http://localhost:8005/api/gaming/BENCHMARK_ID/samples \
  | jq
```

Replace `BENCHMARK_ID` with the imported benchmark identifier.

### 16.5 Delete a Gaming Benchmark

Gaming benchmark deletion uses the standard benchmark API.

```bash
curl -X DELETE \
  http://localhost:8005/api/benchmarks/BENCHMARK_ID
```

Deleting a benchmark removes its associated gaming samples and results from the database.

It does not delete the original MangoHud recording.

## 17. Database Storage

Gaming benchmarks use the existing benchmark and workstation tables.

Two additional tables store gaming-specific data.

### 17.1 gaming_samples

Stores imported performance samples.

| Field | Description |
|---|---|
| id | Sample identifier |
| benchmark_id | Associated benchmark |
| elapsed | Elapsed time in seconds |
| fps | Sampled FPS |
| frametime | Sampled frametime in milliseconds |

### 17.2 gaming_results

Stores aggregated recording information.

| Field | Description |
|---|---|
| id | Result identifier |
| benchmark_id | Associated benchmark |
| sample_count | Number of imported samples |
| duration | Recording duration |
| average_sampled_fps | Arithmetic mean of FPS samples |
| native_summary | Native MangoHud summary |
| hardware_metadata | Imported hardware information |
| source_file | Original recording filename |
| created_at | Result creation timestamp |

Gaming benchmarks are identified by:

```text
task = gaming
```

Database schema changes are managed using Alembic.

## 18. Backend Components

| File | Responsibility |
|---|---|
| `services/mangohud_parser.py` | CSV parsing and validation |
| `services/gaming.py` | Recording import and database operations |
| `schemas/gaming.py` | API request and response models |
| `routers/gaming.py` | Gaming REST API |
| `database/models.py` | Persistent gaming models |

## 19. Frontend Components

| File | Responsibility |
|---|---|
| `views/GamingView.vue` | Gaming benchmark dashboard |
| `views/GamingDetailView.vue` | Gaming performance reports |
| `components/GamingChart.vue` | FPS and frametime charts |
| `components/GamingImportModal.vue` | Recording import interface |
| `stores/gaming.ts` | Gaming state management |
| `services/gaming.ts` | Gaming API communication |
| `types/gaming.ts` | TypeScript data models |

Frontend paths are relative to `frontend/src/`.

## 20. Benchmark Reproducibility

For meaningful comparisons, maintain consistent:

- Game version.
- Graphics settings.
- Rendering resolution.
- Upscaling configuration.
- Frame generation configuration.
- Frame rate limits.
- Driver version.
- Gameplay scenario.
- Recording duration.
- Background applications.
- Thermal conditions.

Perform multiple recordings when possible.

A single recording may not represent typical game performance.

Startup, loading-screen and gameplay recordings should be analyzed separately.

## 21. Troubleshooting

### 21.1 No Recordings Available

Verify the recording directory:

```bash
ls -lah ~/Benchmarks/Gaming/
```

Confirm that MangoHud has generated a primary CSV recording.

Verify that the backend is running under the expected Linux user.

### 21.2 MangoHud Is Not Displayed

Check:

- Steam launch options.
- MangoHud installation.
- Game graphics API compatibility.
- Proton compatibility.
- Configuration file location.

### 21.3 Logging Shortcut Does Not Work

Logging shortcuts may behave differently depending on the runtime environment.

Verify the configured shortcut and inspect the recording directory.

Automatic startup logging can be used as an alternative for startup benchmarks.

### 21.4 Hardware Metrics Are Missing

Some MangoHud runtime configurations may not expose all hardware measurements.

Missing GPU temperature, utilization or VRAM values do not necessarily indicate a hardware problem.

SAYAN Benchmark hardware telemetry remains available independently through its standard monitoring service.

### 21.5 Import Fails

Verify that:

- The selected file is a primary CSV recording.
- The recording contains valid FPS, frametime and elapsed columns.
- Numeric measurements are finite and non-negative.
- Elapsed timestamps are ordered correctly.
- The recording contains at least one sample.
- The database migrations have been applied.

### 21.6 Native Summary Values Differ

Native MangoHud summary statistics and SAYAN Benchmark sampled statistics may use different calculation methods.

Differences may also result from startup frames, loading screens or irregular sampling.

Both sets of statistics are preserved separately.

## 22. Validation

The following functionality has been validated during v0.3.0 development:

- MangoHud CSV parsing.
- Native summary parsing.
- Missing summary handling.
- Invalid recording rejection.
- Invalid numeric value rejection.
- Invalid timestamp order rejection.
- Gaming recording import.
- Gaming sample persistence.
- Gaming result persistence.
- Gaming API responses.
- Gaming dashboard.
- FPS and frametime charts.
- Database integrity.

The reference integration test used a MangoHud startup recording from Where Winds Meet on the SAYAN AI Station.

Representative gameplay performance validation remains ongoing.

## 23. Current Limitations

- Gaming recording is performed externally by MangoHud.
- Direct MangoHud logging control is not supported.
- CSV recordings require manual import.
- Only compatible MangoHud CSV formats are supported.
- Sampled statistics are not equivalent to per-frame statistics.
- Native summary accuracy depends on the recording source.
- Hardware metadata availability depends on the runtime environment.
- Imported workstation profiles may differ from the recording source.
- Duplicate recording imports are not automatically prevented.
- Gaming-specific JSON and CSV exports are not yet implemented.
- Live FPS and frametime streaming are not yet implemented.
- Automated game execution is not supported.

## 24. Future Improvements

Potential improvements include:

- Automated recording discovery and import.
- Duplicate recording detection.
- Gaming-specific data exports.
- Gaming benchmark comparison.
- Live FPS and frametime overlays.
- Per-frame performance analysis.
- Improved percentile statistics.
- Automated gaming benchmark profiles.
- Cross-workstation performance comparison.
- Performance-to-power analysis.

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.
