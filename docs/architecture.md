# System Architecture

**SAYAN Benchmark — v0.3.0**

SAYAN Technology — AI Performance Lab

## 1. Overview

SAYAN Benchmark is a local hardware monitoring and benchmarking application designed for AI and gaming workstations.

The architecture separates hardware monitoring, benchmark recording, persistent storage, performance analysis and user interface responsibilities.

The system is designed around the following principles:

- Local-first architecture
- Separation of concerns
- Backend-controlled benchmark recording
- Persistent and structured data storage
- Modular hardware monitoring
- Typed API contracts
- Reusable frontend components
- Extensibility for future AI workload integrations
- Independent external application integrations
- Separation of persistent benchmarks and live execution state
- Browser-based telemetry overlays for content production

## 2. High-Level Architecture

```mermaid
flowchart TD
    HW["Workstation Hardware"]
    GAME["Game"]
    MANGO["MangoHud"]
    CSV["CSV Recordings"]
    COMFY["ComfyUI API"]

    subgraph Monitoring
        GPU["GPU Monitor - NVML"]
        CPU["CPU Monitor - Psutil"]
        RAM["Memory Monitor - Psutil"]
    end

    subgraph Backend["Python Backend"]
        COL["Metrics Collector"]
        API["FastAPI"]
        REC["Benchmark Recorder"]
        HWDET["Hardware Detection"]
        EXP["Export Service"]
        PARSER["MangoHud Parser"]
        GAMING["Gaming Import Service"]
        CM["ComfyUI Monitor"]
        STATE["Generation State"]
    end

    DB[("SQLite Database")]

    subgraph Frontend["Vue 3 Frontend"]
        STORE["Pinia Stores"]
        ROUTER["Vue Router"]
        LIVE["Monitoring View"]
        BENCH["Benchmark View"]
        RESULTS["Results View"]
        REPORT["Performance Report"]
        GV["Gaming Dashboard"]
        GD["Gaming Report"]
        OVERLAY["Hardware Overlay"]
        TIMER["Generation Overlay"]
    end

    TERM["Rich Terminal Dashboard"]
    OBS["OBS Studio"]

    HW --> GPU
    HW --> CPU
    HW --> RAM

    GPU --> COL
    CPU --> COL
    RAM --> COL

    GPU --> TERM
    CPU --> TERM
    RAM --> TERM

    COL --> API
    COL --> REC

    REC --> DB
    HWDET --> DB
    API --> HWDET
    API --> DB
    API --> EXP
    EXP --> DB

    GAME --> MANGO
    MANGO --> CSV
    CSV --> PARSER
    PARSER --> GAMING
    API --> GAMING
    GAMING --> DB

    COMFY <-->|HTTP Polling| CM
    CM --> STATE
    STATE --> API

    API <-->|REST API| STORE
    API -->|WebSocket| STORE

    STORE --> LIVE
    STORE --> BENCH
    STORE --> RESULTS
    STORE --> REPORT
    STORE --> GV
    STORE --> GD
    STORE --> OVERLAY
    STORE --> TIMER

    ROUTER --> LIVE
    ROUTER --> BENCH
    ROUTER --> RESULTS
    ROUTER --> REPORT
    ROUTER --> GV
    ROUTER --> GD
    ROUTER --> OVERLAY
    ROUTER --> TIMER

    OVERLAY --> OBS
    TIMER --> OBS
```

The terminal dashboard operates independently of the web application.

The FastAPI backend collects hardware metrics, manages benchmark
sessions, imports gaming recordings and monitors ComfyUI executions.

Persistent benchmark data is stored in SQLite.

ComfyUI execution state is maintained in process memory.

The frontend provides visualization and user interaction without
directly accessing hardware or the database.

OBS consumes dedicated frontend routes through standard Browser Sources.

MangoHud and ComfyUI remain independent external applications.

## 3. Technology Stack

### Backend

| Technology | Responsibility |
|---|---|
| Python | Application runtime |
| FastAPI | REST API and WebSocket server |
| Uvicorn | ASGI server |
| NVIDIA NVML | GPU hardware monitoring |
| Psutil | CPU and system memory monitoring |
| SQLAlchemy | Database access and ORM |
| aiosqlite | Asynchronous SQLite access |
| Alembic | Database schema migrations |
| Pydantic | API validation and serialization |
| Rich | Terminal dashboard |
| HTTPX | Asynchronous ComfyUI HTTP communication |

### Frontend

| Technology | Responsibility |
|---|---|
| Vue 3 | User interface |
| TypeScript | Static typing |
| Vite | Development server and build system |
| Pinia | Application state management |
| Vue Router | Application navigation |
| Tailwind CSS | Interface styling |
| Chart.js | Performance visualization |
| vue-chartjs | Vue integration for Chart.js |
| Lucide | Interface icons |
| pnpm | Dependency management |

### External Integrations

| Integration | Responsibility |
|---|---|
| MangoHud | External gaming performance recording |
| ComfyUI | AI workflow execution and execution history |
| OBS Studio | Video recording and browser-source composition |

External integrations are optional and do not replace the core
hardware monitoring architecture.

## 4. Backend Architecture

The backend is organized into independent modules.

```text
sayan-benchmark/
├── api.py
├── main.py
├── dashboard.py
├── database/
│   ├── connection.py
│   └── models.py
├── monitors/
│   ├── gpu.py
│   ├── cpu.py
│   └── memory.py
├── routers/
│   ├── benchmark.py
│   ├── workstation.py
│   ├── gaming.py
│   └── comfyui.py
├── schemas/
│   ├── benchmark.py
│   ├── gaming.py
│   └── comfyui.py
├── services/
│   ├── benchmark.py
│   ├── recorder.py
│   ├── hardware.py
│   ├── export.py
│   ├── gaming.py
│   ├── mangohud_parser.py
│   └── comfyui.py
├── tests/
└── migrations/
```

### Application Entry Points

| File | Responsibility |
|---|---|
| `api.py` | FastAPI application and background service lifecycle |
| `main.py` | Terminal monitoring application |
| `dashboard.py` | Terminal dashboard rendering |

### Architectural Layers

```mermaid
flowchart TD
    CLIENT["Frontend / API Client"]
    ROUTER["API Routers"]
    SCHEMA["Pydantic Schemas"]
    SERVICE["Business Services"]
    ORM["SQLAlchemy ORM"]
    DB[("SQLite")]

    CLIENT --> ROUTER
    ROUTER --> SCHEMA
    ROUTER --> SERVICE
    SERVICE --> ORM
    ORM --> DB
```

API routers handle HTTP requests and response codes.

Pydantic schemas define and validate API data contracts.

Services implement application logic.

SQLAlchemy models represent persistent database entities.

### Integration Services

| Service | Responsibility |
|---|---|
| `services/mangohud_parser.py` | Parse and validate gaming recordings |
| `services/gaming.py` | Import and persist gaming benchmarks |
| `services/comfyui.py` | Monitor ComfyUI execution state |

The MangoHud parser is independent of the database and API layers.

The gaming import service converts parsed recordings into persistent
benchmark entities.

The ComfyUI monitor maintains an independent in-memory execution state
and does not require database access.

## 5. Hardware Monitoring Layer

Hardware monitoring is divided into three dedicated modules.

### GPU Monitor

File:

```text
monitors/gpu.py
```

The GPU monitor uses NVIDIA Management Library through the Python NVML bindings.

Responsibilities:

- Initialize NVML.
- Retrieve the selected GPU device.
- Collect GPU hardware measurements.
- Release NVML resources during shutdown.

Collected metrics:

| Metric | Unit |
|---|---|
| GPU name | String |
| GPU utilization | % |
| GPU temperature | °C |
| GPU memory usage | GiB |
| GPU memory capacity | GiB |
| GPU power consumption | W |
| GPU power limit | W |
| GPU clock frequency | MHz |

The current implementation monitors the NVIDIA GPU at device index zero.

### CPU Monitor

File:

```text
monitors/cpu.py
```

The CPU monitor uses Psutil.

Collected metrics:

- Overall CPU utilization
- Physical core count
- Logical thread count
- Reported CPU frequency

### Memory Monitor

File:

```text
monitors/memory.py
```

The memory monitor uses Psutil to retrieve:

- Used system memory
- Total system memory
- System memory utilization percentage

Memory measurements are expressed in GiB.

## 6. Metrics Collection

The FastAPI application starts a background metrics collection task during application initialization.

The collector periodically retrieves hardware measurements and stores the latest snapshot in application state.

```mermaid
flowchart TD
    START["Application Startup"]
    INIT["Initialize Hardware Monitors"]
    RECOVER["Recover Interrupted Sessions"]
    COLLECT["Collect Hardware Metrics"]
    SNAPSHOT["Update Current Metrics"]
    ACTIVE{"Benchmark Active?"}
    SAVE["Persist Hardware Sample"]
    WAIT["Wait Approximately One Second"]

    START --> INIT
    INIT --> RECOVER
    RECOVER --> COLLECT
    COLLECT --> SNAPSHOT
    SNAPSHOT --> ACTIVE
    ACTIVE -->|Yes| SAVE
    ACTIVE -->|No| WAIT
    SAVE --> WAIT
    WAIT --> COLLECT
```

The latest metrics snapshot is available through:

```text
GET /api/metrics
```

The same snapshot is streamed through:

```text
WS /ws/metrics
```

The collection task also forwards measurements to the benchmark recorder.

This architecture avoids requiring a separate hardware collection loop for each connected frontend client.

The effective sampling interval includes hardware collection, database recording when active and the configured sleep interval.

Consequently, the interval is approximately one second rather than exactly one second.

## 7. Application Lifecycle

FastAPI uses a lifespan context manager to manage application resources.

### Startup

1. Initialize the GPU monitor.
2. Initialize the CPU monitor.
3. Initialize the memory monitor.
4. Initialize the current metrics state.
5. Create the benchmark recorder.
6. Create the ComfyUI monitoring service.
7. Recover previously interrupted benchmark sessions.
8. Start the background metrics collection task.
9. Start the background ComfyUI monitoring task.
10. Begin serving API requests.

### Background Tasks

| Task | Responsibility | Configured Delay |
|---|---|---|
| Metrics collector | Hardware collection and benchmark recording | 1 second |
| ComfyUI monitor | Execution queue and history monitoring | 0.5 seconds |

Actual polling intervals include processing and request execution time.

ComfyUI connection failures do not normally prevent standard hardware
monitoring or manual benchmark recording.

### Shutdown

1. Cancel both background tasks.
2. Await task termination.
3. Release GPU monitoring resources.
4. Dispose of the database engine.

The ComfyUI HTTP client is managed through an asynchronous context manager.

If an active hardware benchmark is interrupted by application shutdown,
its running state is recovered during the next backend startup.

ComfyUI monitoring state is not persisted across backend restarts.

## 8. Database Architecture

SAYAN Benchmark uses SQLite as its persistent storage engine.

Database location:

```text
data/sayan.db
```

The database layer uses:

- SQLAlchemy asynchronous engine
- Asynchronous database sessions
- aiosqlite
- Write-Ahead Logging
- Foreign key enforcement
- Alembic migrations

### Entity Relationship Diagram

```mermaid
erDiagram
    WORKSTATIONS ||--o{ BENCHMARKS : contains
    BENCHMARKS ||--o{ BENCHMARK_SAMPLES : records
    BENCHMARKS ||--o| BENCHMARK_RESULTS : produces
    BENCHMARKS ||--o{ GAMING_SAMPLES : contains
    BENCHMARKS ||--o| GAMING_RESULTS : produces

    WORKSTATIONS {
        string id PK
        string name
        string gpu_name
        float gpu_vram
        string cpu_name
        int cpu_cores
        int cpu_threads
        float ram_total
        string os
        datetime created_at
    }

    BENCHMARKS {
        string id PK
        string workstation_id FK
        string name
        string model
        string task
        json parameters
        text notes
        string status
        datetime created_at
        datetime started_at
        datetime finished_at
        float duration
    }

    BENCHMARK_SAMPLES {
        int id PK
        string benchmark_id FK
        float timestamp
        float elapsed
        float gpu_utilization
        float gpu_temperature
        float gpu_clock
        float gpu_power
        float gpu_power_limit
        float vram_used
        float cpu_utilization
        float cpu_frequency
        float ram_used
    }

    BENCHMARK_RESULTS {
        int id PK
        string benchmark_id FK
        int sample_count
        float peak_vram
        float peak_ram
        float max_temperature
        float average_gpu_utilization
        float average_cpu_utilization
        float peak_power
        float average_power
        float energy_wh
        datetime created_at
    }

    GAMING_SAMPLES {
        int id PK
        string benchmark_id FK
        float elapsed
        float fps
        float frametime
    }

    GAMING_RESULTS {
        int id PK
        string benchmark_id FK
        int sample_count
        float duration
        float average_sampled_fps
        json native_summary
        json hardware_metadata
        text source_file
        datetime created_at
    }

```

### Workstations

The `workstations` table stores detected hardware configurations.

Each benchmark references a workstation profile.

When a matching hardware configuration already exists, the application reuses that profile.

This allows benchmark sessions to retain their associated hardware configuration even when the current workstation configuration changes.

### Benchmarks

The `benchmarks` table stores session metadata, configuration, status and timing information.

Benchmark identifiers use UUIDs.

### Benchmark Samples

The `benchmark_samples` table stores individual hardware measurements.

Each sample belongs to exactly one benchmark.

Samples are committed incrementally during recording.

This approach preserves previously committed measurements if the backend is interrupted.

### Benchmark Results

The `benchmark_results` table stores aggregated performance statistics.

A benchmark may have zero or one result record.

Completed sessions normally contain a result record.

Pending and interrupted sessions do not contain final aggregated statistics.

### Gaming Samples

The `gaming_samples` table stores imported FPS and frametime measurements.

Each sample belongs to exactly one benchmark.

Elapsed recording timestamps are normalized to seconds.

Frametime measurements are expressed in milliseconds.

Gaming samples are imported from completed external recordings rather
than collected by the hardware recorder.

### Gaming Results

The `gaming_results` table stores aggregated gaming statistics,
native MangoHud summary values and source hardware metadata.

Each gaming benchmark has one gaming result record after a successful import.

Gaming benchmarks are identified by `task = gaming`.

Gaming results are separate from standard hardware benchmark results.

The associated workstation profile describes the importing workstation,
which may differ from the original recording environment.

### ComfyUI Monitoring State

ComfyUI execution state is not stored in SQLite.

The monitor maintains the current or most recently detected generation
in process memory.

Automatic generation timing does not create a benchmark database record.

### Referential Integrity

The database enforces foreign key relationships.

Deleting a benchmark cascades to its associated hardware and gaming
samples and result records.

The associated workstation profile is preserved.

Workstation deletion is restricted while benchmark records reference it.

### Database Migrations

Database schema changes are managed using Alembic.

Apply pending migrations:

```bash
alembic upgrade head
```

Create a new migration during development:

```bash
alembic revision --autogenerate -m "describe schema changes"
```

Generated migrations should be reviewed before execution.

### Gaming Schema Migration

The v0.3.0 gaming schema is introduced by Alembic revision:

```text
dc3668f398bd
```

This migration adds `gaming_samples` and `gaming_results` while preserving
the existing workstation and hardware benchmark tables.

Back up existing benchmark data before applying migrations.

## 9. Benchmark Recorder

File:

```text
services/recorder.py
```

The benchmark recorder is responsible for managing the active recording session.

It maintains:

- Active benchmark identifier
- Monotonic recording start time
- Current elapsed time
- Asynchronous synchronization lock

The recorder operates independently of the frontend.

### Benchmark Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending : Create benchmark

    Pending --> Running : Start recording

    Running --> Completed : Stop with recorded samples

    Running --> Failed : Stop without recorded samples

    Running --> Interrupted : Backend recovery

    Pending --> [*] : Delete
    Completed --> [*] : Delete
    Failed --> [*] : Delete
    Interrupted --> [*] : Delete
```

A benchmark cannot be restarted after reaching a terminal status.

A new benchmark must be created for a new recording.

This lifecycle describes manually recorded hardware benchmarks.

Gaming imports create completed benchmark records directly and do not
use the active hardware recorder.

### Starting a Benchmark

When a start request is received:

1. Acquire the recorder lock.
2. Verify that no other benchmark is active.
3. Retrieve the requested benchmark.
4. Verify that its status is pending.
5. Set its status to running.
6. Store the UTC start timestamp.
7. Commit the updated benchmark.
8. Initialize the active benchmark identifier.
9. Initialize the monotonic start time.

### Recording Hardware Samples

For each collection cycle:

1. Acquire the recorder lock.
2. Verify that a benchmark is active.
3. Verify that the sample was collected after recording started.
4. Calculate elapsed recording time.
5. Create a hardware sample.
6. Commit the sample to SQLite.

Samples are associated with the active benchmark identifier.

### Stopping a Benchmark

When a stop request is received:

1. Acquire the recorder lock.
2. Verify the active benchmark identifier.
3. Calculate the elapsed recording duration.
4. Retrieve recorded hardware samples.
5. Calculate aggregated statistics when samples exist.
6. Create the benchmark result record.
7. Set the benchmark status to completed or failed.
8. Store the finish timestamp and duration.
9. Commit the transaction.
10. Clear the active recording state.

### Recording Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant F as Vue Frontend
    participant A as FastAPI
    participant R as Benchmark Recorder
    participant M as Metrics Collector
    participant D as SQLite

    U->>F: Configure benchmark
    F->>A: POST /api/benchmarks
    A->>D: Create pending benchmark
    D-->>A: Benchmark
    A-->>F: Benchmark metadata

    U->>F: Start Benchmark
    F->>A: POST /benchmarks/id/start
    A->>R: Start recording
    R->>D: Set status to running
    R-->>F: Recording started

    loop Approximately once per second
        M->>R: Hardware metrics
        R->>D: Persist sample
    end

    U->>F: Stop Benchmark
    F->>A: POST /benchmarks/id/stop
    A->>R: Stop recording
    R->>D: Retrieve samples
    R->>R: Calculate statistics
    R->>D: Save results and final status
    A-->>F: Completed benchmark
    F->>F: Open performance report
```

## 10. Timing Architecture

SAYAN Benchmark uses different time representations for different purposes.

### UTC Timestamps

UTC timestamps are used for:

- Benchmark creation
- Recording start
- Recording finish
- Result creation
- Workstation registration

Database datetime values represent UTC without an explicit timezone offset.

Frontend date formatting must interpret these values as UTC before converting them to local time.

### Unix Timestamps

Hardware samples include a Unix timestamp representing their collection time.

This allows recorded samples to be associated with external logs and events.

### Monotonic Time

Monotonic time is used to calculate:

- Benchmark elapsed time
- Sample elapsed time
- Completed benchmark duration

Monotonic time prevents system clock adjustments from affecting elapsed recording measurements.

It cannot be used to reconstruct a complete recording duration after a backend process restart.

### Gaming Recording Time

MangoHud recording timestamps are converted from nanoseconds to seconds.

Gaming recording duration is derived from the final elapsed timestamp.

Imported gaming timing is independent of the backend monotonic clock.

### ComfyUI Execution Time

The ComfyUI monitor uses a monotonic clock to estimate live elapsed time
after detecting a running workflow.

Final execution duration is calculated from the difference between
available ComfyUI execution start and terminal event timestamps.

ComfyUI event timestamps are converted from milliseconds to seconds.

The final duration does not include time spent waiting in the execution queue.

### Browser Performance Clock

The generation overlay uses `performance.now()` to interpolate elapsed
time between backend synchronization requests.

The frontend requests generation state approximately every 500 milliseconds.

The visible timer updates approximately every 33 milliseconds.

The backend remains authoritative for final execution duration.

Millisecond display precision does not guarantee millisecond accuracy
during live execution.

## 11. Performance Statistics

Aggregated statistics are calculated when a benchmark stops successfully.

### Peak Metrics

Peak values are calculated from the maximum recorded sample values.

Examples:

- Peak VRAM usage
- Peak system memory usage
- Maximum GPU temperature
- Peak GPU power consumption

### Average Metrics

Average values are calculated using the arithmetic mean of recorded samples.

```text
Average = Sum of recorded values / Number of samples
```

Current average metrics include:

- GPU utilization
- CPU utilization
- GPU power consumption

These averages are sample-based rather than time-weighted.

### GPU Energy Estimation

GPU energy consumption is estimated using trapezoidal integration between consecutive power samples.

For each consecutive pair:

```text
Interval Energy (Wh) =
    ((Previous Power + Current Power) / 2)
    × Interval Duration (seconds)
    / 3600
```

Total GPU energy is the sum of all interval energy values.

The calculation uses the elapsed time difference between consecutive samples rather than assuming an exact one-second sampling interval.

Energy before the first recorded sample and after the last recorded sample is not included.

A recording containing only one sample cannot provide a measured integration interval.

The result represents estimated GPU energy consumption, not total workstation electricity consumption.

### Gaming Performance Statistics

Gaming statistics are calculated or preserved during recording import.

Average sampled FPS is the arithmetic mean of imported FPS values.

Peak sampled FPS is derived from the maximum imported FPS value.

FPS and frametime charts use elapsed recording time as their horizontal axis.

Native MangoHud summary values are preserved separately.

Sampled FPS statistics are not equivalent to per-frame performance
statistics or necessarily to total rendered frames divided by duration.

Native percentile and minimum FPS values retain their source semantics.

Missing or zero-valued hardware measurements may reflect runtime
limitations rather than actual hardware behavior.

## 12. Hardware Detection Service

File:

```text
services/hardware.py
```

The hardware detection service builds a workstation profile from hardware measurements and operating system information.

Detected properties include:

- Hostname
- GPU model
- GPU memory capacity
- CPU model
- Physical CPU cores
- Logical CPU threads
- System memory capacity
- Operating system

CPU identification is obtained from Linux system information when available.

Operating system identification uses platform information.

The service searches for an existing matching workstation profile before creating a new one.

The workstation profile is associated with the benchmark during benchmark creation.

This implementation provides configuration history but does not currently maintain a separate permanent physical machine identifier.

## 13. Benchmark Management Service

File:

```text
services/benchmark.py
```

The benchmark management service implements persistent session operations.

Responsibilities:

- Create benchmark sessions.
- Associate benchmarks with workstation profiles.
- Retrieve benchmark sessions.
- List benchmark history.
- Update benchmark names and notes.
- Delete benchmark sessions.
- Prevent deletion of active benchmarks.

Recording lifecycle operations are handled separately by the benchmark recorder.

This separation keeps metadata management independent of hardware recording logic.

## 14. Export Architecture

File:

```text
services/export.py
```

The export service retrieves benchmark information from persistent storage and converts it into supported export formats.

### JSON Export

The JSON export uses a versioned structure.

```json
{
  "schema_version": 1,
  "application": "SAYAN Benchmark",
  "benchmark": {},
  "workstation": {},
  "results": null,
  "samples": []
}
```

The `results` field contains aggregated statistics when available.

Interrupted sessions can be exported with their recorded samples and a null result field.

### CSV Export

CSV exports contain individual hardware samples.

The exported columns correspond to the benchmark sample response schema.

CSV is intended for external analysis and spreadsheet applications.

### Export Restrictions

Running benchmarks cannot be exported.

This restriction avoids generating incomplete exports while a recording is still being modified.

The current implementation loads the requested benchmark samples into memory before serialization.

Streaming exports may be introduced in future versions for very large datasets.

### Gaming Export Scope

The existing JSON and CSV export implementation targets standard
hardware benchmarks.

Gaming-specific export serialization is not implemented in v0.3.0.

Original MangoHud recordings should be retained when external gaming
data analysis is required.

ComfyUI execution timing is not currently persisted or exported.

## 15. API Architecture

The REST API provides access to application state and persistent benchmark data.

### Monitoring Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/health` |
| GET | `/api/metrics` |
| WS | `/ws/metrics` |

### Benchmark Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/benchmarks` |
| POST | `/api/benchmarks` |
| GET | `/api/benchmarks/active` |
| GET | `/api/benchmarks/{id}` |
| PATCH | `/api/benchmarks/{id}` |
| DELETE | `/api/benchmarks/{id}` |
| POST | `/api/benchmarks/{id}/start` |
| POST | `/api/benchmarks/{id}/stop` |
| GET | `/api/benchmarks/{id}/results` |
| GET | `/api/benchmarks/{id}/samples` |
| GET | `/api/benchmarks/{id}/export` |

### Workstation Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/workstations` |
| GET | `/api/workstations/current` |
| GET | `/api/workstations/{id}` |

The current workstation endpoint detects the hardware configuration and creates a persistent profile when necessary.

### Gaming Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/gaming/files` |
| POST | `/api/gaming/import` |
| GET | `/api/gaming/{id}/results` |
| GET | `/api/gaming/{id}/samples` |

Gaming benchmark metadata and deletion use the standard benchmark API.

The import directory is resolved relative to the backend user's home
directory:

```text
~/Benchmarks/Gaming/
```

The import API validates recording filenames and restricts file access
to the configured recording directory.

### ComfyUI Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/comfyui/status` |

The endpoint returns connection state, generation status, prompt
identifier, timestamps, elapsed time, final duration, queue counts,
cached node count and execution error information.

ComfyUI unavailability is represented through the monitoring state.

### API Contracts

Pydantic schemas provide:

- Request validation
- Response serialization
- Structured API contracts
- Automatic OpenAPI documentation

Interactive API documentation is available at:

```text
http://127.0.0.1:8005/docs
```

### Error Handling

| HTTP Status | Typical Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created or recording imported |
| 204 | Successful deletion |
| 404 | Requested resource or result not found |
| 409 | Invalid operation for the current benchmark state |
| 422 | Invalid request data |
| 503 | Required hardware metrics are not yet available |

HTTP 502 and 504 responses may also be generated by the frontend proxy when the backend is unavailable.

## 16. Frontend Architecture

The frontend is organized around reusable components, dedicated views, application stores and typed API services.

```text
frontend/
├── src/
│   ├── components/
│   ├── router/
│   │   └── index.ts
│   ├── services/
│   │   ├── api.ts
│   │   ├── gaming.ts
│   │   └── workstation.ts
│   ├── stores/
│   │   ├── monitoring.ts
│   │   ├── benchmark.ts
│   │   ├── gaming.ts
│   │   ├── comfyui.ts
│   │   └── workstation.ts
│   ├── types/
│   │   ├── monitoring.ts
│   │   ├── benchmark.ts
│   │   ├── gaming.ts
│   │   ├── comfyui.ts
│   │   └── workstation.ts
│   ├── views/
│   │   ├── MonitoringView.vue
│   │   ├── BenchmarkView.vue
│   │   ├── ResultsView.vue
│   │   ├── BenchmarkDetailView.vue
│   │   ├── GamingView.vue
│   │   ├── GamingDetailView.vue
│   │   ├── OverlayView.vue
│   │   └── GenerationOverlayView.vue
│   ├── App.vue
│   └── main.ts
├── vite.config.ts
└── package.json
```

### Frontend Data Flow

```mermaid
flowchart TD
    API["FastAPI Backend"]

    WS["WebSocket Connection"]
    HTTP["REST API Services"]

    MON["Monitoring Store"]
    BENCH["Benchmark Store"]
    WORK["Workstation Store"]
    GAME["Gaming Store"]
    COMFY["ComfyUI Store"]

    LIVE["Monitoring View"]
    RECORD["Benchmark View"]
    RESULTS["Results View"]
    DETAIL["Benchmark Detail View"]
    GV["Gaming View"]
    GD["Gaming Detail View"]
    OVERLAY["Hardware Overlay"]
    TIMER["Generation Overlay"]
    OBS["OBS Browser Sources"]

    COMP["Reusable UI Components"]

    API --> WS
    API <--> HTTP

    WS --> MON
    HTTP <--> BENCH
    HTTP <--> WORK
    HTTP <--> GAME
    API -->|HTTP Polling| COMFY

    GAME --> GV
    GAME --> GD
    MON --> OVERLAY
    COMFY --> TIMER

    OVERLAY --> OBS
    TIMER --> OBS

    MON --> LIVE
    MON --> RECORD
    BENCH <--> RECORD
    WORK --> LIVE

    HTTP <--> RESULTS
    HTTP --> DETAIL

    LIVE --> COMP
    RECORD --> COMP
    RESULTS --> COMP
    DETAIL --> COMP
    GV --> COMP
    GD --> COMP
    OVERLAY --> COMP
```

## 17. Frontend State Management

Pinia manages shared application state.

### Monitoring Store

File:

```text
frontend/src/stores/monitoring.ts
```

Responsibilities:

- Establish the WebSocket connection.
- Receive real-time hardware metrics.
- Maintain the latest metrics snapshot.
- Maintain recent performance history.
- Track connection status.
- Automatically reconnect after connection loss.

The live history is limited to the most recent 60 metric snapshots.

Persistent historical measurements are managed separately by the backend.

### Benchmark Store

File:

```text
frontend/src/stores/benchmark.ts
```

Responsibilities:

- Track the active benchmark.
- Track pending benchmark creation.
- Manage recording status.
- Synchronize elapsed recording time.
- Start and stop benchmark sessions.
- Poll the backend recording state.
- Manage connection and operation errors.
- Recover the frontend state after reconnection.

The store periodically requests:

```text
GET /api/benchmarks/active
```

The polling interval is approximately one second, excluding request execution time.

The backend remains the authoritative source of benchmark recording state.

### Workstation Store

File:

```text
frontend/src/stores/workstation.ts
```

Responsibilities:

- Retrieve the current workstation profile.
- Store detected hardware information.
- Manage workstation loading state.
- Report workstation detection errors.

### Gaming Store

File: `frontend/src/stores/gaming.ts`

Responsibilities:

- Retrieve gaming benchmark history.
- Discover available recording files.
- Import MangoHud recordings.
- Retrieve gaming samples and results.
- Manage loading and import state.
- Delete gaming benchmarks.
- Report API errors.

Gaming data is retrieved on demand rather than streamed continuously.

### ComfyUI Store

File: `frontend/src/stores/comfyui.ts`

Responsibilities:

- Poll the ComfyUI status endpoint.
- Track generation and connection state.
- Synchronize elapsed execution time.
- Interpolate the visible timer between requests.
- Format durations to millisecond precision.
- Stop interpolation when execution finishes.
- Retry synchronization after connection failure.
- Cancel polling when the overlay is unmounted.

The store does not execute ComfyUI workflows or create benchmark records.

## 18. Frontend Routing

Vue Router provides application navigation.

| Route | View |
|---|---|
| `/` | MonitoringView |
| `/benchmark` | BenchmarkView |
| `/results` | ResultsView |
| `/results/:id` | BenchmarkDetailView |
| `/gaming` | GamingView |
| `/gaming/:id` | GamingDetailView |
| `/overlay` | OverlayView |
| `/overlay/generation` | GenerationOverlayView |

The application layout provides shared navigation, connection indicators and version information.

Monitoring and Benchmark views are optimized for desktop displays and screen recording.

Results and detailed reports support scrolling.

### Overlay Rendering Mode

Overlay routes bypass the standard application navigation and footer.

The application applies a transparent document background when an
overlay route is active.

The standard benchmark state polling is disabled in overlay mode.

The hardware overlay uses the existing monitoring store.

The generation overlay uses the dedicated ComfyUI store.

### Hardware Overlay Layouts

| Route | Layout |
|---|---|
| `/overlay` | Vertical |
| `/overlay?layout=horizontal` | Horizontal |
| `/overlay?layout=banner` | Full HD banner |

The overlays are designed for standard OBS Browser Sources.

No dedicated OBS plugin is required.

## 19. Reusable Components

| Component | Responsibility |
|---|---|
| `AppHeader.vue` | Navigation and connection status |
| `AppFooter.vue` | Application version and branding |
| `MetricCard.vue` | Live hardware metric visualization |
| `PerformanceChart.vue` | Real-time performance charts |
| `BenchmarkChart.vue` | Historical benchmark charts |
| `ResultCard.vue` | Aggregated performance metric display |
| `WorkstationInfo.vue` | Detected hardware configuration |
| `GamingChart.vue` | Historical FPS and frametime charts |
| `GamingImportModal.vue` | Gaming recording import form |
| `OverlayMetric.vue` | Compact hardware telemetry visualization |

Reusable components keep visualization logic separate from API communication and recording management.

## 20. Connection Recovery

The frontend distinguishes between backend connection errors and benchmark operation errors.

### Temporary Connection Loss

```mermaid
stateDiagram-v2
    [*] --> Connecting

    Connecting --> Synchronized : Successful API request
    Connecting --> Disconnected : Connection failure

    Synchronized --> Disconnected : Connection failure

    Disconnected --> Synchronized : Successful synchronization

    Synchronized --> [*] : Application closed
```

During a connection failure:

- The last known benchmark state is preserved.
- Start and Stop controls are disabled.
- A connection warning is displayed.
- Automatic synchronization attempts continue.

After successful synchronization:

- The connection warning is cleared.
- The active benchmark state is refreshed.
- Recording controls are enabled according to the backend state.

A frontend connection failure does not automatically stop backend recording.

### Backend Interruption Recovery

```mermaid
sequenceDiagram
    participant F as Frontend
    participant A as Backend
    participant D as SQLite

    A->>D: Persist running benchmark
    A->>D: Persist hardware samples

    Note over A: Backend interruption

    F->>A: Request active benchmark
    Note over F: Connection unavailable

    Note over A: Backend restart

    A->>D: Find running benchmarks
    A->>D: Mark sessions as interrupted

    F->>A: Retry synchronization
    A-->>F: No active recording

    Note over F: Connection restored
    Note over D: Previously committed samples preserved
```

Interrupted benchmarks are not automatically resumed.

Final aggregated statistics and final duration are not reconstructed during recovery.

### ComfyUI Connection Recovery

The ComfyUI monitor handles HTTP connection failures independently
of the hardware recorder.

When communication fails, the monitoring state becomes offline.

The active generation tracking state is reset.

The service continues attempting to reconnect.

After reconnection, the latest history entry is used as an initialization
baseline and the current execution queue is inspected.

Generations completed during a disconnection may be missed.

ComfyUI timing cannot currently be reconstructed reliably across all
backend or ComfyUI interruptions.

### Overlay Connection Recovery

The hardware overlay uses the existing WebSocket reconnection mechanism.

The generation overlay continues polling its REST endpoint after a
temporary backend connection failure.

The generation overlay displays an offline state until communication
is restored.

## 21. Concurrency Model

The application currently supports one active benchmark recording at a time.

The recorder uses an asynchronous lock to coordinate:

- Recording start
- Sample persistence
- Recording stop
- Interrupted session recovery

This prevents overlapping recorder operations within the same backend process.

The active recording state is maintained in process memory.

Therefore, the backend must run with a single Uvicorn worker.

Multiple workers would maintain independent recorder states and are not supported by the current architecture.

SQLite transactions and foreign key constraints protect persistent data integrity.

The current architecture does not provide distributed recording coordination.

### External Integration Concurrency

ComfyUI monitoring runs as a separate asynchronous background task.

HTTPX provides non-blocking HTTP communication with the monitored instance.

MangoHud CSV parsing is delegated to a worker thread using
`asyncio.to_thread`.

Gaming import persistence uses asynchronous database operations.

Gaming imports do not acquire the active hardware recorder state.

The frontend generation store performs sequential status requests
within each store instance to avoid overlapping polling requests.

Multiple browser clients may independently request the current
generation state without creating additional backend ComfyUI monitors.

## 22. Security and Deployment

SAYAN Benchmark is designed for local workstation use.

The default backend configuration binds to:

```text
127.0.0.1:8005
```

The frontend development server communicates with the backend through a local proxy.

```mermaid
flowchart LR
    B["Local Browser"]
    V["Vite - Port 5173"]
    A["FastAPI - Port 8005"]
    D[("Local SQLite")]

    B <--> V
    V <-->|REST / WebSocket Proxy| A
    A <--> D
```

Current security limitations:

- No authentication
- No authorization
- No multi-user access control
- No encrypted remote transport configuration
- No remote workstation management

The application must not be exposed directly to the public internet.

Database files and benchmark exports may contain workstation information and user-provided metadata.

They should be handled as local application data.

### Integration Security

The default ComfyUI API address is:

```text
http://127.0.0.1:8188
```

The monitor uses read-only HTTP requests to inspect execution state.

Gaming recording imports are restricted to the designated local
recording directory.

OBS overlays expose workstation telemetry and generation state
through the local frontend.

These integrations do not introduce authentication or authorization.

Keep the backend, frontend and ComfyUI services restricted to trusted
local environments.

## 23. Reliability and Validation

The following scenarios have been validated during development:

| Test | Result |
|---|---|
| Benchmark creation | Passed |
| Benchmark editing | Passed |
| Benchmark deletion | Passed |
| Cascading sample deletion | Passed |
| Hardware sample recording | Passed |
| Performance result calculation | Passed |
| JSON export | Passed |
| CSV export | Passed |
| Automatic hardware detection | Passed |
| Browser reload during recording | Passed |
| Persistence after backend restart | Passed |
| Interrupted benchmark recovery | Passed |
| Automatic frontend reconnection | Passed |
| SQLite integrity check | Passed |
| Foreign key integrity check | Passed |

Additional v0.3.0 validation:

| Test | Result |
|---|---|
| MangoHud parser unit tests | Passed |
| Gaming recording import | Passed |
| Gaming sample persistence | Passed |
| Gaming result persistence | Passed |
| Gaming performance reports | Passed |
| OBS hardware banner | Passed |
| ComfyUI API connectivity | Passed |
| ComfyUI history retrieval | Passed |
| Generation duration calculation | Passed |
| Cached node count extraction | Passed |
| Automatic generation timer start | Passed |
| Automatic generation timer stop | Passed |

The core application validations represent manual functional and
persistence tests.

The MangoHud parser additionally includes automated unit tests.

They do not constitute a comprehensive automated test suite.

ComfyUI generation timing has been validated with real image
generation workflows.

Controlled AI workload comparisons, representative gaming performance
tests and extended integration edge-case validation remain ongoing.

## 24. Current Architectural Limitations

- Single backend process and recorder instance.
- Single active benchmark session.
- Single NVIDIA GPU monitoring.
- Approximately one-second hardware sampling.
- Synchronous hardware monitor calls within the collection task.
- Sample-based arithmetic averages.
- Estimated GPU-only energy consumption.
- In-memory aggregation of recorded samples.
- In-memory export serialization.
- No automatic resumption of interrupted sessions.
- No final result reconstruction for interrupted sessions.
- No distributed workstation coordination.
- No authentication or remote deployment architecture.
- No idempotency keys for benchmark creation requests.
- No comprehensive automated test suite.
- Manual MangoHud recording import.
- No automatic duplicate gaming recording detection.
- No gaming-specific export serialization.
- No live gaming FPS or frametime stream.
- Sampled gaming statistics rather than per-frame analysis.
- Single monitored ComfyUI instance.
- Estimated live generation timing.
- Final timing depends on available execution history.
- Multiple short executions may be missed between polling operations.
- Missing history entries may prevent generation finalization.
- No persistent ComfyUI execution history.
- No automatic hardware recording synchronized with ComfyUI.
- No automatic OBS recording or scene control.
- Frontend development server required by the documented OBS setup.

These limitations are acceptable for the current local workstation development scope but should be reviewed before expanding the application to larger workloads or remote environments.

## 25. Future Architecture

The architecture is intended to evolve incrementally.

### v0.3.0 — Gaming & OBS Integration

Implemented extensions:

- MangoHud recording parser.
- Persistent gaming benchmark data.
- Gaming performance reports.
- Dedicated OBS telemetry overlays.
- Independent ComfyUI monitoring service.
- Automatic generation timing.

### v0.4.0 — Automated AI Benchmarks

Potential extensions:

- Automatic ComfyUI benchmark creation.
- Automatic hardware recording lifecycle.
- Persistent generation history.
- Workflow and model identification.
- Workload parameter extraction.
- Cold-start and warm-start profiles.
- Automated benchmark profiles.

### v0.5.0 — Performance Analytics

Potential extensions:

- Dedicated analytics services.
- Benchmark comparison.
- Time-weighted statistics.
- Performance efficiency indicators.
- Energy efficiency analysis.
- Workload trend analysis.
- Advanced historical visualization.

### v0.6.0 — Hardware Comparison

Potential extensions:

- Multi-workstation data management.
- Benchmark result import.
- Hardware comparison services.
- Hardware performance rankings.
- Performance-to-cost analysis.
- Comparative reporting.

### v0.7.0 — Multi-Engine Integration

Potential extensions:

- Workload execution adapters.
- Ollama inference benchmarks.
- ACE-Step music generation benchmarks.
- XTTS voice generation benchmarks.
- Additional AI application integrations.
- Unified automated benchmark profiles.

### v1.0.0 — First Stable Release

Potential extensions:

- Production-ready deployment architecture.
- Installation automation.
- Comprehensive automated testing.
- Stable API and data contracts.
- Complete technical documentation.
- Stable benchmark methodology.

### Proposed Automated Benchmark Architecture

```mermaid
flowchart TD
    UI["Benchmark Interface"]
    API["FastAPI"]
    ORCH["Future Benchmark Orchestrator"]

    subgraph Adapters["Future Workload Adapters"]
        COMFY["ComfyUI Adapter"]
        OLLAMA["Ollama Adapter"]
        ACE["ACE-Step Adapter"]
        XTTS["XTTS Adapter"]
    end

    REC["Benchmark Recorder"]
    ANALYTICS["Future Analytics Service"]
    DB[("Benchmark Database")]
    OBS["OBS Overlays"]

    UI --> API
    API --> ORCH

    ORCH --> COMFY
    ORCH --> OLLAMA
    ORCH --> ACE
    ORCH --> XTTS

    ORCH --> REC
    REC --> DB
    DB --> ANALYTICS
    ANALYTICS --> API
    API --> OBS
```

The proposed orchestration and analytics architecture is illustrative.

The current v0.3.0 ComfyUI monitor observes execution state but does not
implement automated workload execution or synchronized hardware recording.

## 26. Further Documentation

- [Installation Guide](installation.md)
- [User Guide](user-guide.md)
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