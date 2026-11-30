
<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import WorkstationInfo from '../components/WorkstationInfo.vue'
import { workstationApi } from '../services/workstation'
import type { Workstation } from '../types/workstation'
import {
  ArrowLeft,
  Timer,
  Activity,
  MemoryStick,
  Thermometer,
  Zap,
  Cpu,
  Server,
  BatteryCharging,
  FileJson,
  FileSpreadsheet,
  Database,
  RefreshCw,
} from 'lucide-vue-next'

import ResultCard from '../components/ResultCard.vue'
import BenchmarkChart from '../components/BenchmarkChart.vue'

import {
  benchmarkApi,
  ApiError,
} from '../services/api'

import type {
  Benchmark,
  BenchmarkResult,
  BenchmarkSample,
  BenchmarkStatus,
} from '../types/benchmark'

const props = defineProps<{
  id: string
}>()

const benchmark = ref<Benchmark | null>(null)
const result = ref<BenchmarkResult | null>(null)
const samples = ref<BenchmarkSample[]>([])

const workstation = ref<Workstation | null>(null)
const workstationError = ref<string | null>(null)

const loading = ref(false)
const error = ref<string | null>(null)

let requestId = 0

const statusClasses: Record<BenchmarkStatus, string> = {
  pending: 'bg-slate-500/10 text-slate-400',
  running: 'bg-sky-500/10 text-sky-400',
  completed: 'bg-green-500/10 text-green-400',
  interrupted: 'bg-yellow-500/10 text-yellow-400',
  failed: 'bg-red-500/10 text-red-400',
}


async function loadReport() {
  const currentRequest = ++requestId

  loading.value = true
  error.value = null

  benchmark.value = null
  result.value = null
  samples.value = []
  workstation.value = null
  workstationError.value = null

  try {
    const id = props.id

    const data = await benchmarkApi.get(id)

    const [
      recordedSamples,
      statistics,
      hardware,
    ] = await Promise.all([
      benchmarkApi.samples(id),

      benchmarkApi.results(id).catch(err => {
        if (
          err instanceof ApiError &&
          err.status === 404
        ) {
          return null
        }

        throw err
      }),

      workstationApi.get(data.workstation_id)
        .then(value => ({
          value,
          error: null,
        }))
        .catch((err: unknown) => ({
          value: null,
          error: err instanceof Error
            ? err.message
            : 'Unable to load workstation',
        })),
    ])

    if (currentRequest !== requestId) return

    benchmark.value = data
    samples.value = recordedSamples
    result.value = statistics
    workstation.value = hardware.value
    workstationError.value = hardware.error

  } catch (err) {
    if (currentRequest !== requestId) return

    error.value = err instanceof Error
      ? err.message
      : 'Unable to load benchmark report'

  } finally {
    if (currentRequest === requestId) {
      loading.value = false
    }
  }
}


function formatDuration(
  duration: number | null,
): string {
  if (duration === null) return '—'

  const seconds = Math.floor(duration)

  return [
    Math.floor(seconds / 3600),
    Math.floor((seconds % 3600) / 60),
    seconds % 60,
  ]
    .map(value => String(value).padStart(2, '0'))
    .join(':')
}

function formatDate(value: string | null): string {
  if (!value) return '—'

  const normalized =
    /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
      ? value
      : `${value}Z`

  return new Date(normalized).toLocaleString()
}

const parametersJson = computed(() =>
  JSON.stringify(
    benchmark.value?.parameters ?? {},
    null,
    2,
  ),
)

watch(
  () => props.id,
  loadReport,
  { immediate: true },
)
</script>

<template>
  <section class="flex flex-col gap-5">

    <!-- Navigation -->
    <div class="flex items-center justify-between">
      <RouterLink
        :to="{ name: 'results' }"
        class="flex items-center gap-2 text-sm
               text-slate-400 hover:text-sky-400"
      >
        <ArrowLeft :size="18" />
        Back to Results
      </RouterLink>

      <div class="flex items-center gap-3">

        <button
          class="flex items-center gap-2 rounded-lg
                 bg-slate-800 px-3 py-2 text-sm
                 hover:bg-slate-700 disabled:opacity-50"
          :disabled="loading"
          @click="loadReport"
        >
          <RefreshCw
            :size="16"
            :class="{ 'animate-spin': loading }"
          />
          Refresh
        </button>

        <template
          v-if="benchmark && benchmark.status !== 'running'"
        >
          <a
            :href="benchmarkApi.exportUrl(id, 'json')"
            class="flex items-center gap-2 rounded-lg
                   bg-purple-500/10 px-4 py-2 text-sm
                   text-purple-400 hover:bg-purple-500/20"
          >
            <FileJson :size="18" />
            Export JSON
          </a>

          <a
            :href="benchmarkApi.exportUrl(id, 'csv')"
            class="flex items-center gap-2 rounded-lg
                   bg-green-500/10 px-4 py-2 text-sm
                   text-green-400 hover:bg-green-500/20"
          >
            <FileSpreadsheet :size="18" />
            Export CSV
          </a>
        </template>

      </div>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="py-20 text-center text-slate-400"
    >
      Loading benchmark report...
    </div>

    <!-- Error -->
    <div
      v-else-if="error"
      class="rounded-xl border border-red-500/30
             bg-red-500/10 p-6 text-red-400"
    >
      {{ error }}
    </div>

    <template v-else-if="benchmark">

      <!-- Report header -->
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-3xl font-bold">
            {{ benchmark.name }}
          </h2>

          <p class="mt-2 text-slate-400">
            {{ benchmark.model }}
            · {{ benchmark.task }}
          </p>
        </div>

        <span
          class="rounded-full px-4 py-2 text-xs
                 font-semibold uppercase tracking-wider"
          :class="statusClasses[benchmark.status]"
        >
          {{ benchmark.status }}
        </span>
      </div>
      
      <WorkstationInfo
        v-if="workstation"
        :workstation="workstation"
        />

        <div
        v-else-if="workstationError"
        class="rounded-lg border border-yellow-500/20
                bg-yellow-500/5 p-4 text-sm text-yellow-400"
        >
        {{ workstationError }}
        </div>

      <!-- Summary -->
      <div class="grid grid-cols-3 gap-4">

        <ResultCard
          label="Duration"
          :value="formatDuration(benchmark.duration)"
          :icon="Timer"
          color="#38bdf8"
        />

        <ResultCard
          label="Recorded Samples"
          :value="samples.length"
          :icon="Database"
          color="#38bdf8"
        />

        <ResultCard
          label="GPU Energy"
          :value="result?.energy_wh.toFixed(3) ?? '—'"
          unit="Wh"
          :icon="BatteryCharging"
          color="#c084fc"
        />

      </div>

      <!-- Final statistics -->
      <template v-if="result">

        <h3 class="text-lg font-semibold">
          Performance Summary
        </h3>

        <div class="grid grid-cols-4 gap-4">

          <ResultCard
            label="Peak VRAM"
            :value="result.peak_vram.toFixed(2)"
            unit="GiB"
            :icon="MemoryStick"
            color="#38bdf8"
          />

          <ResultCard
            label="Peak RAM"
            :value="result.peak_ram.toFixed(2)"
            unit="GiB"
            :icon="Server"
            color="#38bdf8"
          />

          <ResultCard
            label="Max Temperature"
            :value="result.max_temperature.toFixed(0)"
            unit="°C"
            :icon="Thermometer"
            color="#fbbf24"
          />

          <ResultCard
            label="Peak Power"
            :value="result.peak_power.toFixed(1)"
            unit="W"
            :icon="Zap"
            color="#c084fc"
          />

          <ResultCard
            label="Average GPU Load"
            :value="
              result.average_gpu_utilization.toFixed(1)
            "
            unit="%"
            :icon="Activity"
            color="#4ade80"
          />

          <ResultCard
            label="Average CPU Load"
            :value="
              result.average_cpu_utilization.toFixed(1)
            "
            unit="%"
            :icon="Cpu"
            color="#4ade80"
          />

          <ResultCard
            label="Average Power"
            :value="result.average_power.toFixed(1)"
            unit="W"
            :icon="Zap"
            color="#c084fc"
          />

          <ResultCard
            label="Analyzed Samples"
            :value="result.sample_count"
            :icon="Database"
            color="#38bdf8"
          />

        </div>

      </template>

      <div
        v-else
        class="rounded-lg border border-yellow-500/20
               bg-yellow-500/5 p-4 text-sm text-yellow-400"
      >
        Final performance statistics are not available
        for this session.
      </div>

      <!-- Historical charts -->
      <template v-if="samples.length > 0">

        <h3 class="text-lg font-semibold">
          Performance Timeline
        </h3>

        <div class="grid grid-cols-2 gap-4">

          <BenchmarkChart
            title="GPU & CPU Utilization"
            :samples="samples"
            unit="%"
            :max="100"
            :datasets="[
              {
                label: 'GPU Load',
                key: 'gpu_utilization',
                color: '#4ade80',
              },
              {
                label: 'CPU Load',
                key: 'cpu_utilization',
                color: '#38bdf8',
              },
            ]"
          />

          <BenchmarkChart
            title="Memory Usage"
            :samples="samples"
            unit="GiB"
            :datasets="[
              {
                label: 'VRAM',
                key: 'vram_used',
                color: '#38bdf8',
              },
              {
                label: 'System RAM',
                key: 'ram_used',
                color: '#c084fc',
              },
            ]"
          />

          <BenchmarkChart
            title="GPU Power Consumption"
            :samples="samples"
            unit="W"
            :datasets="[
              {
                label: 'GPU Power',
                key: 'gpu_power',
                color: '#c084fc',
              },
              {
                label: 'Power Limit',
                key: 'gpu_power_limit',
                color: '#64748b',
              },
            ]"
          />

          <BenchmarkChart
            title="GPU Temperature"
            :samples="samples"
            unit="°C"
            :datasets="[
              {
                label: 'GPU Temperature',
                key: 'gpu_temperature',
                color: '#fbbf24',
              },
            ]"
          />

          <BenchmarkChart
            title="GPU Clock Speed"
            :samples="samples"
            unit="MHz"
            :datasets="[
              {
                label: 'GPU Clock',
                key: 'gpu_clock',
                color: '#38bdf8',
              },
            ]"
          />

          <BenchmarkChart
            title="CPU Frequency"
            :samples="samples"
            unit="MHz"
            :datasets="[
              {
                label: 'CPU Frequency',
                key: 'cpu_frequency',
                color: '#4ade80',
              },
            ]"
          />

        </div>

      </template>

      <div
        v-else
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-8 text-center
               text-slate-400"
      >
        No recorded samples available.
      </div>

      <!-- Session information -->
      <h3 class="text-lg font-semibold">
        Session Information
      </h3>

      <div class="grid grid-cols-2 gap-4">

        <section
          class="flex flex-col gap-4 rounded-xl
                 border border-slate-800 bg-[#131c29] p-5"
        >
          <h4 class="font-semibold">
            Benchmark Details
          </h4>

          <dl class="grid grid-cols-2 gap-4 text-sm">

            <dt class="text-slate-500">Model</dt>
            <dd>{{ benchmark.model }}</dd>

            <dt class="text-slate-500">Task</dt>
            <dd>{{ benchmark.task }}</dd>

            <dt class="text-slate-500">Created</dt>
            <dd>{{ formatDate(benchmark.created_at) }}</dd>

            <dt class="text-slate-500">Started</dt>
            <dd>{{ formatDate(benchmark.started_at) }}</dd>

            <dt class="text-slate-500">Finished</dt>
            <dd>{{ formatDate(benchmark.finished_at) }}</dd>

            <dt class="text-slate-500">Workstation ID</dt>
            <dd class="break-all font-mono text-xs">
              {{ benchmark.workstation_id }}
            </dd>

          </dl>
        </section>

        <section
          class="flex flex-col gap-4 rounded-xl
                 border border-slate-800 bg-[#131c29] p-5"
        >
          <h4 class="font-semibold">
            Generation Parameters
          </h4>

          <pre
            class="overflow-x-auto rounded-lg
                   bg-[#0b1018] p-4 font-mono
                   text-sm text-sky-400"
          >{{ parametersJson }}</pre>

          <h4 class="font-semibold">
            Notes
          </h4>

          <p
            class="whitespace-pre-wrap text-sm
                   leading-relaxed text-slate-400"
          >
            {{ benchmark.notes || 'No notes provided.' }}
          </p>

        </section>

      </div>

      <p class="pb-2 text-xs text-slate-500">
        GPU energy is estimated from sampled GPU power
        measurements. It does not represent total
        workstation electricity consumption.
      </p>

    </template>

  </section>
</template>
