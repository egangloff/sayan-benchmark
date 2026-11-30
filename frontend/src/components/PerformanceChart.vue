
<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'

import type { ChartOptions } from 'chart.js'
import type { Metrics } from '../types/monitoring'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
)

const props = defineProps<{
  history: Metrics[]
}>()

const chartData = computed(() => ({
  labels: props.history.map((item) =>
    new Date(item.timestamp * 1000).toLocaleTimeString()
  ),

  datasets: [
    {
      label: 'GPU Load',
      data: props.history.map(
        (item) => item.gpu.utilization
      ),
      borderColor: '#4ade80',
      backgroundColor: '#4ade8010',
      fill: true,
      tension: 0.3,
      pointRadius: 0,
      borderWidth: 2,
    },
    {
      label: 'VRAM Usage',
      data: props.history.map(
        (item) =>
          item.gpu.memory_used /
          item.gpu.memory_total * 100
      ),
      borderColor: '#38bdf8',
      tension: 0.3,
      pointRadius: 0,
      borderWidth: 2,
    },
    {
      label: 'CPU Load',
      data: props.history.map(
        (item) => item.cpu.utilization
      ),
      borderColor: '#c084fc',
      tension: 0.3,
      pointRadius: 0,
      borderWidth: 2,
    },
  ],
}))

const options: ChartOptions<'line'> = {
  responsive: true,
  maintainAspectRatio: false,
  animation: false,

  interaction: {
    mode: 'index',
    intersect: false,
  },

  plugins: {
    legend: {
      labels: {
        color: '#94a3b8',
        usePointStyle: true,
      },
    },
  },

  scales: {
    x: {
      grid: {
        display: false,
      },
      ticks: {
        color: '#64748b',
        maxTicksLimit: 8,
      },
    },

    y: {
      min: 0,
      max: 100,
      grid: {
        color: '#1e293b',
      },
      ticks: {
        color: '#64748b',
        callback: (value) => `${value}%`,
      },
    },
  },
}
</script>

<template>
  <section
    class="flex min-h-0 flex-col rounded-2xl
           border border-slate-800 bg-slate-900 p-5"
  >
    <div class="mb-4 flex shrink-0 items-center justify-between">
      <h2 class="text-lg font-semibold">
        Performance History
      </h2>

      <span class="text-sm text-slate-400">
        Last 60 samples
      </span>
    </div>

    <div class="relative min-h-0 flex-1">
      <Line :data="chartData" :options="options" />
    </div>
  </section>
</template>