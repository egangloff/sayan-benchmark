
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import type { ComfyUIStatus } from '../types/comfyui'


export const useComfyUIStore = defineStore('comfyui', () => {
  const state = ref<ComfyUIStatus | null>(null)
  const elapsed = ref(0)
  const connectionError = ref<string | null>(null)

  let pollingTimer: ReturnType<typeof setTimeout> | null = null
  let clockTimer: ReturnType<typeof setInterval> | null = null
  let controller: AbortController | null = null

  let running = false
  let baseElapsed = 0
  let synchronizedAt = 0

  const status = computed(() => {
    if (connectionError.value) return 'offline'
    return state.value?.status ?? 'offline'
  })

  const connected = computed(() =>
    !connectionError.value && state.value?.connected === true
  )

  const generating = computed(() =>
    status.value === 'generating'
  )

  const formattedElapsed = computed(() => {
    const totalMs = Math.floor(
      Math.max(0, elapsed.value) * 1000 + 0.0001
    )

    const hours = Math.floor(totalMs / 3600000)
    const minutes = Math.floor((totalMs % 3600000) / 60000)
    const seconds = Math.floor((totalMs % 60000) / 1000)
    const milliseconds = totalMs % 1000

    return [
      String(hours).padStart(2, '0'),
      String(minutes).padStart(2, '0'),
      String(seconds).padStart(2, '0'),
    ].join(':') + '.' + String(milliseconds).padStart(3, '0')
  })

  function updateClock() {
    if (!generating.value) return

    elapsed.value =
      baseElapsed +
      (performance.now() - synchronizedAt) / 1000
  }

  async function sync() {
    if (!running) return

    const request = new AbortController()
    controller = request

    const timeout = setTimeout(() => request.abort(), 3000)

    try {
      const response = await fetch('/api/comfyui/status', {
        signal: request.signal,
        cache: 'no-store',
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`)
      }

      const data: ComfyUIStatus = await response.json()

      if (!running || controller !== request) return

      state.value = data
      connectionError.value = null

      baseElapsed = data.duration ?? data.elapsed
      synchronizedAt = performance.now()

      elapsed.value = baseElapsed

    } catch (error) {
      if (!running || controller !== request) return

      connectionError.value =
        error instanceof Error
          ? error.message
          : 'Connection failed'

    } finally {
      clearTimeout(timeout)

      if (controller === request) {
        controller = null

        if (running) {
          pollingTimer = setTimeout(sync, 500)
        }
      }
    }
  }

  function start() {
    if (running) return

    running = true

    void sync()

    clockTimer = setInterval(updateClock, 33)
  }

  function stop() {
    running = false

    if (pollingTimer !== null) {
      clearTimeout(pollingTimer)
      pollingTimer = null
    }

    if (clockTimer !== null) {
      clearInterval(clockTimer)
      clockTimer = null
    }

    controller?.abort()
    controller = null
  }

  return {
    state,
    status,
    connected,
    generating,
    elapsed,
    formattedElapsed,
    connectionError,
    start,
    stop,
  }
})
