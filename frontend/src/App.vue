
<script setup lang="ts">
import {
  Activity,
  MemoryStick,
  Thermometer,
  Zap,
  Cpu,
  Server,
} from 'lucide-vue-next'

import MetricCard from './components/MetricCard.vue'
import PerformanceChart from './components/PerformanceChart.vue'
import { useMonitoring } from './composables/useMonitoring'

import { version } from '../package.json'

const { metrics, history, status } = useMonitoring()

</script>

<template>
  <main class="h-dvh overflow-hidden bg-[#0b1018] text-slate-100">
    <div class="mx-auto flex h-full max-w-[1920px] flex-col gap-4 p-5">

      <!-- Header -->
      <header
        class="flex shrink-0 items-center justify-between
              border-b border-slate-800 pb-4"
      >
        <div>
          <h1 class="text-3xl font-bold tracking-tight">
            SAYAN
            <span class="text-sky-400">BENCHMARK</span>
          </h1>

          <p
            class="mt-2 text-xs uppercase
                   tracking-[0.25em] text-slate-500"
          >
            SAYAN Technology / AI Performance Lab
          </p>
        </div>

        <div class="flex items-center gap-3">
          <span
            class="h-3 w-3 rounded-full"
            :class="{
              'animate-pulse bg-green-400':
                status === 'connected',
              'bg-yellow-400':
                status === 'connecting',
              'bg-red-400':
                status === 'disconnected',
            }"
          />

          <span
            class="text-sm font-semibold uppercase
                   tracking-wider text-slate-400"
          >
            {{ status }}
          </span>
        </div>
      </header>

      <template v-if="metrics">

        <!-- Workstation -->
        <section class="shrink-0">
          <h2 class="text-2xl font-semibold">
            {{ metrics.gpu.name }}
          </h2>

          <p class="mt-2 text-sm text-slate-400">
            Intel Core i7-14700K
            · {{ metrics.cpu.physical_cores }} Cores
            · {{ metrics.cpu.logical_cores }} Threads
            · 64 GB DDR5
            · Ubuntu 24.04 LTS
          </p>
        </section>

        <p
          v-if="status !== 'connected'"
          class="mb-4 text-sm text-yellow-400"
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
        class="flex h-96 items-center justify-center
               text-slate-400"
      >
        Waiting for workstation metrics...
      </div>

      <!-- Footer -->
      <footer
        class="flex shrink-0 justify-between
              border-t border-slate-800 pt-3
              text-xs uppercase tracking-widest
              text-slate-500"
      >
        <span>SAYAN Technology © 2026</span>
        <span>SAYAN Benchmark v{{ version }}</span>
      </footer>

    </div>
  </main>
</template>
