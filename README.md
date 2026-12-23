
# SAYAN Benchmark

**SAYAN Technology — AI Performance Lab**

A local hardware monitoring, benchmarking and performance analysis platform designed for AI and gaming workstations.

SAYAN Benchmark combines real-time hardware telemetry, persistent benchmark sessions, gaming performance analysis, automatic ComfyUI generation timing and dedicated OBS overlays.

**Current version: v0.3.0 — Gaming & OBS Integration**

## Features

### Real-Time Hardware Monitoring

- GPU utilization, temperature and clock speed
- VRAM usage and capacity
- GPU power consumption and power limit
- CPU utilization and frequency
- System memory monitoring
- Live performance charts
- WebSocket communication with automatic reconnection
- Terminal and web dashboards

### Benchmark Sessions

- Custom benchmark names and descriptions
- AI model and workload identification
- Configurable JSON parameters
- Manual start and stop controls
- Real-time recording timer
- Background hardware data collection
- Persistent benchmark history
- Benchmark editing and deletion
- Automatic recovery after backend interruption

### Performance Reports

- Benchmark duration
- Peak VRAM and RAM usage
- Maximum GPU temperature
- Average GPU and CPU utilization
- Peak and average GPU power consumption
- Estimated GPU energy consumption in watt-hours
- Historical performance charts
- Recorded sample analysis
- JSON and CSV exports for hardware benchmarks

### Gaming Benchmarks

- MangoHud CSV recording import
- Native MangoHud summary import
- Persistent gaming benchmark history
- Game and graphics configuration metadata
- Average and peak sampled FPS
- Historical FPS charts
- Historical frametime charts
- Gaming hardware metadata
- Dedicated gaming performance reports

### OBS Integration

- Dedicated browser-source overlays
- Transparent backgrounds
- Vertical hardware telemetry layout
- Horizontal hardware telemetry layout
- Full HD hardware telemetry banner
- Independent ComfyUI generation timer
- Automatic backend reconnection
- Real-time performance visualization during video recording

### ComfyUI Integration

- Automatic generation detection
- Automatic timer start and stop
- Live elapsed-time estimation
- Final execution duration from ComfyUI history
- Cached node count reporting
- Generation status monitoring
- Connection status monitoring
- Error and interruption status handling
- Independent OBS generation timer overlay
- No ComfyUI custom nodes required

### Workstation Management

- Automatic hardware detection
- GPU identification and VRAM capacity
- CPU identification, physical cores and logical threads
- System memory capacity
- Operating system identification
- Persistent workstation profiles
- Historical hardware configuration tracking

### Reliability

- Persistent SQLite storage
- Foreign key constraints
- Cascading benchmark deletion
- Browser-independent benchmark recording
- Automatic backend connection recovery
- Interrupted session detection
- Preservation of recorded samples after interruption
- Independent ComfyUI monitoring service

## Technology Stack

| Backend | Frontend |
|---|---|
| Python | Vue 3 |
| FastAPI | TypeScript |
| SQLAlchemy | Vite |
| SQLite | Tailwind CSS |
| Alembic | Pinia |
| Pydantic | Vue Router |
| NVIDIA NVML | Chart.js |
| Psutil | Lucide Icons |
| Rich | WebSocket |
| HTTPX | pnpm |
| Uvicorn | |

### External Integrations

| Integration | Purpose |
|---|---|
| MangoHud | Gaming performance recording |
| OBS Studio | Video recording and telemetry overlays |
| ComfyUI | Automatic AI generation timing |

## Requirements

### Core Application

- Linux workstation
- NVIDIA GPU with compatible drivers and NVML support
- Python 3.11 or later
- Node.js 24 LTS
- pnpm 10.15.0

The application is developed and tested on Ubuntu 24.04 LTS.

### Optional Integrations

- MangoHud for gaming benchmarks
- OBS Studio with Browser Source support
- ComfyUI with its HTTP API enabled

These integrations are optional and are not required for standard hardware monitoring.

## Installation

### Backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate

cd backend
pip install -r requirements.txt
```

Back up existing benchmark data before applying database migrations.

Initialize or update the database from the `backend/` directory:

```bash
alembic upgrade head
```

The SQLite database and local backups remain stored at the project root, independently of the backend source code.

### Frontend

From the project root, with NVM and pnpm already installed:

```bash
cd frontend
nvm install
nvm use
pnpm install --frozen-lockfile
```

The required Node.js version is defined in `.nvmrc`, and the pnpm version is declared in `package.json`.

## Usage

### Terminal Dashboard

From the project root:

```bash
source .venv/bin/activate
cd backend
python main.py
```

Press `Ctrl+C` to exit.

The terminal dashboard is independent of the web application and is not required for OBS integration.

### Web Dashboard

Start the backend and frontend in separate terminals.

**Terminal 1 — Backend**

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate
cd backend

python -m uvicorn api:app \
  --host 127.0.0.1 \
  --port 8005 \
  --reload
```

**Terminal 2 — Frontend**

```bash
cd ~/www/sayan-benchmark/frontend
nvm use
pnpm dev
```

Open:

http://localhost:5173/

### Web Interface

| Section | Description |
|---|---|
| Monitoring | Real-time hardware metrics and charts |
| Benchmark | Configure, start and stop benchmark sessions |
| Gaming | Import and analyze MangoHud recordings |
| Results | Browse and analyze historical hardware benchmarks |

### Running a Hardware Benchmark

1. Open the Benchmark section.
2. Enter a benchmark name, AI model and task.
3. Configure workload parameters using JSON.
4. Add optional notes.
5. Start the benchmark.
6. Execute the workload.
7. Stop the benchmark when the workload completes.
8. Review the performance report.
9. Export the results as JSON or CSV.

Benchmark recording runs independently of the browser while the backend remains operational.

### Importing a Gaming Benchmark

1. Configure MangoHud recording.
2. Execute the game and record a performance session.
3. Save the CSV recording in the import directory.
4. Open the Gaming section.
5. Select the recording to import.
6. Enter the game name and graphics configuration.
7. Import the recording.
8. Review FPS and frametime performance reports.

The default import directory is:

```text
~/Benchmarks/Gaming/
```

Native MangoHud summary files are imported automatically when a matching summary file is available.

### OBS Overlays

Add a Browser Source in OBS using one of the following URLs.

| Layout | URL | Source Size |
|---|---|---|
| Vertical | `/overlay` | 340 × 600 |
| Horizontal | `/overlay?layout=horizontal` | 1120 × 260 |
| Full HD Banner | `/overlay?layout=banner` | 1920 × 200 |
| Generation Timer | `/overlay/generation` | 420 × 140 |

All URLs use the frontend base address:

```text
http://localhost:5173
```

Recommended Browser Source frame rate: 30 FPS.

#### Recommended Full HD Scene

For a 1920 × 1080 OBS canvas:

| Source | X | Y | Width | Height |
|---|---:|---:|---:|---:|
| Hardware Banner | 0 | 880 | 1920 | 200 |
| Generation Timer | 1480 | 20 | 420 | 140 |

The backend and frontend must remain operational while OBS uses the overlays.

### ComfyUI Generation Timer

The default ComfyUI API address is:

```text
http://127.0.0.1:8188
```

SAYAN Benchmark automatically monitors the ComfyUI execution queue and history.

To use the generation timer:

1. Start ComfyUI.
2. Start SAYAN Benchmark.
3. Open the generation timer overlay in OBS.
4. Execute a ComfyUI workflow.
5. Observe the timer starting automatically.
6. Review the final execution duration.

The timer remains visible after completion and resets when a new generation is detected.

| Status | Description |
|---|---|
| Offline | ComfyUI or the monitoring API is unavailable |
| Waiting | Waiting for a generation |
| Generating | Workflow execution detected |
| Completed | Workflow completed successfully |
| Error | Workflow execution failed |
| Interrupted | Workflow execution was interrupted |

Live timing is estimated from queue detection.

Final execution duration is calculated from ComfyUI execution history timestamps when available.

Generation timing does not automatically create a persistent hardware benchmark session.

## Benchmark Methodology

### AI Workloads

| Benchmark Type | Description |
|---|---|
| Cold Start | Workload execution including initial model loading |
| Warm Start | Execution with models already fully or partially loaded |
| Full Startup | Measurement including AI service initialization |
| Custom Workload | User-defined hardware performance measurement |

For reproducible results, document model versions, workload parameters, hardware configuration and execution conditions.

### Example AI Benchmark Parameters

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

### Gaming Workloads

Gaming benchmark comparisons should use consistent:

- Game versions
- Graphics presets
- Rendering resolutions
- Upscaling settings
- Frame generation settings
- Frame rate limits
- Gameplay scenarios
- Recording durations
- Driver versions

Startup and loading-screen recordings should be distinguished from actual gameplay recordings.

Sampled FPS statistics are not equivalent to per-frame performance measurements.

## API Endpoints

Backend URL: http://localhost:8005

Interactive API documentation: http://localhost:8005/docs

### Monitoring

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | API health check |
| GET | `/api/metrics` | Current hardware metrics |
| WS | `/ws/metrics` | Real-time metrics stream |

### Benchmarks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/benchmarks` | List benchmark sessions |
| POST | `/api/benchmarks` | Create a benchmark |
| GET | `/api/benchmarks/active` | Current recording state |
| GET | `/api/benchmarks/{id}` | Retrieve a benchmark |
| PATCH | `/api/benchmarks/{id}` | Update benchmark information |
| DELETE | `/api/benchmarks/{id}` | Delete a benchmark |
| POST | `/api/benchmarks/{id}/start` | Start recording |
| POST | `/api/benchmarks/{id}/stop` | Stop recording |
| GET | `/api/benchmarks/{id}/results` | Retrieve hardware statistics |
| GET | `/api/benchmarks/{id}/samples` | Retrieve hardware samples |
| GET | `/api/benchmarks/{id}/export` | Export hardware benchmark data |

Supported hardware benchmark export formats:

```text
/api/benchmarks/{id}/export?format=json
/api/benchmarks/{id}/export?format=csv
```

### Workstations

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/workstations` | List registered workstations |
| GET | `/api/workstations/current` | Detect the current workstation |
| GET | `/api/workstations/{id}` | Retrieve workstation information |

### Gaming

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/gaming/files` | List available CSV recordings |
| POST | `/api/gaming/import` | Import a gaming recording |
| GET | `/api/gaming/{id}/results` | Retrieve gaming statistics |
| GET | `/api/gaming/{id}/samples` | Retrieve gaming samples |

Gaming benchmark metadata and deletion use the standard benchmark API.

### ComfyUI

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/comfyui/status` | Current generation and connection status |

Example completed generation response:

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

All timestamps and durations exposed by the monitoring API are expressed in seconds.

## Data Storage

Benchmark data is stored locally in SQLite.

```text
data/sayan.db
```

| Table | Description |
|---|---|
| `workstations` | Detected hardware configurations |
| `benchmarks` | Benchmark session metadata |
| `benchmark_samples` | Recorded hardware measurements |
| `benchmark_results` | Aggregated hardware statistics |
| `gaming_samples` | Imported FPS and frametime measurements |
| `gaming_results` | Aggregated gaming statistics and metadata |

Database migrations are managed using Alembic.

Local database files and database backups are excluded from version control.

ComfyUI monitoring state is currently maintained in memory.

## Project Structure

SAYAN Benchmark separates its Python backend and Vue frontend into independent directories while keeping persistent application data at the project root.

```text
sayan-benchmark/
├── backend/
│   ├── api.py
│   ├── main.py
│   ├── dashboard.py
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── benchmarks/
│   ├── database/
│   │   ├── connection.py
│   │   └── models.py
│   ├── migrations/
│   ├── monitors/
│   │   ├── gpu.py
│   │   ├── cpu.py
│   │   └── memory.py
│   ├── routers/
│   │   ├── benchmark.py
│   │   ├── workstation.py
│   │   ├── gaming.py
│   │   └── comfyui.py
│   ├── schemas/
│   │   ├── benchmark.py
│   │   ├── gaming.py
│   │   └── comfyui.py
│   ├── services/
│   │   ├── auto_recorder.py
│   │   ├── benchmark.py
│   │   ├── comfyui.py
│   │   ├── export.py
│   │   ├── gaming.py
│   │   ├── hardware.py
│   │   ├── mangohud_parser.py
│   │   ├── recorder.py
│   │   └── workflow_parser.py
│   └── tests/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── router/
│   │   ├── services/
│   │   ├── stores/
│   │   ├── types/
│   │   ├── views/
│   │   ├── App.vue
│   │   └── main.ts
│   ├── .nvmrc
│   ├── vite.config.ts
│   ├── package.json
│   └── pnpm-lock.yaml
├── data/
├── backups/
├── results/
├── docs/
│   ├── installation.md
│   ├── user-guide.md
│   ├── architecture.md
│   ├── benchmark-methodology.md
│   ├── gaming.md
│   ├── obs-integration.md
│   └── comfyui-integration.md
├── .gitignore
├── README.md
├── CHANGELOG.md
└── LICENSE
```

### Directory Responsibilities

| Directory | Responsibility |
|---|---|
| `backend/` | FastAPI, hardware monitoring, benchmark recording and database management |
| `frontend/` | Vue application, dashboards, charts and OBS overlays |
| `data/` | Persistent local SQLite database |
| `backups/` | Local database backups |
| `results/` | Local benchmark output files |
| `docs/` | Project documentation |

Local application data, generated files and development environments are excluded from version control.

## Reference Workstation

**SAYAN AI Station**

| Component | Specification |
|---|---|
| GPU | NVIDIA GeForce RTX 5090 |
| VRAM | 32 GB |
| GPU Power Limit | 600 W |
| CPU | Intel Core i7-14700K |
| CPU Cores | 20 |
| CPU Threads | 28 |
| RAM | 64 GB DDR5 |
| OS | Ubuntu 24.04.5 LTS |

## Testing

### Backend Unit Tests

From the project root:

```bash
source .venv/bin/activate
cd backend
python -m unittest discover -s tests -v
```

### Frontend Build

From the project root:

```bash
cd frontend
nvm use
pnpm build
```

### API Health Check

```bash
curl -s http://localhost:8005/api/health
```

### ComfyUI Integration Check

```bash
curl -s http://localhost:8005/api/comfyui/status
```

## Validation

The following functionality has been tested:

- Benchmark creation, editing and deletion
- Hardware sample recording
- Performance statistics calculation
- JSON and CSV exports
- Automatic workstation detection
- Browser reload during recording
- Database persistence after backend restart
- Interrupted benchmark recovery
- SQLite database integrity
- Foreign key integrity
- Automatic backend reconnection
- MangoHud CSV parsing
- Gaming recording import
- Gaming performance reports
- OBS hardware telemetry overlays
- ComfyUI connection monitoring
- ComfyUI execution duration retrieval
- Automatic generation timer start and stop in OBS

Extended workload comparisons and integration edge-case validation remain ongoing.

## Current Limitations

### Core Application

- One active hardware benchmark session at a time.
- The backend must run with a single worker.
- Hardware measurements are collected approximately once per second.
- Short hardware performance peaks may occur between samples.
- GPU energy consumption is estimated from recorded power measurements.
- Total workstation energy consumption is not measured.
- Hardware benchmark start and stop operations are manual.
- Interrupted sessions do not generate final aggregated statistics.
- GPU monitoring targets a single NVIDIA GPU.
- The application is intended for local use without authentication.

### Gaming

- Gaming recordings require manual CSV import.
- Direct MangoHud logging control is not supported.
- Sampled FPS statistics are not equivalent to per-frame statistics.
- Native summary accuracy depends on the source recording.
- Gaming-specific exports are not yet implemented.

### ComfyUI

- Only one local ComfyUI instance is monitored.
- Live generation timing is estimated.
- Final duration depends on available history timestamps.
- Very short consecutive generations may be missed.
- Generation progress percentage is not available.
- Generation timing is not persisted in the database.
- Automatic hardware benchmark recording is not yet implemented.

## Documentation

- [Installation Guide](docs/installation.md)
- [User Guide](docs/user-guide.md)
- [System Architecture](docs/architecture.md)
- [Benchmark Methodology](docs/benchmark-methodology.md)
- [Gaming Integration](docs/gaming.md)
- [OBS Integration](docs/obs-integration.md)
- [ComfyUI Integration](docs/comfyui-integration.md)
- [Changelog](CHANGELOG.md)

## Roadmap

### v0.1.0 — Live Monitoring

- [x] Hardware monitoring
- [x] Terminal dashboard
- [x] FastAPI backend
- [x] WebSocket communication
- [x] Web dashboard
- [x] Real-time performance charts

### v0.2.0 — Benchmark Sessions

- [x] Persistent SQLite storage
- [x] Benchmark CRUD API
- [x] Benchmark recording
- [x] Peak and average performance metrics
- [x] GPU energy consumption tracking
- [x] JSON and CSV exports
- [x] Benchmark history
- [x] Automatic workstation detection
- [x] Persistence and recovery tests

### v0.3.0 — Gaming & OBS Integration

- [x] MangoHud CSV parser
- [x] Gaming benchmark import
- [x] Persistent gaming results
- [x] FPS and frametime analysis
- [x] Gaming performance dashboard
- [x] OBS hardware telemetry overlays
- [x] ComfyUI generation monitoring
- [x] Automatic generation timer
- [x] OBS generation timer overlay

### v0.4.0 — Automated AI Benchmarks

- [ ] Automatic hardware benchmark recording
- [ ] Automatic ComfyUI benchmark creation
- [ ] Workflow identification
- [ ] Model and parameter extraction
- [ ] Persistent generation history
- [ ] Cold Start and Warm Start profiles
- [ ] Automated benchmark profiles

### v0.5.0 — Performance Analytics

- [ ] Advanced performance statistics
- [ ] Benchmark comparison
- [ ] Performance efficiency indicators
- [ ] Energy efficiency analysis
- [ ] Advanced historical charts
- [ ] Workload performance trends

### v0.6.0 — Hardware Comparison

- [ ] Multi-workstation comparison
- [ ] Hardware performance rankings
- [ ] Performance-to-cost analysis
- [ ] Benchmark result import
- [ ] Comparative performance reports

### v0.7.0 — Multi-Engine Integration

- [ ] Ollama inference benchmarks
- [ ] ACE-Step music generation benchmarks
- [ ] XTTS voice generation benchmarks
- [ ] Additional AI engine integrations
- [ ] Unified automated benchmark profiles

### v1.0.0 — First Stable Release

- [ ] Production-ready architecture
- [ ] Comprehensive testing
- [ ] Installation automation
- [ ] Complete documentation
- [ ] Stable benchmark methodology

## License

SAYAN Benchmark is free and open-source software licensed under the GNU General Public License v3.0.

See the [LICENSE](LICENSE) file for details.

Unauthorized copying, modification, redistribution or commercial use is prohibited without prior written permission.

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.
