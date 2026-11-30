# SAYAN Benchmark

**SAYAN Technology — AI Performance Lab**

A local hardware monitoring and benchmarking tool designed for AI workstations.

SAYAN Benchmark provides real-time hardware metrics through a terminal dashboard and a modern web interface.

## Features

- Real-time GPU utilization, temperature and clock speed
- VRAM monitoring
- GPU power consumption
- CPU utilization and frequency
- System memory monitoring
- Live performance charts
- WebSocket communication with automatic reconnection
- Terminal and web dashboards

## Technology Stack

| Backend | Frontend |
|---|---|
| Python | Vue 3 |
| FastAPI | TypeScript |
| NVIDIA NVML | Vite |
| Psutil | Tailwind CSS |
| Rich | Chart.js |
| WebSocket | Lucide Icons |

## Installation

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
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
uvicorn api:app --host 127.0.0.1 --port 8005 --reload
```

**Terminal 2 — Frontend**

```bash
cd ~/www/sayan-benchmark/frontend
pnpm dev
```

Open http://localhost:5173/

### API Endpoints

| Endpoint | Description |
|---|---|
| `/docs` | Swagger documentation |
| `/api/health` | API health check |
| `/api/metrics` | Current hardware metrics |
| `/ws/metrics` | Real-time metrics stream |

Backend URL: http://localhost:8005

## Project Structure

```text
sayan-benchmark/
├── api.py
├── main.py
├── dashboard.py
├── requirements.txt
├── monitors/
│   ├── gpu.py
│   ├── cpu.py
│   └── memory.py
├── benchmarks/
├── results/
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── composables/
    │   ├── types/
    │   └── App.vue
    └── package.json
```

## Reference Workstation

| Component | Specification |
|---|---|
| GPU | NVIDIA GeForce RTX 5090 |
| VRAM | 32 GB |
| CPU | Intel Core i7-14700K |
| RAM | 64 GB DDR5 |
| OS | Ubuntu 24.04 LTS |

## Roadmap

- [x] Hardware monitoring
- [x] Terminal dashboard
- [x] FastAPI backend
- [x] WebSocket communication
- [x] Web dashboard
- [x] Real-time performance charts
- [ ] Benchmark session management
- [ ] Peak and average metrics
- [ ] GPU energy consumption tracking
- [ ] JSON and CSV exports
- [ ] FLUX image generation benchmark
- [ ] Wan video generation benchmark
- [ ] Ollama inference benchmark
- [ ] ACE-Step music generation benchmark
- [ ] XTTS voice generation benchmark
- [ ] Hardware comparison dashboard
- [ ] Automatic workstation detection

## Current Version

**v0.2.0 — Benchmark Sessions (In Development)**

The current development version supports real-time hardware monitoring, persistent SQLite storage, automatic hardware detection, and benchmark session management through a REST API.

Benchmark recording, performance reports, historical data visualization, and result exports are currently under development.

Some workstation specifications are still hardcoded in the frontend and will be replaced with dynamically detected hardware information.

---

Developed by SAYAN Technology.

Part of the SAYAN ecosystem.

© 2026 SAYAN — All rights reserved.