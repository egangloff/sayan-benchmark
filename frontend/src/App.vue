
<script setup lang="ts">
import { onMounted, onUnmounted, watch } from 'vue'

import AppHeader from './components/AppHeader.vue'
import AppFooter from './components/AppFooter.vue'

import { useMonitoringStore } from './stores/monitoring'
import { useBenchmarkStore } from './stores/benchmark'

import { useWorkstationStore } from './stores/workstation'

const workstation = useWorkstationStore()
const monitoring = useMonitoringStore()
const benchmark = useBenchmarkStore()

onMounted(() => {
  monitoring.start()
  benchmark.startPolling()
  void workstation.load()
})

onUnmounted(() => {
  monitoring.stop()
  benchmark.stopPolling()
})

watch(
  () => monitoring.status,
  status => {
    if (status === 'connected') {
      void workstation.load()
    }
  },
)
</script>

<template>
  <main class="h-dvh overflow-hidden bg-[#0b1018] text-slate-100">

    <div
      class="mx-auto flex h-full max-w-[1920px]
             flex-col gap-4 p-5"
    >

      <AppHeader />

      <div
        class="min-h-0 flex-1"
        :class="
          ['monitoring', 'benchmark'].includes(
            String($route.name)
          )
            ? 'overflow-hidden'
            : 'overflow-y-auto'
        "
      >
        <RouterView />
      </div>

      <AppFooter />

    </div>

  </main>
</template>
