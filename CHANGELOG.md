# Changelog

All notable changes to SAYAN Benchmark will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- Advanced performance analytics
- Benchmark comparison
- Energy efficiency indicators
- Workload performance trends

## [0.2.0] — Benchmark Sessions (Pre-release)

### Added

#### Backend

- Persistent SQLite database.
- Asynchronous database access using SQLAlchemy and aiosqlite.
- Database schema migrations using Alembic.
- Benchmark session management through a REST API.
- Benchmark creation, retrieval, editing and deletion.
- Background benchmark recording.
- Hardware sample collection at approximately one-second intervals.
- Automatic performance statistics calculation.
- Peak and average hardware metrics.
- Estimated GPU energy consumption in watt-hours.
- JSON and CSV benchmark exports.
- Automatic workstation hardware detection.
- Persistent workstation profiles.
- Historical hardware configuration tracking.
- Automatic detection of interrupted benchmark sessions.
- Preservation of recorded samples after backend interruption.
- Foreign key constraints and cascading benchmark deletion.

#### Frontend

- Vue Router navigation.
- Pinia state management.
- Dedicated Monitoring, Benchmark and Results views.
- Benchmark configuration form.
- Manual recording controls.
- Real-time benchmark timer.
- Live hardware metrics during recording.
- Persistent benchmark history.
- Benchmark search and status filtering.
- Benchmark editing and deletion dialogs.
- Detailed benchmark performance reports.
- Historical GPU and CPU utilization charts.
- Historical VRAM and RAM usage charts.
- GPU power consumption charts.
- GPU temperature charts.
- GPU clock speed and CPU frequency charts.
- JSON and CSV download controls.
- Dynamic workstation information.
- Automatic benchmark state synchronization.
- Backend connection recovery indicators.

### Changed

- Reorganized the backend into database, router, schema and service modules.
- Refactored the frontend into reusable components, views, stores and API services.
- Replaced hardcoded workstation specifications with dynamically detected hardware information.
- Improved dashboard layout for desktop displays and OBS recording.
- Improved benchmark session state management.
- Updated the application and API version to 0.2.0.

### Fixed

- Benchmark recording controls becoming hidden when the available viewport height is insufficient.
- Persistent HTTP 502 error messages after backend reconnection.
- Start and stop controls remaining enabled during benchmark state synchronization.
- Stale pending benchmark references after interrupted operations.
- TypeScript compatibility with the `erasableSyntaxOnly` compiler option.

### Validation

- Benchmark CRUD operations.
- Hardware sample recording.
- Performance statistics calculation.
- GPU energy consumption calculation.
- JSON and CSV exports.
- Automatic workstation detection.
- Browser reload during active recording.
- Database persistence after backend restart.
- Interrupted benchmark recovery.
- Automatic backend reconnection.
- SQLite database integrity.
- Foreign key integrity.

### Pending Validation

- Real AI workload benchmarks using production workflows.
- Cold Start and Warm Start performance comparison.

### Known Limitations

- Only one active benchmark session is supported at a time.
- The backend requires a single worker.
- Benchmark execution is manually controlled.
- GPU monitoring targets a single NVIDIA GPU.
- Energy measurements cover the GPU only.
- Short hardware performance peaks may occur between samples.
- Interrupted sessions do not generate final aggregated statistics or a final duration.
- Authentication and remote deployment are not currently supported.

## [0.1.0] — Live Monitoring

### Added

- Initial SAYAN Benchmark application.
- NVIDIA GPU monitoring through NVML.
- GPU utilization monitoring.
- GPU temperature monitoring.
- GPU clock speed monitoring.
- VRAM usage monitoring.
- GPU power consumption monitoring.
- CPU utilization and frequency monitoring.
- System memory monitoring.
- Rich-based terminal dashboard.
- FastAPI backend.
- REST API for current hardware metrics.
- WebSocket metrics streaming.
- Automatic WebSocket reconnection.
- Vue 3 and TypeScript web interface.
- Tailwind CSS dashboard styling.
- Reusable hardware metric cards.
- Real-time performance charts using Chart.js.
- Desktop dashboard layout optimized for OBS recording.

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — All rights reserved.