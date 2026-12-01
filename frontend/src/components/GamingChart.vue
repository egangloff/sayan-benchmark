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

import type { GamingSample } from '../types/gaming'

ChartJS.register(
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  Filler,
)

const props = defineProps<{
  title: string
  samples: GamingSample[]
  metric: 'fps' | 'frametime'
  unit: string
  color: string
}>()

const chartData = computed<
  ChartData<'line', { x: number; y: number }[]>
>(() => ({
  datasets: [
    {
      label: props.title,

      data: props.samples.map(sample => ({
        x: sample.elapsed,
        y: sample[props.metric],
      })),

      borderColor: props.color,
      backgroundColor: `${props.color}15`,
      borderWidth: 1.5,
      pointRadius: 0,
      pointHoverRadius: 4,
      tension: 0,
      fill: true,
    },
  ],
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
        display: false,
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
            const elapsed = items[0]?.parsed.x ?? 0

            return `${elapsed.toFixed(2)} s`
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
          callback: value => `${value} s`,
        },

        grid: {
          color: '#1e293b',
        },
      },

      y: {
        min: 0,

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