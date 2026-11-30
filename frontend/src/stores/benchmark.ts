
import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

import { benchmarkApi } from '../services/api'

import type {
  Benchmark,
  BenchmarkCreate,
} from '../types/benchmark'

export const useBenchmarkStore = defineStore(
  'benchmark',
  () => {
    const activeBenchmark = ref<Benchmark | null>(null)
    const pendingBenchmark = ref<Benchmark | null>(null)
    const elapsed = ref(0)
    const recording = ref(false)
    const loading = ref(false)
    const synchronized = ref(false)
    const error = ref<string | null>(null)

    let pollingTimer: ReturnType<typeof setTimeout> | null = null
    let polling = false
    let syncing = false

    const formattedElapsed = computed(() => {
      const seconds = Math.floor(elapsed.value)

      const hours = Math.floor(seconds / 3600)
      const minutes = Math.floor((seconds % 3600) / 60)
      const remaining = seconds % 60

      return [hours, minutes, remaining]
        .map(value => String(value).padStart(2, '0'))
        .join(':')
    })

    function setError(err: unknown) {
      error.value = err instanceof Error
        ? err.message
        : 'An unexpected error occurred'
    }

    async function syncActive() {
      if (syncing || loading.value) return

      syncing = true

      try {
        const active = await benchmarkApi.active()

        recording.value = active.recording
        elapsed.value = active.elapsed

        if (active.recording && active.benchmark_id) {
          if (
            activeBenchmark.value?.id !== active.benchmark_id
          ) {
            activeBenchmark.value = await benchmarkApi.get(
              active.benchmark_id,
            )
          }

          if (
            pendingBenchmark.value?.id === active.benchmark_id
          ) {
            pendingBenchmark.value = null
          }
        } else {
          activeBenchmark.value = null
        }

        synchronized.value = true

      } catch (err) {
        synchronized.value = false
        setError(err)

      } finally {
        syncing = false
      }
    }

    async function startBenchmark(data: BenchmarkCreate) {
      if (
        recording.value ||
        loading.value ||
        syncing ||
        !synchronized.value
      ) return

      loading.value = true
      error.value = null

      try {
        const benchmark =
          pendingBenchmark.value ??
          await benchmarkApi.create(data)

        pendingBenchmark.value = benchmark

        activeBenchmark.value = await benchmarkApi.start(
          benchmark.id,
        )

        pendingBenchmark.value = null
        elapsed.value = 0
        recording.value = true

      } catch (err) {
        setError(err)

      } finally {
        loading.value = false
        await syncActive()
      }
    }

    async function stopBenchmark() {
      if (
        !activeBenchmark.value ||
        loading.value ||
        syncing
      ) return null

      loading.value = true
      error.value = null

      try {
        const benchmark = await benchmarkApi.stop(
          activeBenchmark.value.id,
        )

        elapsed.value = benchmark.duration ?? 0
        recording.value = false
        activeBenchmark.value = null

        return benchmark

      } catch (err) {
        setError(err)
        return null

      } finally {
        loading.value = false
        await syncActive()
      }
    }

    async function poll() {
      if (!polling) return

      await syncActive()

      if (polling) {
        pollingTimer = setTimeout(poll, 1000)
      }
    }

    function startPolling() {
      if (polling) return

      polling = true
      void poll()
    }

    function stopPolling() {
      polling = false

      if (pollingTimer !== null) {
        clearTimeout(pollingTimer)
        pollingTimer = null
      }
    }

    return {
      activeBenchmark,
      pendingBenchmark,
      elapsed,
      recording,
      loading,
      synchronized,
      error,
      formattedElapsed,
      startBenchmark,
      stopBenchmark,
      startPolling,
      stopPolling,
    }
  },
)
