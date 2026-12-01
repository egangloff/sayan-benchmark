# Changelog

All notable changes to SAYAN Benchmark will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [Unreleased]

### Planned

- Automatic benchmark recording for ComfyUI generations.
- Automatic workload identification.
- Cold Start and Warm Start benchmark profiles.
- Advanced performance analytics.
- Benchmark comparison and energy efficiency indicators.

## [0.3.1] - 2026-12-01

### Changed

- Transitioned SAYAN Benchmark to open-source software under GPL-3.0.
- Updated project documentation to reflect the new license.
- Removed unused Vue/Vite starter template files.

### Security

- Audited tracked files and Git history.
- No secrets detected by Gitleaks.
- Verified exclusion of local databases and backups.

## [0.3.0] — Gaming & OBS Integration — 2026-12-01

### Added

#### Gaming Benchmarks

- MangoHud CSV recording import.
- MangoHud recording parser with input validation.
- Native MangoHud summary import.
- Persistent gaming samples and performance results.
- Gaming benchmark management API.
- Dedicated Gaming dashboard.
- Gaming recording import interface.
- Game configuration and benchmark metadata.
- Historical FPS and frametime charts.
- Average and peak sampled FPS statistics.
- Gaming hardware metadata display.
- Gaming benchmark deletion.

#### OBS Integration

- Dedicated browser-source hardware monitoring overlays.
- Vertical, horizontal and Full HD banner layouts.
- Transparent overlay backgrounds.
- Real-time GPU utilization, temperature and clock speed.
- Real-time VRAM usage and GPU power consumption.
- Real-time CPU utilization and frequency.
- Real-time system memory usage.
- Automatic backend reconnection.
- Independent overlay routes without dashboard navigation.

#### ComfyUI Integration

- Independent asynchronous ComfyUI monitoring service.
- Automatic generation detection through the ComfyUI API.
- Automatic generation timer start and stop.
- Live elapsed-time estimation.
- Final execution duration calculated from ComfyUI history timestamps.
- Cached node count reporting.
- Generation status and connection monitoring.
- Generation error and interruption status handling.
- Dedicated ComfyUI status API endpoint.
- Independent OBS generation timer overlay.
- Smooth frontend timer updates between API requests.

#### Database

- Gaming sample storage.
- Gaming result storage.
- Alembic migration for gaming benchmark tables.
- Foreign key constraints and cascading deletion.

### Changed

- Extended the application navigation with a Gaming section.
- Separated gaming reports from standard hardware benchmark reports.
- Extended the FastAPI lifespan with ComfyUI monitoring.
- Added dedicated overlay rendering mode.
- Excluded local database backups from version control.

### Fixed

- Prevent the ComfyUI generation timer from running indefinitely when execution history is unavailable.
- Add a configurable 10-second history timeout with an interrupted-state fallback.
- Duplicate FastAPI router registration.
- Inconsistent API health version reporting.

### Validation

- 17 ComfyUI integration unit tests passed.
- 7 MangoHud parser unit tests passed.
- Full backend unit test suite passed (24 tests).
- ComfyUI connection recovery and missing-history timeout validated.
- MangoHud CSV parser unit tests.
- Gaming recording import API.
- Gaming sample and result persistence.
- SQLite database integrity and foreign key integrity.
- Gaming dashboard and performance reports.
- OBS hardware telemetry overlay.
- ComfyUI connection and generation detection.
- ComfyUI execution duration retrieval.
- Automatic generation timer start and stop in OBS.

### Known Limitations

- Gaming benchmarks require manual MangoHud CSV import.
- Direct MangoHud logging control is not supported.
- Sampled FPS statistics are not equivalent to per-frame statistics.
- Native MangoHud summary values depend on the source recording.
- Startup recordings may not represent actual gameplay performance.
- Gaming-specific JSON and CSV exports are not yet implemented.
- Live ComfyUI generation timing is estimated.
- Final generation duration depends on available ComfyUI history timestamps.
- Multiple short generations between polling intervals may be missed.
- ComfyUI generation progress percentage is not available.
- Automatic hardware benchmark recording during ComfyUI generation is not yet implemented.
- ComfyUI generation timing is not persisted in the database.
- Only one local ComfyUI instance is monitored.
- Automated ComfyUI edge-case validation remains pending.
- The application is intended for local use without authentication.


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

© 2026 SAYAN — Licensed under GPL-3.0.