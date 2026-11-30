
import { ref } from 'vue'
import { defineStore } from 'pinia'

import { workstationApi } from '../services/workstation'
import type { Workstation } from '../types/workstation'

export const useWorkstationStore = defineStore(
  'workstation',
  () => {
    const workstation = ref<Workstation | null>(null)
    const loading = ref(false)
    const error = ref<string | null>(null)

    async function load() {
      if (loading.value) return

      loading.value = true
      error.value = null

      try {
        workstation.value = await workstationApi.current()
      } catch (err) {
        error.value = err instanceof Error
          ? err.message
          : 'Unable to detect workstation'
      } finally {
        loading.value = false
      }
    }

    return {
      workstation,
      loading,
      error,
      load,
    }
  },
)
