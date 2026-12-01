
import asyncio
import unittest
from unittest.mock import patch

import httpx

from services.comfyui import ComfyUIMonitor


class TestComfyUIMonitor(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.monitor = ComfyUIMonitor()

        self.queue = {
            "queue_running": [],
            "queue_pending": [],
        }

        self.history = {}
        self.unavailable = False

        self.client = httpx.AsyncClient(
            base_url=self.monitor.base_url,
            transport=httpx.MockTransport(self.handle_request),
        )

    async def asyncTearDown(self):
        await self.client.aclose()

    def handle_request(self, request):
        if self.unavailable:
            raise httpx.ConnectError(
                "ComfyUI unavailable",
                request=request,
            )

        path = request.url.path

        if path == "/queue":
            return httpx.Response(200, json=self.queue)

        if path == "/history":
            history = dict(
                list(self.history.items())[-1:]
            )

            return httpx.Response(200, json=history)

        if path.startswith("/history/"):
            prompt_id = path.rsplit("/", 1)[-1]

            entry = (
                {prompt_id: self.history[prompt_id]}
                if prompt_id in self.history
                else {}
            )

            return httpx.Response(200, json=entry)

        return httpx.Response(404)

    def start_generation(self, prompt_id="prompt-1"):
        self.queue["queue_running"] = [
            [1, prompt_id, {}, {}, []]
        ]

    def finish_generation(
        self,
        prompt_id="prompt-1",
        event="execution_success",
        started_at=100000,
        finished_at=105000,
        cached_nodes=None,
        error=None,
    ):
        messages = [
            [
                "execution_start",
                {
                    "prompt_id": prompt_id,
                    "timestamp": started_at,
                },
            ],
        ]

        if cached_nodes is not None:
            messages.append([
                "execution_cached",
                {
                    "prompt_id": prompt_id,
                    "nodes": cached_nodes,
                    "timestamp": started_at,
                },
            ])

        terminal_data = {
            "prompt_id": prompt_id,
            "timestamp": finished_at,
        }

        if error is not None:
            terminal_data["exception_message"] = error

        messages.append([event, terminal_data])

        self.history[prompt_id] = {
            "status": {
                "status_str": (
                    "success"
                    if event == "execution_success"
                    else "error"
                ),
                "completed": event == "execution_success",
                "messages": messages,
            },
        }

        self.queue["queue_running"] = []

    async def test_initial_offline_state(self):
        state = self.monitor.get_status()

        self.assertFalse(state.connected)
        self.assertEqual(state.status, "offline")
        self.assertIsNone(state.prompt_id)
        self.assertEqual(state.elapsed, 0.0)

    async def test_idle_connection(self):
        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertTrue(state.connected)
        self.assertEqual(state.status, "idle")
        self.assertEqual(state.queue_running, 0)
        self.assertEqual(state.queue_pending, 0)

    async def test_existing_history_is_ignored(self):
        self.finish_generation("old-prompt")

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "idle")
        self.assertIsNone(state.prompt_id)

    async def test_generation_start(self):
        await self.monitor.poll(self.client)

        self.start_generation()

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertTrue(state.connected)
        self.assertEqual(state.status, "generating")
        self.assertEqual(state.prompt_id, "prompt-1")
        self.assertIsNotNone(state.started_at)
        self.assertEqual(state.queue_running, 1)

    async def test_live_elapsed_time(self):
        await self.monitor.poll(self.client)

        self.start_generation()

        with patch(
            "services.comfyui.time.monotonic",
            return_value=100.0,
        ):
            await self.monitor.poll(self.client)

        with patch(
            "services.comfyui.time.monotonic",
            return_value=102.5,
        ):
            state = self.monitor.get_status()

        self.assertAlmostEqual(state.elapsed, 2.5)

    async def test_generation_completion(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.finish_generation()
        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "completed")
        self.assertEqual(state.prompt_id, "prompt-1")
        self.assertAlmostEqual(state.duration, 5.0)
        self.assertAlmostEqual(state.elapsed, 5.0)
        self.assertEqual(state.queue_running, 0)
        self.assertIsNone(state.error)

    async def test_cached_nodes(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.finish_generation(
            cached_nodes=["4", "5", "12"],
        )

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "completed")
        self.assertEqual(state.cached_nodes, 3)

    async def test_generation_error(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.finish_generation(
            event="execution_error",
            error="CUDA out of memory",
        )

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "error")
        self.assertEqual(
            state.error,
            "CUDA out of memory",
        )
        self.assertAlmostEqual(state.duration, 5.0)

    async def test_generation_interruption(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.finish_generation(
            event="execution_interrupted",
        )

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "interrupted")
        self.assertAlmostEqual(state.duration, 5.0)

    async def test_short_generation(self):
        await self.monitor.poll(self.client)

        self.finish_generation(
            prompt_id="short-prompt",
            started_at=100000,
            finished_at=100250,
        )

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "completed")
        self.assertEqual(state.prompt_id, "short-prompt")
        self.assertAlmostEqual(state.duration, 0.25)

    async def test_delayed_history(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.queue["queue_running"] = []

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "generating")
        self.assertEqual(state.queue_running, 0)

        self.finish_generation()
        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "completed")
        self.assertAlmostEqual(state.duration, 5.0)

    async def test_pending_queue(self):
        self.queue["queue_pending"] = [
            [1, "pending-1", {}, {}, []],
            [2, "pending-2", {}, {}, []],
        ]

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "idle")
        self.assertEqual(state.queue_pending, 2)

    async def test_consecutive_generations(self):
        await self.monitor.poll(self.client)

        self.start_generation("prompt-1")
        await self.monitor.poll(self.client)

        self.finish_generation("prompt-1")
        self.start_generation("prompt-2")

        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "generating")
        self.assertEqual(state.prompt_id, "prompt-2")

        self.finish_generation("prompt-2")
        await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertEqual(state.status, "completed")
        self.assertEqual(state.prompt_id, "prompt-2")

    async def test_completed_duration_remains_stable(self):
        await self.monitor.poll(self.client)

        self.finish_generation()
        await self.monitor.poll(self.client)

        first = self.monitor.get_status()

        await self.monitor.poll(self.client)

        second = self.monitor.get_status()

        self.assertEqual(first.elapsed, second.elapsed)
        self.assertEqual(first.duration, second.duration)
        self.assertEqual(second.status, "completed")

    async def test_status_snapshot_is_independent(self):
        await self.monitor.poll(self.client)

        state = self.monitor.get_status()
        state.connected = False

        self.assertTrue(
            self.monitor.get_status().connected
        )

    
    async def test_disconnection_and_reconnection(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        observed = []

        async def simulated_sleep(delay):
            observed.append(self.monitor.get_status())

            if len(observed) == 1:
                self.unavailable = False
                self.queue["queue_running"] = []

            else:
                raise asyncio.CancelledError

        self.unavailable = True

        reconnect_client = httpx.AsyncClient(
            base_url=self.monitor.base_url,
            transport=httpx.MockTransport(self.handle_request),
        )

        with patch(
            "services.comfyui.httpx.AsyncClient",
            return_value=reconnect_client,
        ), patch(
            "services.comfyui.asyncio.sleep",
            side_effect=simulated_sleep,
        ):
            with self.assertRaises(asyncio.CancelledError):
                await self.monitor.run()

        self.assertEqual(len(observed), 2)

        self.assertFalse(observed[0].connected)
        self.assertEqual(observed[0].status, "offline")
        self.assertIsNone(observed[0].prompt_id)

        self.assertTrue(observed[1].connected)
        self.assertEqual(observed[1].status, "idle")


    async def test_missing_history_timeout(self):
        await self.monitor.poll(self.client)

        self.start_generation()
        await self.monitor.poll(self.client)

        self.queue["queue_running"] = []

        with patch(
            "services.comfyui.time.monotonic",
            return_value=100.0,
        ):
            await self.monitor.poll(self.client)

        self.assertEqual(
            self.monitor.get_status().status,
            "generating",
        )

        with patch(
            "services.comfyui.time.monotonic",
            return_value=111.0,
        ):
            await self.monitor.poll(self.client)

        state = self.monitor.get_status()

        self.assertTrue(state.connected)
        self.assertEqual(state.status, "interrupted")
        self.assertIsNone(state.duration)
        self.assertEqual(
            state.error,
            "Generation history unavailable",
        )

        self.assertIsNone(
            self.monitor._active_prompt_id
        )


if __name__ == "__main__":
    unittest.main()
