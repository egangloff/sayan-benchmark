
<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'

import { useMonitoringStore } from '../stores/monitoring'
import OverlayMetric from '../components/OverlayMetric.vue'

const route = useRoute()
const store = useMonitoringStore()

const { metrics, status } = storeToRefs(store)

const layout = computed(() => {
  switch (route.query.layout) {
    case 'banner':
      return 'banner'
    case 'horizontal':
      return 'horizontal'
    default:
      return 'vertical'
  }
})

const banner = computed(() => layout.value === 'banner')

const containerClass = computed(() => {
  switch (layout.value) {
    case 'banner':
      return 'w-[1920px] h-[200px] justify-between'
    case 'horizontal':
      return 'w-[1100px]'
    default:
      return 'w-[320px]'
  }
})

const gridClass = computed(() => {
  switch (layout.value) {
    case 'banner':
      return 'grid-cols-8 gap-6'
    case 'horizontal':
      return 'grid-cols-4 gap-4'
    default:
      return 'grid-cols-1 gap-4'
  }
})

const gpu = computed(() => metrics.value?.gpu)
const cpu = computed(() => metrics.value?.cpu)
const memory = computed(() => metrics.value?.memory)

const ready = computed(() =>
  status.value === 'connected' && metrics.value !== null,
)

const temperatureColor = computed(() => {
  const temperature = gpu.value?.temperature ?? 0

  if (temperature >= 85) return '#f87171'
  if (temperature >= 75) return '#fbbf24'

  return '#4ade80'
})

function ratio(value: number, total: number): number {
  return total > 0 ? (value / total) * 100 : 0
}
</script>

<template>
  <section
    class="inline-flex box-border flex-col gap-4 rounded-xl
           border border-slate-700/60
           bg-[#080d15]/90 p-4 text-slate-100"
    :class="containerClass"
  >

    <!-- Branding -->
    <header
      class="flex items-center justify-between gap-3"
      :class="banner ? 'border-b border-slate-700/60 pb-3' : ''"
    >
      <div>
        <h1
          class="font-bold tracking-tight"
          :class="banner ? 'text-2xl' : 'text-lg'"
        >
          SAYAN
          <span class="text-sky-400">BENCHMARK</span>
        </h1>

        <p
          class="uppercase tracking-[0.25em] text-slate-500"
          :class="banner ? 'text-xs' : 'text-[9px]'"
        >
          SAYAN Technology
        </p>
      </div>

      <!-- GPU name and connection status -->
      <div class="flex items-center gap-3">
        <span
          v-if="banner && ready && gpu"
          class="text-lg font-semibold text-slate-300"
        >
          {{ gpu.name }}
        </span>

        <div
          class="h-2 w-2 shrink-0 rounded-full"
          :class="ready
            ? 'bg-green-400'
            : 'bg-yellow-400'"
        />
      </div>
    </header>

    <!-- Hardware telemetry -->
    <template v-if="ready && gpu && cpu && memory">

      <!-- GPU name for compact layouts -->
      <div
        v-if="!banner"
        class="border-t border-slate-700/60 pt-3
               text-xs font-semibold text-slate-300"
      >
        {{ gpu.name }}
      </div>

      <!-- Metrics grid -->
      <div
        class="grid"
        :class="gridClass"
      >

        <OverlayMetric
          label="GPU Load"
          :value="gpu.utilization.toFixed(0)"
          unit="%"
          color="#38bdf8"
          :progress="gpu.utilization"
          :banner="banner"
        />

        <OverlayMetric
          label="GPU Temperature"
          :value="gpu.temperature.toFixed(0)"
          unit="°C"
          :color="temperatureColor"
          :progress="gpu.temperature"
          :banner="banner"
        />

        <OverlayMetric
          label="VRAM"
          :value="gpu.memory_used.toFixed(1)"
          :unit="`/ ${gpu.memory_total.toFixed(0)} GB`"
          color="#c084fc"
          :progress="ratio(
            gpu.memory_used,
            gpu.memory_total,
          )"
          :banner="banner"
        />

        <OverlayMetric
          label="GPU Power"
          :value="gpu.power.toFixed(0)"
          unit="W"
          color="#fb923c"
          :progress="ratio(
            gpu.power,
            gpu.power_limit,
          )"
          :banner="banner"
        />

        <OverlayMetric
          label="GPU Clock"
          :value="gpu.clock.toFixed(0)"
          unit="MHz"
          color="#38bdf8"
          :banner="banner"
        />

        <OverlayMetric
          label="CPU Load"
          :value="cpu.utilization.toFixed(0)"
          unit="%"
          color="#fbbf24"
          :progress="cpu.utilization"
          :banner="banner"
        />

        <OverlayMetric
          label="CPU Frequency"
          :value="cpu.frequency.toFixed(0)"
          unit="MHz"
          color="#fbbf24"
          :banner="banner"
        />

        <OverlayMetric
          label="System RAM"
          :value="memory.used.toFixed(1)"
          :unit="`/ ${memory.total.toFixed(0)} GB`"
          color="#2dd4bf"
          :progress="memory.utilization"
          :banner="banner"
        />

      </div>

    </template>

    <!-- Connection fallback -->
    <div
      v-else
      class="flex flex-1 items-center justify-center
             py-4 text-center text-xs uppercase
             tracking-wider text-yellow-400"
    >
      Waiting for telemetry...
    </div>

  </section>
</template>
