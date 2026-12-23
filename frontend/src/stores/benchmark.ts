import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

import { benchmarkApi, ApiError } from '../services/api'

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
    const syncing = ref(false)
    const synchronized = ref(false)

    const connectionError = ref<string | null>(null)
    const operationError = ref<string | null>(null)

    let pollingTimer: ReturnType<typeof setTimeout> | null = null
    let polling = false

    const error = computed(() =>
      connectionError.value ?? operationError.value,
    )

    const formattedElapsed = computed(() => {
      const seconds = Math.floor(elapsed.value)

      const hours = Math.floor(seconds / 3600)
      const minutes = Math.floor((seconds % 3600) / 60)
      const remaining = seconds % 60

      return [hours, minutes, remaining]
        .map(value => String(value).padStart(2, '0'))
        .join(':')
    })

    const isAutomatic = computed(() =>
      activeBenchmark.value?.parameters?.automatic === true,
    )
    
    const canStart = computed(() =>
      synchronized.value &&
      !recording.value &&
      !loading.value &&
      !syncing.value,
    )

    const canStop = computed(() =>
      synchronized.value &&
      recording.value &&
      !!activeBenchmark.value &&
      !isAutomatic.value &&
      !loading.value &&
      !syncing.value,
    )

    function isConnectionError(err: unknown): boolean {
      return (
        err instanceof TypeError ||
        (
          err instanceof ApiError &&
          [502, 503, 504].includes(err.status)
        )
      )
    }

    function setConnectionError(err: unknown) {
      synchronized.value = false

      connectionError.value = isConnectionError(err)
        ? 'Backend connection lost. Waiting for reconnection...'
        : err instanceof Error
          ? err.message
          : 'Unable to synchronize benchmark state'
    }

    function setOperationError(err: unknown) {
      if (isConnectionError(err)) {
        setConnectionError(err)
        return
      }

      operationError.value = err instanceof Error
        ? err.message
        : 'An unexpected error occurred'
    }

    function clearError() {
      operationError.value = null
    }

    async function syncActive() {
      if (syncing.value || loading.value) return

      syncing.value = true

      try {
        const active = await benchmarkApi.active()

        let current: Benchmark | null = null

        if (active.recording && active.benchmark_id) {
          current =
            activeBenchmark.value?.id === active.benchmark_id
              ? activeBenchmark.value
              : await benchmarkApi.get(active.benchmark_id)
        }

        if (pendingBenchmark.value) {
          if (
            pendingBenchmark.value.id === active.benchmark_id
          ) {
            pendingBenchmark.value = null
          } else {
            try {
              const pending = await benchmarkApi.get(
                pendingBenchmark.value.id,
              )

              pendingBenchmark.value =
                pending.status === 'pending'
                  ? pending
                  : null

            } catch (err) {
              if (
                err instanceof ApiError &&
                err.status === 404
              ) {
                pendingBenchmark.value = null
              } else {
                throw err
              }
            }
          }
        }

        activeBenchmark.value = current
        recording.value = active.recording
        elapsed.value = active.elapsed

        synchronized.value = true
        connectionError.value = null

      } catch (err) {
        setConnectionError(err)

      } finally {
        syncing.value = false
      }
    }

    async function startBenchmark(data: BenchmarkCreate) {
      if (!canStart.value) return

      loading.value = true
      clearError()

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
        setOperationError(err)

      } finally {
        loading.value = false
        await syncActive()
      }
    }

    async function stopBenchmark() {
      if (!canStop.value || !activeBenchmark.value) {
        return null
      }

      loading.value = true
      clearError()

      try {
        const benchmark = await benchmarkApi.stop(
          activeBenchmark.value.id,
        )

        elapsed.value = benchmark.duration ?? 0
        recording.value = false
        activeBenchmark.value = null

        return benchmark

      } catch (err) {
        setOperationError(err)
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
      syncing,
      synchronized,
      connectionError,
      operationError,
      error,
      formattedElapsed,
      isAutomatic,
      canStart,
      canStop,
      clearError,
      startBenchmark,
      stopBenchmark,
      startPolling,
      stopPolling,
    }
  },
)