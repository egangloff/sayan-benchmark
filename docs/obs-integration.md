
# OBS Integration

**SAYAN Benchmark — v0.3.0**

## 1. Overview

SAYAN Benchmark provides dedicated browser-source overlays for OBS Studio.

These overlays allow content creators, hardware reviewers and AI workstation operators to display real-time hardware telemetry and automatic ComfyUI generation timing during video recording and live streaming.

The overlays operate independently of the main web dashboard.

## 2. Features

- Real-time hardware telemetry.
- Transparent browser-source backgrounds.
- Multiple hardware overlay layouts.
- Full HD hardware telemetry banner.
- Automatic ComfyUI generation timer.
- Automatic backend reconnection.
- Independent overlay URLs.
- Consistent SAYAN visual identity.
- No OBS plugin development required.

## 3. Requirements

- Running SAYAN Benchmark backend.
- Running SAYAN Benchmark frontend.
- OBS Studio with Browser Source support.
- Compatible screen or window capture support.
- ComfyUI for automatic generation timing.

ComfyUI is not required for standard hardware telemetry overlays.

### Reference Environment

| Component | Configuration |
|---|---|
| Operating System | Ubuntu 24.04.5 LTS |
| Display Server | Wayland |
| Desktop Environment | GNOME |
| OBS Studio | 32.2.0 |
| GPU | NVIDIA GeForce RTX 5090 |
| Canvas Resolution | 1920 × 1080 |
| Overlay Frame Rate | 30 FPS |

Other configurations may work but have not been comprehensively validated.

## 4. Architecture

OBS integration uses standard browser sources.

```text
Hardware Monitors
        |
        v
FastAPI Backend
        |
        | WebSocket
        v
Vue Hardware Overlay
        |
        v
OBS Browser Source
```

The generation timer uses a separate monitoring pipeline.

```text
ComfyUI API
        |
        | HTTP Polling
        v
ComfyUI Monitoring Service
        |
        v
FastAPI Status Endpoint
        |
        | HTTP Polling
        v
Vue Generation Timer
        |
        v
OBS Browser Source
```

OBS does not communicate directly with NVML or the ComfyUI execution queue.

All monitoring operations are handled by SAYAN Benchmark.

## 5. Starting SAYAN Benchmark

Both the backend and frontend must remain operational while OBS uses the overlays.

### Terminal 1 — Backend

```bash
cd ~/www/sayan-benchmark
source .venv/bin/activate

uvicorn api:app \
  --host 127.0.0.1 \
  --port 8005
```

### Terminal 2 — Frontend

```bash
cd ~/www/sayan-benchmark/frontend
pnpm dev
```

Verify backend availability:

```bash
curl -s http://localhost:8005/api/health
```

The terminal dashboard is not required for OBS integration.

## 6. Available Overlays

All overlay URLs use the following frontend base address:

```text
http://localhost:5173
```

| Overlay | Route | Recommended Source Size |
|---|---|---|
| Vertical | `/overlay` | 340 × 600 |
| Horizontal | `/overlay?layout=horizontal` | 1120 × 260 |
| Full HD Banner | `/overlay?layout=banner` | 1920 × 200 |
| Generation Timer | `/overlay/generation` | 420 × 140 |

Recommended Browser Source frame rate: 30 FPS.

The source dimensions include sufficient space for the corresponding overlay layout.

## 7. Hardware Telemetry

The hardware overlays display the following measurements.

| Metric | Unit |
|---|---|
| GPU utilization | % |
| GPU temperature | °C |
| VRAM usage | GB |
| GPU power consumption | W |
| GPU clock speed | MHz |
| CPU utilization | % |
| CPU frequency | MHz |
| System memory usage | GB |

The detected GPU name is also displayed.

Hardware measurements are collected approximately once per second.

The Browser Source frame rate does not change the hardware sampling frequency.

### 7.1 Visual Indicators

The overlays use consistent colors to distinguish hardware metrics.

| Metric | Color |
|---|---|
| GPU utilization | Blue |
| GPU clock speed | Blue |
| VRAM | Purple |
| GPU power | Orange |
| CPU utilization | Yellow |
| CPU frequency | Yellow |
| System memory | Teal |

GPU temperature uses dynamic color indicators.

| Temperature | Color |
|---|---|
| Below 75°C | Green |
| 75°C to below 85°C | Yellow |
| 85°C and above | Red |

These thresholds are visual indicators only.

They do not represent universal GPU operating limits or automatic thermal protection mechanisms.

## 8. Vertical Overlay

URL:

```text
http://localhost:5173/overlay
```

Recommended Browser Source configuration:

| Property | Value |
|---|---|
| Name | SAYAN Hardware Vertical |
| Width | 340 |
| Height | 600 |
| FPS | 30 |

The vertical layout displays hardware metrics in a single column.

It is suitable for:

- Side panels.
- Technical demonstrations.
- Screen recordings.
- Custom streaming layouts.

## 9. Horizontal Overlay

URL:

```text
http://localhost:5173/overlay?layout=horizontal
```

Recommended Browser Source configuration:

| Property | Value |
|---|---|
| Name | SAYAN Hardware Horizontal |
| Width | 1120 |
| Height | 260 |
| FPS | 30 |

The horizontal layout displays hardware metrics in a compact four-column grid.

It is suitable for recording layouts where a full-width banner is not required.

## 10. Full HD Hardware Banner

URL:

```text
http://localhost:5173/overlay?layout=banner
```

Recommended Browser Source configuration:

| Property | Value |
|---|---|
| Name | SAYAN Hardware Banner |
| Width | 1920 |
| Height | 200 |
| FPS | 30 |

The banner displays eight hardware metrics in a single horizontal row.

It is designed for a 1920 × 1080 recording canvas.

### Recommended Position

| Property | Value |
|---|---:|
| Position X | 0 |
| Position Y | 880 |
| Width | 1920 |
| Height | 200 |
| Rotation | 0° |
| Positional Alignment | Top Left |

The banner occupies the bottom 200 pixels of the Full HD canvas.

## 11. ComfyUI Generation Timer

URL:

```text
http://localhost:5173/overlay/generation
```

Recommended Browser Source configuration:

| Property | Value |
|---|---|
| Name | SAYAN Generation Timer |
| Width | 420 |
| Height | 140 |
| FPS | 30 |

The generation timer displays:

- ComfyUI connection status.
- Current generation status.
- Elapsed generation time.
- Final execution duration.
- Cached node count after successful completion.

### 11.1 Timer Format

The timer uses the following format:

```text
HH:MM:SS.mmm
```

Example:

```text
00:04:37.285
```

The millisecond display represents the timer format and does not guarantee millisecond accuracy during live execution.

### 11.2 Generation States

| Status | Color | Description |
|---|---|---|
| Waiting | Gray | Waiting for execution |
| Generating | Blue | Generation in progress |
| Completed | Green | Successful execution |
| Error | Red | Execution failure |
| Interrupted | Yellow | Interrupted execution |
| Offline | Gray | Monitoring unavailable |

### 11.3 Automatic Operation

When a new ComfyUI workflow execution is detected:

1. The timer resets.
2. The status changes to Generating.
3. The elapsed time increases automatically.
4. The monitoring service detects execution completion.
5. The final duration is retrieved from ComfyUI history.
6. The timer stops automatically.
7. The completed duration remains visible.

No manual OBS interaction is required.

The live elapsed time is estimated.

The final duration is calculated from ComfyUI execution timestamps when available.

### 11.4 Recommended Position

For a Full HD canvas:

| Property | Value |
|---|---:|
| Position X | 1480 |
| Position Y | 20 |
| Width | 420 |
| Height | 140 |
| Rotation | 0° |
| Positional Alignment | Top Left |

This configuration provides a 20-pixel margin from the top and right edges.

## 12. Adding a Browser Source

In OBS Studio:

1. Select the desired scene.
2. Locate the Sources panel.
3. Click the Add button.
4. Select Browser.
5. Enter a source name.
6. Enter the overlay URL.
7. Configure the source width and height.
8. Enable a custom frame rate if necessary.
9. Set the frame rate to 30 FPS.
10. Confirm the source configuration.

The overlay should appear automatically.

The page background is transparent by design.

No additional chroma key filter is required.

## 13. Positioning an Overlay

To configure the exact position:

1. Select the Browser Source.
2. Right-click the source.
3. Open Transform.
4. Select Edit Transform.
5. Set the position and dimensions.
6. Set positional alignment to Top Left.
7. Confirm the transformation.

The Edit Transform dialog can also be opened using Ctrl+E with the source selected.

After positioning the overlay, lock the source to prevent accidental movement.

## 14. Recommended AI Benchmark Scene

Create a scene named:

```text
AI Benchmark
```

Recommended canvas resolution:

```text
1920 × 1080
```

### Source Configuration

| Source | Type | Purpose |
|---|---|---|
| ComfyUI Capture | Screen or Window Capture | Workflow demonstration |
| SAYAN Hardware Banner | Browser | Hardware telemetry |
| SAYAN Generation Timer | Browser | Automatic generation timing |
| Microphone | Audio Input | Optional narration |
| Face Camera | Video Capture | Optional presenter camera |

### Recommended Layout

```text
+------------------------------------------------+
|                             +----------------+ |
|                             | GENERATION     | |
|                             | TIMER          | |
|                             +----------------+ |
|                                                |
|                                                |
|               ComfyUI Workspace                |
|                                                |
|                                                |
|                                                |
|                             +----------------+ |
|                             | Optional       | |
|                             | Face Camera    | |
+-----------------------------+----------------+-+
| SAYAN HARDWARE TELEMETRY                       |
| GPU | TEMP | VRAM | POWER | CLOCK | CPU | RAM  |
+------------------------------------------------+
```

### Source Positions

| Source | X | Y | Width | Height |
|---|---:|---:|---:|---:|
| Hardware Banner | 0 | 880 | 1920 | 200 |
| Generation Timer | 1480 | 20 | 420 | 140 |
| Optional Face Camera | 1580 | 680 | 320 | 180 |

The face camera configuration is a suggested layout and is not required.

Adjust the workspace capture to prevent important workflow controls from being obscured by the overlays.

### Source Ordering

Recommended source order from top to bottom:

```text
SAYAN Generation Timer
SAYAN Hardware Banner
Optional Face Camera
ComfyUI Capture
```

Browser overlays must be placed above the workspace capture.

## 15. Capturing ComfyUI on Wayland

On Linux systems using Wayland, OBS can capture windows or screens through PipeWire.

Recommended procedure:

1. Open ComfyUI in the normal web browser.
2. Add a Screen Capture source using PipeWire.
3. Select the ComfyUI browser window when supported.
4. Adjust the source transformation.
5. Position the SAYAN overlays above the capture.

This approach preserves the existing ComfyUI browser session.

### Browser Source Alternative

ComfyUI can also be opened directly inside an OBS Browser Source.

However, OBS uses a separate browser environment.

This environment may have different:

- Local storage.
- Workflow state.
- Session data.
- Clipboard behavior.
- Browser interaction behavior.

For interactive workflow demonstrations, capturing the existing browser window is recommended.

## 16. Recommended Scene Collection

A complete technical video production workflow may use multiple OBS scenes.

| Scene | Purpose |
|---|---|
| AI Intro | Project introduction |
| AI Benchmark | Live workflow execution |
| AI Showcase | Generated image or video presentation |
| AI Results | Final benchmark analysis |
| Gaming Benchmark | Game capture with hardware telemetry |

These scenes are suggested production configurations.

SAYAN Benchmark does not automatically create or switch OBS scenes.

## 17. Recording an AI Benchmark

### Preparation

1. Start ComfyUI.
2. Start SAYAN Benchmark.
3. Open OBS Studio.
4. Select the AI Benchmark scene.
5. Verify hardware telemetry.
6. Verify generation timer connectivity.
7. Prepare the ComfyUI workflow.

### Recording

1. Start recording in OBS.
2. Start a manual hardware benchmark in SAYAN Benchmark if persistent measurements are required.
3. Execute the ComfyUI workflow.
4. Observe the automatic generation timer.
5. Wait for execution completion.
6. Stop the manual hardware benchmark if one was started.
7. Display the generated result.
8. Stop recording in OBS.

The generation timer and manual hardware benchmark timer are independent.

The manual benchmark may include preparation time before execution and additional time after completion.

Automatic synchronization of hardware benchmark sessions with ComfyUI execution is planned for a future release.

## 18. Recording Performance Considerations

OBS recording may affect benchmark results.

Potential sources of overhead include:

- Video encoding.
- Browser Source rendering.
- Screen capture.
- Scene composition.
- Audio processing.
- Recording storage activity.

Hardware-accelerated encoding may reduce CPU overhead but does not eliminate all recording-related resource usage.

For reproducible comparisons, document:

- Whether OBS was recording.
- Recording resolution.
- Recording frame rate.
- Video encoder.
- Encoder settings.
- Active browser sources.
- Other background applications.

Do not directly compare recorded and unrecorded benchmark runs without considering these differences.

## 19. Connection Management

### Hardware Overlay

The hardware overlay receives measurements through:

```text
/ws/metrics
```

The frontend automatically attempts to reconnect after a WebSocket disconnection.

### Generation Timer

The generation timer retrieves status through:

```text
/api/comfyui/status
```

The frontend synchronizes with the backend approximately every 500 milliseconds.

The visible timer is updated approximately every 33 milliseconds while a generation is running.

These intervals are approximate and may vary depending on system load and request latency.

The final duration is independent of the frontend rendering frequency.

## 20. Troubleshooting

### 20.1 Browser Source Is Missing

Verify that the installed OBS version includes Browser Source support.

Some Linux OBS packages may not include the browser component.

Use an OBS distribution that provides Browser Source functionality.

Review package dependencies before changing the OBS installation on an existing AI workstation.

### 20.2 Overlay Is Blank

Verify that the frontend is running:

```bash
curl -I http://localhost:5173
```

Open the overlay URL in a normal web browser.

Check the Browser Source dimensions and URL.

Refresh the Browser Source if necessary.

### 20.3 Overlay Displays Offline

Verify backend availability:

```bash
curl -s http://localhost:8005/api/health
```

Check whether the backend is listening:

```bash
ss -ltnp | grep :8005
```

If necessary, restart the backend.

### 20.4 Vite Reports ECONNREFUSED

Example error:

```text
Error: connect ECONNREFUSED 127.0.0.1:8005
```

This indicates that the frontend cannot connect to the backend at the configured address.

Verify that FastAPI is running on port 8005.

The overlays should reconnect automatically once the backend becomes available.

### 20.5 Generation Timer Remains Offline

Verify the ComfyUI API:

```bash
curl -s http://localhost:8188/queue
```

Verify the SAYAN monitoring endpoint:

```bash
curl -s http://localhost:8005/api/comfyui/status
```

The default monitored ComfyUI instance must be accessible at:

```text
http://127.0.0.1:8188
```

### 20.6 Timer Does Not Start

Verify that a new workflow execution is actually occurring.

A fully cached or extremely short execution may finish between polling intervals.

Check the ComfyUI execution history:

```bash
curl -s \
  'http://localhost:8188/history?max_items=1'
```

### 20.7 Timer Duration Changes at Completion

This is expected behavior.

Live timing is estimated from queue detection.

At completion, the estimated value is replaced by the duration calculated from ComfyUI execution timestamps when available.

### 20.8 Overlay Covers Important Controls

Adjust the Browser Source position.

Alternatively, resize or reposition the captured application workspace.

The overlay dimensions and positions are recommendations rather than mandatory configurations.

### 20.9 Screen Capture Does Not Work on Wayland

Verify:

- PipeWire availability.
- Desktop screen-sharing permissions.
- OBS screen capture support.
- Desktop portal configuration.

Try selecting the complete screen if individual window capture is unavailable.

## 21. Validation

The following functionality has been validated during v0.3.0 development:

- OBS Browser Source availability.
- Hardware telemetry rendering.
- Full HD hardware banner rendering.
- Transparent overlay backgrounds.
- ComfyUI window capture through PipeWire.
- Automatic backend reconnection.
- ComfyUI generation timer rendering.
- Automatic timer start.
- Automatic timer stop.
- Final execution duration retrieval.
- Independent hardware and generation overlays.

Extended testing across different OBS versions, display servers and workstation configurations remains ongoing.

## 22. Current Limitations

- The backend and frontend must remain operational.
- OBS scene configuration is manual.
- OBS recording start and stop are manually controlled.
- Hardware measurements are sampled approximately once per second.
- Live FPS and frametime overlays are not implemented.
- Live generation timing is estimated.
- ComfyUI generation progress percentage is unavailable.
- Generation timing is not persisted in the database.
- Automatic hardware benchmark recording is not implemented.
- Multiple short consecutive generations may be missed.
- Full HD is the primary reference layout.
- Additional resolutions have not been comprehensively validated.
- The application is intended for local use without authentication.

## 23. Future Improvements

Potential improvements include:

- Automatic OBS recording control.
- OBS WebSocket integration.
- Automatic scene switching.
- Benchmark result overlays.
- Live FPS and frametime overlays.
- Historical performance chart overlays.
- Additional overlay layouts.
- Configurable overlay themes.
- Responsive 4K and ultrawide layouts.
- Automatic ComfyUI hardware benchmark recording.
- Persistent generation history.
- Workload and model identification.
- Automated technical video production workflows.

## 24. Related Documentation

- [Installation Guide](installation.md)
- [User Guide](user-guide.md)
- [System Architecture](architecture.md)
- [Benchmark Methodology](benchmark-methodology.md)
- [Gaming Integration](gaming.md)
- [ComfyUI Integration](comfyui-integration.md)

---

Developed by **SAYAN Technology**.

Part of the **SAYAN ecosystem**.

© 2026 SAYAN — Licensed under GPL-3.0.
