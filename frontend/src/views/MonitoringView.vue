
<script setup lang="ts">
import { storeToRefs } from 'pinia'

import {
  Activity,
  MemoryStick,
  Thermometer,
  Zap,
  Cpu,
  Server,
} from 'lucide-vue-next'

import MetricCard from '../components/MetricCard.vue'
import PerformanceChart from '../components/PerformanceChart.vue'

import { useMonitoringStore } from '../stores/monitoring'
import WorkstationInfo from '../components/WorkstationInfo.vue'
import { useWorkstationStore } from '../stores/workstation'

const store = useMonitoringStore()
const workstationStore = useWorkstationStore()

const { workstation } = storeToRefs(workstationStore)

const { metrics, history, status } = storeToRefs(store)
</script>

<template>
  <div class="flex h-full min-h-0 flex-col gap-4">

    <template v-if="metrics">

      <!-- Workstation -->
      <WorkstationInfo
        v-if="workstation"
        :workstation="workstation"
        compact
        />

        <div
        v-else
        class="shrink-0 rounded-xl border border-slate-800
                bg-[#131c29] p-4 text-sm text-slate-400"
        >
        {{
            workstationStore.error
            || 'Detecting workstation hardware...'
        }}
        </div>

      <p
        v-if="status !== 'connected'"
        class="shrink-0 text-sm text-yellow-400"
      >
        Connection lost — displaying last received metrics.
      </p>

      <!-- Metric cards -->
      <section class="grid shrink-0 grid-cols-3 gap-4">

        <MetricCard
          label="GPU Load"
          :value="metrics.gpu.utilization"
          unit="%"
          :percent="metrics.gpu.utilization"
          color="#4ade80"
          :icon="Activity"
        />

        <MetricCard
          label="VRAM Usage"
          :value="metrics.gpu.memory_used.toFixed(2)"
          :unit="`/ ${metrics.gpu.memory_total.toFixed(2)} GiB`"
          :percent="
            metrics.gpu.memory_used /
            metrics.gpu.memory_total * 100
          "
          color="#38bdf8"
          :icon="MemoryStick"
        />

        <MetricCard
          label="GPU Temperature"
          :value="metrics.gpu.temperature"
          unit="°C"
          :percent="metrics.gpu.temperature"
          :color="
            metrics.gpu.temperature >= 85
              ? '#f87171'
              : '#fbbf24'
          "
          :icon="Thermometer"
        />

        <MetricCard
          label="Power Draw"
          :value="metrics.gpu.power.toFixed(1)"
          :unit="`/ ${metrics.gpu.power_limit} W`"
          :percent="
            metrics.gpu.power /
            metrics.gpu.power_limit * 100
          "
          color="#c084fc"
          :icon="Zap"
        />

        <MetricCard
          label="CPU Load"
          :value="metrics.cpu.utilization.toFixed(1)"
          unit="%"
          :percent="metrics.cpu.utilization"
          color="#4ade80"
          :icon="Cpu"
        />

        <MetricCard
          label="System RAM"
          :value="metrics.memory.used.toFixed(2)"
          :unit="`/ ${metrics.memory.total.toFixed(2)} GiB`"
          :percent="metrics.memory.utilization"
          color="#38bdf8"
          :icon="Server"
        />

      </section>

      <!-- History -->
      <PerformanceChart
        :history="history"
        class="min-h-0 flex-1"
      />

    </template>

    <div
      v-else
      class="flex flex-1 items-center justify-center
             text-slate-400"
    >
      Waiting for workstation metrics...
    </div>

  </div>
</template>
