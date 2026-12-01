<script setup lang="ts">
import {
  computed,
  onMounted,
  onUnmounted,
  watch,
} from 'vue'

import { useRoute } from 'vue-router'

import AppHeader from './components/AppHeader.vue'
import AppFooter from './components/AppFooter.vue'

import { useMonitoringStore } from './stores/monitoring'
import { useBenchmarkStore } from './stores/benchmark'
import { useWorkstationStore } from './stores/workstation'

const route = useRoute()

const workstation = useWorkstationStore()
const monitoring = useMonitoringStore()
const benchmark = useBenchmarkStore()

const isOverlay = computed(() =>
  route.name === 'overlay' ||
  route.name === 'generation-overlay'
)

function syncLayout() {
  document.documentElement.classList.toggle(
    'overlay-mode',
    isOverlay.value,
  )

  if (isOverlay.value) {
    benchmark.stopPolling()
  } else {
    benchmark.startPolling()
    void workstation.load()
  }
}

onMounted(() => {
  monitoring.start()
  syncLayout()
})

onUnmounted(() => {
  monitoring.stop()
  benchmark.stopPolling()

  document.documentElement.classList.remove(
    'overlay-mode',
  )
})

watch(isOverlay, syncLayout)

watch(
  () => monitoring.status,
  status => {
    if (status === 'connected' && !isOverlay.value) {
      void workstation.load()
    }
  },
)
</script>

<template>

  <!-- OBS overlay -->
  <RouterView v-if="isOverlay" />

  <!-- Main application -->
  <main
    v-else
    class="h-dvh overflow-hidden
           bg-[#0b1018] text-slate-100"
  >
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