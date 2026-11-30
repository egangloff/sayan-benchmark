# SAYAN Benchmark

**SAYAN Technology — AI Performance Lab**

A local hardware monitoring, benchmarking and performance analysis tool designed for AI workstations.

SAYAN Benchmark provides real-time hardware monitoring, persistent benchmark sessions, historical performance analysis and structured data exports through a terminal dashboard and a modern web interface.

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
- JSON and CSV exports

### Workstation Management

- Automatic hardware detection
- GPU identification and VRAM capacity
- CPU identification, physical cores and logical threads
- System memory capacity
- Operating system identification
- Persistent workstation profiles
- Historical hardware information associated with benchmark sessions

### Reliability

- Persistent SQLite storage
- Foreign key constraints
- Cascading benchmark deletion
- Browser-independent benchmark recording
- Automatic backend connection recovery
- Interrupted session detection
- Preservation of recorded samples after interruption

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
| Uvicorn | pnpm |

## Requirements

- Linux workstation
- NVIDIA GPU with compatible drivers and NVML support
- Python 3
- Node.js compatible with the project's Vite version
- pnpm

The application is currently developed and tested on Ubuntu 24.04 LTS.

## Installation

### Backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Initialize or update the database:

```bash
alembic upgrade head
```

### Frontend

```bash
cd frontend
pnpm install
```

## Usage

### Terminal Dashboard

From the project root:

```bash
source .venv/bin/activate
python main.py
```

Press `Ctrl+C` to exit.

### Web Dashboard

Start the backend and frontend in two separate terminals.

**Terminal 1 — Backend**

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8005 \
  --reload
```

**Terminal 2 — Frontend**

```bash
cd ~/www/sayan-benchmark/frontend
pnpm dev
```

Open http://localhost:5173/

### Web Interface

The web interface provides three main sections.

| Section | Description |
|---|---|
| Monitoring | Real-time hardware metrics and performance charts |
| Benchmark | Configure, start and stop benchmark sessions |
| Results | Browse, analyze, edit, delete and export historical benchmarks |

### Running a Benchmark

1. Open the Benchmark section.
2. Enter a benchmark name, AI model and task.
3. Configure workload parameters using JSON.
4. Add optional notes.
5. Start the benchmark.
6. Execute the AI workload.
7. Stop the benchmark when the workload completes.
8. Review the performance report.
9. Export the results as JSON or CSV.

Benchmark recording runs independently of the browser. Refreshing or closing the web interface does not stop an active recording while the backend remains operational.

## Benchmark Methodology

SAYAN Benchmark supports manual performance measurement for different AI workloads.

| Benchmark Type | Description |
|---|---|
| Cold Start | Workload execution including initial model loading |
| Warm Start | Workload execution with models already fully or partially loaded |
| Full Startup | Measurement including AI service initialization |
| Custom Workload | User-defined hardware performance measurement |

For reproducible results, workload parameters, model versions, hardware configuration and execution conditions should be documented.

### Example Benchmark Parameters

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
| GET | `/api/benchmarks/{id}/results` | Retrieve performance statistics |
| GET | `/api/benchmarks/{id}/samples` | Retrieve recorded samples |
| GET | `/api/benchmarks/{id}/export` | Export benchmark data |

Supported export formats:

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

## Data Storage

Benchmark data is stored locally in SQLite.

```text
data/sayan.db
```

The database contains four main tables:

| Table | Description |
|---|---|
| `workstations` | Detected hardware configurations |
| `benchmarks` | Benchmark session metadata |
| `benchmark_samples` | Recorded hardware measurements |
| `benchmark_results` | Aggregated performance statistics |

Database schema migrations are managed using Alembic.

Local database files are excluded from version control.

## Project Structure

```text
sayan-benchmark/
├── api.py
├── main.py
├── dashboard.py
├── requirements.txt
├── alembic.ini
├── README.md
├── CHANGELOG.md
├── data/
│   └── sayan.db
├── database/
│   ├── connection.py
│   └── models.py
├── migrations/
├── monitors/
│   ├── gpu.py
│   ├── cpu.py
│   └── memory.py
├── routers/
│   ├── benchmark.py
│   └── workstation.py
├── schemas/
│   └── benchmark.py
├── services/
│   ├── benchmark.py
│   ├── recorder.py
│   ├── hardware.py
│   └── export.py
├── docs/
│   ├── installation.md
│   ├── user-guide.md
│   ├── architecture.md
│   └── benchmark-methodology.md
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── router/
    │   ├── services/
    │   ├── stores/
    │   ├── types/
    │   ├── views/
    │   ├── App.vue
    │   └── main.ts
    ├── vite.config.ts
    └── package.json
```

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

## Validation

The following functionality has been tested:

- Benchmark creation, editing and deletion
- Hardware sample recording
- Performance statistics calculation
- JSON and CSV exports
- Automatic workstation detection
- Browser reload during recording
- Data persistence after backend restart
- Interrupted benchmark recovery
- SQLite database integrity
- Foreign key integrity
- Automatic backend reconnection

Real AI workload performance validation is planned using production workflows.

## Current Limitations

- One active benchmark session at a time.
- The backend must run with a single worker.
- Hardware measurements are collected approximately once per second.
- Short hardware utilization or power peaks may occur between samples.
- GPU energy consumption is estimated from recorded GPU power measurements between the first and last samples.
- Total workstation energy consumption is not measured.
- Benchmark start and stop operations are currently manual.
- Interrupted sessions preserve recorded samples but do not generate final aggregated statistics.
- GPU monitoring currently targets a single NVIDIA GPU.
- The application is intended for local use and does not currently provide authentication.

## Documentation

- [Installation Guide](docs/installation.md)
- [User Guide](docs/user-guide.md)
- [System Architecture](docs/architecture.md)
- [Benchmark Methodology](docs/benchmark-methodology.md)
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
- [x] Benchmark session interface
- [x] Benchmark history
- [x] Automatic workstation detection
- [x] Persistence and recovery tests
- [x] Real AI workload validation
- [x] Documentation and release

### v0.3.0 — Performance Analytics

- [ ] Advanced performance statistics
- [ ] Benchmark comparison
- [ ] Performance efficiency indicators
- [ ] Energy efficiency analysis
- [ ] Advanced historical charts
- [ ] Workload performance trends

### v0.4.0 — Hardware Comparison

- [ ] Multi-workstation comparison
- [ ] Hardware performance rankings
- [ ] Performance-to-cost analysis
- [ ] Benchmark result import
- [ ] Comparative performance reports

### v0.5.0 — Automated Benchmarks

- [ ] Automated workload execution
- [ ] ComfyUI integration
- [ ] FLUX image generation benchmarks
- [ ] Wan video generation benchmarks
- [ ] Ollama inference benchmarks
- [ ] ACE-Step music generation benchmarks
- [ ] XTTS voice generation benchmarks
- [ ] Automated benchmark profiles

### v1.0.0 — First Stable Release

- [ ] Production-ready architecture
- [ ] Comprehensive testing
- [ ] Installation automation
- [ ] Complete documentation
- [ ] Stable benchmark methodology

## Current Version

**v0.2.0 — Benchmark Sessions (Pre-release)**

The current development version provides persistent benchmark sessions, automatic hardware detection, real-time recording, historical performance reports, structured data exports and automatic recovery after backend interruption.

Persistence and recovery tests have been completed successfully.

Real AI workload validation and release documentation are the remaining milestones before the official v0.2.0 release.

## License

Proprietary software.

All rights reserved.

Unauthorized copying, modification, redistribution or commercial use is prohibited without prior written permission.

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — All rights reserved.