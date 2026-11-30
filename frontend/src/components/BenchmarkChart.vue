
<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'

import {
  Chart as ChartJS,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'

import type {
  ChartData,
  ChartOptions,
} from 'chart.js'

import type {
  BenchmarkSample,
} from '../types/benchmark'

ChartJS.register(
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
)

type NumericSampleKey = {
  [K in keyof BenchmarkSample]:
    BenchmarkSample[K] extends number ? K : never
}[keyof BenchmarkSample]

interface Dataset {
  label: string
  key: NumericSampleKey
  color: string
}

const props = defineProps<{
  title: string
  samples: BenchmarkSample[]
  datasets: Dataset[]
  unit: string
  max?: number
}>()

function formatTime(value: number): string {
  const seconds = Math.floor(value)

  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const remaining = seconds % 60

  const time = [minutes, remaining]
    .map(v => String(v).padStart(2, '0'))
    .join(':')

  return hours > 0
    ? `${String(hours).padStart(2, '0')}:${time}`
    : time
}

const chartData = computed<
  ChartData<'line', { x: number; y: number }[]>
>(() => ({
  datasets: props.datasets.map(dataset => ({
    label: dataset.label,

    data: props.samples.map(sample => ({
      x: sample.elapsed,
      y: sample[dataset.key],
    })),

    borderColor: dataset.color,
    backgroundColor: `${dataset.color}15`,
    borderWidth: 2,
    pointRadius: 0,
    pointHoverRadius: 4,
    tension: 0,
    fill: false,
  })),
}))

const chartOptions = computed<ChartOptions<'line'>>(
  () => ({
    responsive: true,
    maintainAspectRatio: false,
    animation: false,

    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false,
    },

    plugins: {
      legend: {
        position: 'bottom',

        labels: {
          color: '#94a3b8',
          usePointStyle: true,
          padding: 20,
        },
      },

      tooltip: {
        backgroundColor: '#0b1018',
        titleColor: '#f1f5f9',
        bodyColor: '#cbd5e1',
        borderColor: '#334155',
        borderWidth: 1,
        padding: 12,

        callbacks: {
          title(items) {
            return formatTime(items[0]?.parsed.x ?? 0)
          },

          label(context) {
            const value = context.parsed.y

            return `${context.dataset.label}: ${
              value?.toFixed(2) ?? '—'
            } ${props.unit}`
          },
        },
      },
    },

    scales: {
      x: {
        type: 'linear',
        min: 0,

        ticks: {
          color: '#64748b',
          maxTicksLimit: 10,
          callback: value => formatTime(Number(value)),
        },

        grid: {
          color: '#1e293b',
        },
      },

      y: {
        min: 0,

        ...(props.max !== undefined
          ? { max: props.max }
          : {}),

        ticks: {
          color: '#64748b',
          callback: value => `${value} ${props.unit}`,
        },

        grid: {
          color: '#1e293b',
        },
      },
    },
  }),
)
</script>

<template>
  <section
    class="flex flex-col gap-4 rounded-xl
           border border-slate-800 bg-[#131c29] p-5"
  >
    <h3 class="text-base font-semibold">
      {{ title }}
    </h3>

    <div class="relative h-64">
      <Line
        :data="chartData"
        :options="chartOptions"
      />
    </div>
  </section>
</template>
