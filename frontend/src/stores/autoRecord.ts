
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { comfyuiApi } from '../services/comfyui'

import type {
  AutoRecordConfig,
  AutoRecordStatus,
} from '../types/comfyui'

export const useAutoRecordStore = defineStore(
  'autoRecord',
  () => {
    const state = ref<AutoRecordStatus | null>(null)

    const loading = ref(false)
    const syncing = ref(false)
    const synchronized = ref(false)

    const error = ref<string | null>(null)
    const connectionError = ref<string | null>(null)

    let polling = false

    let pollingTimer:
      ReturnType<typeof setTimeout> | null = null

    let controller: AbortController | null = null

    const enabled = computed(() =>
      state.value?.config.enabled ?? false,
    )

    const recording = computed(() =>
      state.value?.recording ?? false,
    )

    const runCount = computed(() =>
      state.value?.run_count ?? 0,
    )

    const lastError = computed(() =>
      state.value?.last_error ?? null,
    )

    async function sync() {
      if (syncing.value || loading.value) return

      syncing.value = true

      const request = new AbortController()
      controller = request

      const timeout = setTimeout(
        () => request.abort(),
        3000,
      )

      try {
        const data = await comfyuiApi.getAutoRecord(
          request.signal,
        )

        if (controller !== request) return

        state.value = data
        synchronized.value = true
        connectionError.value = null

      } catch (err) {
        if (controller !== request) return

        synchronized.value = false

        connectionError.value =
          err instanceof Error
            ? err.message
            : 'Unable to synchronize Auto Record'

      } finally {
        clearTimeout(timeout)

        if (controller === request) {
          controller = null
          syncing.value = false
        }
      }
    }

    async function configure(
      config: AutoRecordConfig,
    ): Promise<boolean> {
      if (loading.value) return false

      controller?.abort()
      controller = null
      syncing.value = false

      loading.value = true
      error.value = null

      try {
        state.value =
          await comfyuiApi.configureAutoRecord(config)

        synchronized.value = true
        connectionError.value = null

        return true

      } catch (err) {
        error.value =
          err instanceof Error
            ? err.message
            : 'Unable to configure Auto Record'

        return false

      } finally {
        loading.value = false
        await sync()
      }
    }

    
    async function resetCounter(): Promise<boolean> {
        if (
            loading.value ||
            recording.value ||
            !synchronized.value
        ) {
            return false
        }

        controller?.abort()
        controller = null
        syncing.value = false

        loading.value = true
        error.value = null

        try {
            state.value = await comfyuiApi.resetCounter()

            synchronized.value = true
            connectionError.value = null

            return true

        } catch (err) {
            error.value =
            err instanceof Error
                ? err.message
                : 'Unable to reset run counter'

            return false

        } finally {
            loading.value = false
            await sync()
        }
        }
    
    async function poll() {
      if (!polling) return

      await sync()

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

      controller?.abort()
      controller = null
      syncing.value = false
    }

    return {
      state,
      loading,
      syncing,
      synchronized,
      enabled,
      recording,
      runCount,
      lastError,
      error,
      connectionError,
      configure,
      resetCounter,
      sync,
      startPolling,
      stopPolling,
    }
  },
)
