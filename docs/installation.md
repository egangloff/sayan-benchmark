# Installation Guide

**SAYAN Benchmark — v0.2.0**

SAYAN Technology — AI Performance Lab

## 1. Overview

This guide describes how to install, configure and run SAYAN Benchmark on a Linux workstation equipped with an NVIDIA GPU.

SAYAN Benchmark runs locally and does not require cloud services, external databases or an internet connection during normal operation.

## 2. System Requirements

### Hardware

- NVIDIA GPU with NVML support
- Compatible CPU architecture
- Sufficient system memory for the intended workloads
- Available disk space for application dependencies and benchmark storage

### Software

| Component | Requirement |
|---|---|
| Operating System | Ubuntu 24.04 LTS recommended |
| GPU Driver | Compatible NVIDIA driver |
| Python | Python 3.12 recommended |
| Node.js | Compatible with the project's Vite version |
| Package Manager | pnpm |
| Version Control | Git |
| Browser | Modern web browser |

Ubuntu 24.04 LTS is the reference development and testing environment.

Other Linux distributions may work but have not been officially validated.

## 3. Verify NVIDIA GPU Support

Before installing SAYAN Benchmark, verify that the NVIDIA driver is installed and operational.

```bash
nvidia-smi
```

The command should display the detected GPU, driver version, memory usage, temperature and power consumption.

If the command fails, install or repair the NVIDIA driver before continuing.

A separate CUDA Toolkit installation is not required for SAYAN Benchmark hardware monitoring.

## 4. Install System Dependencies

Update the package index:

```bash
sudo apt update
```

Install the required system packages:

```bash
sudo apt install -y \
  git \
  curl \
  python3 \
  python3-venv \
  python3-pip
```

Verify Python:

```bash
python3 --version
```

Verify Node.js and pnpm:

```bash
node --version
pnpm --version
```

If Node.js or pnpm is missing, install a compatible version using their official installation instructions:

- https://nodejs.org/
- https://pnpm.io/installation

## 5. Obtain the Application

SAYAN Benchmark is proprietary software distributed through authorized channels.

Obtain the source code from the authorized SAYAN Technology repository or distribution package.

The following instructions assume that the project is located at:

```text
~/www/sayan-benchmark
```

Navigate to the project directory:

```bash
cd ~/www/sayan-benchmark
```

The installation directory may be changed according to your preferences.

## 6. Backend Installation

### Create a Python Virtual Environment

From the project root:

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

The backend uses the following main technologies:

- FastAPI
- Uvicorn
- SQLAlchemy
- aiosqlite
- Alembic
- NVIDIA NVML
- Psutil
- Pydantic
- Rich

The exact dependency versions are defined in `requirements.txt`.

## 7. Database Initialization

SAYAN Benchmark uses a local SQLite database.

No external database server is required.

From the project root, with the virtual environment activated:

```bash
alembic upgrade head
```

This command initializes the database schema or applies pending migrations.

The database is stored at:

```text
data/sayan.db
```

Verify the current migration:

```bash
alembic current
```

The database contains workstation profiles, benchmark sessions, recorded hardware samples and aggregated performance results.

Do not delete the database unless you intentionally want to remove all stored benchmark data.

## 8. Frontend Installation

Navigate to the frontend directory:

```bash
cd ~/www/sayan-benchmark/frontend
```

Install the dependencies:

```bash
pnpm install
```

Verify that the frontend compiles successfully:

```bash
pnpm build
```

The production build is generated in:

```text
frontend/dist/
```

The current development setup uses the Vite development server.

## 9. Starting SAYAN Benchmark

### Option A — Terminal Dashboard

From the project root:

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate

python main.py
```

The terminal dashboard displays real-time hardware metrics.

Press `Ctrl+C` to exit.

### Option B — Web Dashboard

The web dashboard requires two running processes.

#### Terminal 1 — Backend

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8005 \
  --reload
```

The backend is available at:

```text
http://127.0.0.1:8005
```

Interactive API documentation:

```text
http://127.0.0.1:8005/docs
```

#### Terminal 2 — Frontend

```bash
cd ~/www/sayan-benchmark/frontend

pnpm dev
```

Open the following address in your browser:

```text
http://localhost:5173
```

The web interface should display the detected workstation and live hardware metrics.

## 10. Network Configuration

The default development configuration uses the following ports:

| Service | Protocol | Port |
|---|---|---|
| FastAPI Backend | HTTP / WebSocket | 8005 |
| Vite Frontend | HTTP | 5173 |

The Vite development server proxies API and WebSocket requests to the FastAPI backend.

| Path | Destination |
|---|---|
| `/api` | `http://127.0.0.1:8005` |
| `/ws` | `ws://127.0.0.1:8005` |

Proxy configuration is defined in:

```text
frontend/vite.config.ts
```

SAYAN Benchmark is currently intended for local use.

The application does not provide authentication or authorization. Do not expose the backend or frontend directly to the public internet.

## 11. Installation Verification

### Backend Health Check

```bash
curl http://127.0.0.1:8005/api/health
```

The endpoint should return a successful HTTP response.

### Hardware Metrics

```bash
curl http://127.0.0.1:8005/api/metrics
```

The response should contain current GPU, CPU and system memory measurements.

### Workstation Detection

```bash
curl http://127.0.0.1:8005/api/workstations/current
```

The response should contain the detected workstation configuration.

### Benchmark Recorder

```bash
curl http://127.0.0.1:8005/api/benchmarks/active
```

When no benchmark is running, the expected response is:

```json
{
  "recording": false,
  "benchmark_id": null,
  "elapsed": 0
}
```

### Frontend Verification

Open the web interface and verify:

- Backend connection status is connected.
- Workstation information is displayed.
- Hardware metrics update automatically.
- Performance charts are populated.
- Monitoring, Benchmark and Results navigation works.
- A test benchmark can be created, recorded and completed.

## 12. Database Backup

Benchmark data is stored locally and is not synchronized with an external service.

For a consistent backup, use the SQLite backup API.

From the project root:

```bash
mkdir -p backups

python3 - <<'PY'
import sqlite3
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
destination = f"backups/sayan-{timestamp}.db"

with sqlite3.connect("data/sayan.db") as source:
    with sqlite3.connect(destination) as backup:
        source.backup(backup)

print(f"Backup created: {destination}")
PY
```

The backup contains the committed database contents at the time of the backup.

For important backups, complete any active benchmark before running the command.

Store backup files in a secure location outside the application directory when possible.

## 13. Updating SAYAN Benchmark

Before updating:

1. Complete any active benchmark.
2. Stop the frontend and backend.
3. Create a database backup.

If the application was installed from the authorized Git repository:

```bash
cd ~/www/sayan-benchmark

git pull --ff-only
```

Update backend dependencies and apply migrations:

```bash
source .venv/bin/activate

pip install -r requirements.txt

alembic upgrade head
```

Update frontend dependencies:

```bash
cd frontend

pnpm install
pnpm build
```

Restart the backend and frontend.

For installations distributed through release packages, follow the instructions provided with the corresponding release.

## 14. Troubleshooting

### NVIDIA GPU Not Detected

Verify the NVIDIA driver:

```bash
nvidia-smi
```

Verify that the NVML Python package is installed:

```bash
pip show nvidia-ml-py
```

Ensure that the Python virtual environment is activated.

### Backend Connection Lost

Verify that the backend is running:

```bash
ss -ltnp | grep 8005
```

Test the backend directly:

```bash
curl -i http://127.0.0.1:8005/api/health
```

Restart Uvicorn if necessary.

The frontend automatically attempts to reconnect and synchronize the benchmark state.

### HTTP 502 Error

An HTTP 502 response may occur when the frontend proxy cannot reach the backend.

Verify both endpoints:

```bash
curl -i http://127.0.0.1:8005/api/health

curl -i http://localhost:5173/api/health
```

If the direct backend request succeeds but the proxied request fails, verify the Vite proxy configuration.

### Database Tables Not Found

Apply the database migrations:

```bash
alembic upgrade head
```

### Database Integrity Verification

From the project root:

```bash
python3 - <<'PY'
import sqlite3

with sqlite3.connect("data/sayan.db") as db:
    print("Integrity:", db.execute(
        "PRAGMA integrity_check"
    ).fetchall())

    print("Foreign keys:", db.execute(
        "PRAGMA foreign_key_check"
    ).fetchall())
PY
```

Expected output:

```text
Integrity: [('ok',)]
Foreign keys: []
```

### Interrupted Benchmark

If the backend stops during an active benchmark, the session is automatically marked as interrupted when the backend restarts.

Previously committed hardware samples are preserved.

Interrupted sessions do not currently generate final aggregated statistics or a final benchmark duration.

### Frontend Compilation Errors

Verify the installed dependencies:

```bash
cd frontend

pnpm install
pnpm build
```

Ensure that the installed Node.js version is compatible with the project's Vite version.

## 15. Operational Limitations

- Run the backend with a single Uvicorn worker.
- Only one active benchmark session is supported.
- GPU monitoring currently targets a single NVIDIA GPU.
- Restarting the backend interrupts active benchmark recording.
- Hardware samples are collected approximately once per second.
- The application is designed for local operation.
- The current installation procedure is intended for development and local workstation use.

## 16. Further Documentation

- [User Guide](user-guide.md)
- [System Architecture](architecture.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Project README](../README.md)
- [Changelog](../CHANGELOG.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — All rights reserved.