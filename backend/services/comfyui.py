
import asyncio
import logging
import time

import httpx

from schemas.comfyui import ComfyUIStatus

from services.auto_recorder import AutomaticBenchmarkRecorder


logger = logging.getLogger(__name__)


class ComfyUIMonitor:
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8188",
        poll_interval: float = 0.5,
        history_timeout: float = 10.0,
        auto_recorder: AutomaticBenchmarkRecorder | None = None,
    ):
        self.base_url = base_url
        self.poll_interval = poll_interval
        self.history_timeout = history_timeout
        self.auto_recorder = auto_recorder
        self.state = ComfyUIStatus()

        self._active_prompt_id: str | None = None
        self._started_monotonic: float | None = None
        self._last_history_id: str | None = None
        self._initialized = False
        self._history_wait_started: float | None = None

    def get_status(self) -> ComfyUIStatus:
        state = self.state.model_copy()

        if (
            state.status == "generating"
            and self._started_monotonic is not None
        ):
            state.elapsed = (
                time.monotonic() - self._started_monotonic
            )

        return state

    async def _get(self, client, path, params=None):
        response = await client.get(path, params=params)
        response.raise_for_status()
        return response.json()

    def _start_generation(self, prompt_id: str):
        self._active_prompt_id = prompt_id
        self._started_monotonic = time.monotonic()
        self._history_wait_started = None

        self.state = ComfyUIStatus(
            connected=True,
            status="generating",
            prompt_id=prompt_id,
            started_at=time.time(),
        )

        logger.info("ComfyUI generation started: %s", prompt_id)

    def _finish_generation(self, prompt_id: str, entry: dict):
        status = entry.get("status", {})
        messages = status.get("messages", [])
        self._history_wait_started = None

        started_at = None
        finished_at = None
        cached_nodes = 0
        error = None
        final_status = "error"

        for event, data in messages:
            timestamp = data.get("timestamp")

            if event == "execution_start":
                if timestamp is not None:
                    started_at = timestamp / 1000

            elif event == "execution_cached":
                cached_nodes += len(data.get("nodes", []))

            elif event == "execution_success":
                final_status = "completed"

                if timestamp is not None:
                    finished_at = timestamp / 1000

            elif event == "execution_error":
                final_status = "error"
                error = data.get(
                    "exception_message",
                    "Generation failed",
                )

                if timestamp is not None:
                    finished_at = timestamp / 1000

            elif event == "execution_interrupted":
                final_status = "interrupted"

                if timestamp is not None:
                    finished_at = timestamp / 1000

        if status.get("status_str") == "success":
            final_status = "completed"

        duration = None

        if started_at is not None and finished_at is not None:
            duration = max(0.0, finished_at - started_at)

        self.state = ComfyUIStatus(
            connected=True,
            status=final_status,
            prompt_id=prompt_id,
            started_at=started_at,
            finished_at=finished_at,
            elapsed=duration if duration is not None else 0.0,
            duration=duration,
            cached_nodes=cached_nodes,
            error=error,
        )

        self._active_prompt_id = None
        self._started_monotonic = None
        self._last_history_id = prompt_id

        logger.info(
            "ComfyUI generation finished: %s (%s seconds)",
            prompt_id,
            duration,
        )


    def _interrupt_missing_history(self):
        state = self.get_status()

        self.state = ComfyUIStatus(
            connected=True,
            status="interrupted",
            prompt_id=state.prompt_id,
            started_at=state.started_at,
            elapsed=state.elapsed,
            duration=None,
            error="Generation history unavailable",
        )

        logger.warning(
            "ComfyUI history unavailable: %s",
            self._active_prompt_id,
        )

        self._active_prompt_id = None
        self._started_monotonic = None
        self._history_wait_started = None


    async def poll(self, client: httpx.AsyncClient):
        queue = await self._get(client, "/queue")

        running = queue.get("queue_running", [])
        pending = queue.get("queue_pending", [])

        running_id = running[0][1] if running else None

        if not self._initialized:
            history = await self._get(
                client,
                "/history",
                params={"max_items": 1},
            )

            self._last_history_id = next(iter(history), None)
            self._initialized = True

            self.state = ComfyUIStatus(
                connected=True,
                status="idle",
            )

        if (
            self._active_prompt_id is not None
            and self._active_prompt_id != running_id
        ):
            prompt_id = self._active_prompt_id

            history = await self._get(
                client,
                f"/history/{prompt_id}",
            )

            if prompt_id in history:
                self._finish_generation(
                    prompt_id,
                    history[prompt_id],
                )

                if self.auto_recorder is not None:
                    await self.auto_recorder.finish(
                        prompt_id,
                        self.get_status(),
                    )
            else:
                now = time.monotonic()

                if self._history_wait_started is None:
                    self._history_wait_started = now

                waiting = now - self._history_wait_started

                if waiting >= self.history_timeout:
                    self._interrupt_missing_history()

                    if self.auto_recorder is not None:
                        await self.auto_recorder.finish(
                            prompt_id,
                            self.get_status(),
                        )

                else:
                    self.state.connected = True
                    self.state.queue_running = len(running)
                    self.state.queue_pending = len(pending)
                    return

        self._history_wait_started = None
        
        if running_id is not None:
            if running_id != self._active_prompt_id:
                self._start_generation(running_id)

                if self.auto_recorder is not None:
                    workflow = running[0][2]

                    await self.auto_recorder.start(
                        running_id,
                        workflow,
                    )

        else:
            # Detect short generations missed between polls.
            history = await self._get(
                client,
                "/history",
                params={"max_items": 1},
            )

            if history:
                prompt_id, entry = next(iter(history.items()))

                if prompt_id != self._last_history_id:
                    self._finish_generation(prompt_id, entry)

            if self.state.status == "offline":
                self.state.status = "idle"

        self.state.connected = True
        self.state.queue_running = len(running)
        self.state.queue_pending = len(pending)

    async def run(self):
        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=3.0,
        ) as client:
            while True:
                try:
                    await self.poll(client)

                except (httpx.HTTPError, ValueError, KeyError,
                        IndexError, TypeError) as exc:
                    if self.state.connected:
                        logger.warning(
                            "ComfyUI unavailable: %s", exc
                        )

                    self.state = ComfyUIStatus(
                        connected=False,
                        status="offline",
                    )

                    if (
                        self.auto_recorder is not None
                        and self.auto_recorder.active_prompt_id is not None
                    ):
                        await self.auto_recorder.finish(
                            self.auto_recorder.active_prompt_id,
                            self.get_status(),
                        )

                    self._active_prompt_id = None
                    self._started_monotonic = None
                    self._initialized = False

                await asyncio.sleep(self.poll_interval)
