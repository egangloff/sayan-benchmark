# System Architecture

**SAYAN Benchmark — v0.2.0**

SAYAN Technology — AI Performance Lab

## 1. Overview

SAYAN Benchmark is a local hardware monitoring and benchmarking application designed for AI workstations.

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

## 2. High-Level Architecture

```mermaid
flowchart TD
    HW["Workstation Hardware"]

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
    end

    DB[("SQLite Database")]

    subgraph Frontend["Vue 3 Frontend"]
        STORE["Pinia Stores"]
        ROUTER["Vue Router"]
        LIVE["Monitoring View"]
        BENCH["Benchmark View"]
        RESULTS["Results View"]
        REPORT["Performance Report"]
    end

    TERM["Rich Terminal Dashboard"]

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

    API <-->|REST API| STORE
    API -->|WebSocket| STORE

    STORE --> LIVE
    STORE --> BENCH
    STORE --> RESULTS
    STORE --> REPORT

    ROUTER --> LIVE
    ROUTER --> BENCH
    ROUTER --> RESULTS
    ROUTER --> REPORT
```

The terminal dashboard operates independently of the web application.

The FastAPI backend is responsible for collecting metrics, managing benchmark sessions and persisting benchmark data.

The frontend provides visualization and user interaction without directly accessing hardware or the database.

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
│   └── workstation.py
├── schemas/
│   └── benchmark.py
├── services/
│   ├── benchmark.py
│   ├── recorder.py
│   ├── hardware.py
│   └── export.py
└── migrations/
```

### Application Entry Points

| File | Responsibility |
|---|---|
| `api.py` | FastAPI application and background metric collection |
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
6. Recover previously interrupted benchmark sessions.
7. Start the background metrics collection task.
8. Begin serving API requests.

### Shutdown

1. Cancel the background metrics collection task.
2. Await task termination.
3. Release GPU monitoring resources.
4. Dispose of the database engine.

If an active benchmark is interrupted by application shutdown, its running state is recovered during the next backend startup.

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

### Referential Integrity

The database enforces foreign key relationships.

Deleting a benchmark cascades to its associated samples and result record.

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
│   │   └── workstation.ts
│   ├── stores/
│   │   ├── monitoring.ts
│   │   ├── benchmark.ts
│   │   └── workstation.ts
│   ├── types/
│   │   ├── monitoring.ts
│   │   ├── benchmark.ts
│   │   └── workstation.ts
│   ├── views/
│   │   ├── MonitoringView.vue
│   │   ├── BenchmarkView.vue
│   │   ├── ResultsView.vue
│   │   └── BenchmarkDetailView.vue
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

    LIVE["Monitoring View"]
    RECORD["Benchmark View"]
    RESULTS["Results View"]
    DETAIL["Benchmark Detail View"]

    COMP["Reusable UI Components"]

    API --> WS
    API <--> HTTP

    WS --> MON
    HTTP <--> BENCH
    HTTP <--> WORK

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

## 18. Frontend Routing

Vue Router provides application navigation.

| Route | View |
|---|---|
| `/` | MonitoringView |
| `/benchmark` | BenchmarkView |
| `/results` | ResultsView |
| `/results/:id` | BenchmarkDetailView |

The application layout provides shared navigation, connection indicators and version information.

Monitoring and Benchmark views are optimized for desktop displays and screen recording.

Results and detailed reports support scrolling.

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

These validations represent manual functional and persistence tests.

They do not constitute a comprehensive automated test suite.

Real AI workload validation remains a separate milestone.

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

These limitations are acceptable for the current local workstation development scope but should be reviewed before expanding the application to larger workloads or remote environments.

## 25. Future Architecture

The architecture is intended to evolve incrementally.

### v0.3.0 — Performance Analytics

Potential extensions:

- Dedicated analytics services
- Benchmark comparison
- Time-weighted statistics
- Performance efficiency indicators
- Energy efficiency analysis
- Workload trend analysis
- Advanced historical visualization

### v0.4.0 — Hardware Comparison

Potential extensions:

- Multi-workstation data management
- Benchmark import
- Hardware comparison services
- Hardware performance rankings
- Comparative reporting

### v0.5.0 — Automated Benchmarks

Potential extensions:

- Workload execution adapters
- Automated benchmark profiles
- AI application integrations
- ComfyUI integration
- Automated recording lifecycle
- Workload execution metadata

Proposed architecture:

```mermaid
flowchart TD
    UI["Benchmark Interface"]
    API["FastAPI"]
    ORCH["Benchmark Orchestrator"]

    subgraph Adapters["Future Workload Adapters"]
        COMFY["ComfyUI"]
        OLLAMA["Ollama"]
        ACE["ACE-Step"]
        XTTS["XTTS"]
    end

    REC["Benchmark Recorder"]
    ANALYTICS["Analytics Service"]
    DB[("Benchmark Database")]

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
```

The proposed architecture is illustrative and is not implemented in v0.2.0.

## 26. Further Documentation

- [Installation Guide](installation.md)
- [User Guide](user-guide.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — All rights reserved.