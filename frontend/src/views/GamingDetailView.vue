<script setup lang="ts">
import { computed, watch } from 'vue'
import { storeToRefs } from 'pinia'

import {
  ArrowLeft,
  Activity,
  Gauge,
  Timer,
  Database,
  Cpu,
  AlertTriangle,
} from 'lucide-vue-next'

import { useGamingStore } from '../stores/gaming'

import ResultCard from '../components/ResultCard.vue'
import GamingChart from '../components/GamingChart.vue'

const props = defineProps<{
  id: string
}>()

const store = useGamingStore()

const {
  selectedBenchmark: benchmark,
  result,
  samples,
  loadingDetail,
  error,
} = storeToRefs(store)

const peakFps = computed(() =>
  samples.value.reduce(
    (peak, sample) => Math.max(peak, sample.fps),
    0,
  ),
)

function formatKey(key: string): string {
  return key
    .replace(/_/g, ' ')
    .replace(/\b\w/g, char => char.toUpperCase())
}

function formatValue(value: unknown): string {
  if (value === null || value === undefined || value === '') {
    return '—'
  }

  if (typeof value === 'object') {
    return JSON.stringify(value) ?? '—'
  }

  return String(value)
}

watch(
  () => props.id,
  id => store.loadDetail(id),
  { immediate: true },
)
</script>

<template>
  <section class="flex flex-col gap-5">

    <RouterLink
      :to="{ name: 'gaming' }"
      class="flex w-fit items-center gap-2
             text-sm text-slate-400 hover:text-sky-400"
    >
      <ArrowLeft :size="18" />
      Back to Gaming Benchmarks
    </RouterLink>

    <div
      v-if="loadingDetail"
      class="py-16 text-center text-slate-400"
    >
      Loading gaming report...
    </div>

    <div
      v-else-if="error"
      class="rounded-lg border border-red-500/30
             bg-red-500/10 p-4 text-red-400"
    >
      {{ error }}
    </div>

    <template v-else-if="benchmark && result">

      <!-- Report header -->
      <div>
        <h2 class="text-2xl font-semibold">
          {{ benchmark.name }}
        </h2>

        <p class="mt-2 text-sm text-slate-400">
          {{ benchmark.model }}
          · {{ result.hardware_metadata.gpu ?? 'Unknown GPU' }}
        </p>
      </div>

      <!-- Capture warning -->
      <div
        v-if="benchmark.parameters.capture_type === 'startup'"
        class="flex items-center gap-3 rounded-lg
               border border-yellow-500/30
               bg-yellow-500/10 p-4 text-sm text-yellow-400"
      >
        <AlertTriangle :size="20" class="shrink-0" />

        This recording includes game startup and loading.
        It is not representative of gameplay performance.
      </div>

      <!-- Key metrics -->
      <div class="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <ResultCard
          label="Average Sampled FPS"
          :value="result.average_sampled_fps.toFixed(2)"
          unit="FPS"
          :icon="Gauge"
          color="#4ade80"
        />

        <ResultCard
          label="Peak Sampled FPS"
          :value="peakFps.toFixed(2)"
          unit="FPS"
          :icon="Activity"
        />

        <ResultCard
          label="Duration"
          :value="result.duration.toFixed(2)"
          unit="s"
          :icon="Timer"
          color="#c084fc"
        />

        <ResultCard
          label="Samples"
          :value="result.sample_count"
          :icon="Database"
          color="#fbbf24"
        />
      </div>

      <!-- Performance charts -->
      <GamingChart
        title="FPS over Time"
        :samples="samples"
        metric="fps"
        unit="FPS"
        color="#4ade80"
      />

      <GamingChart
        title="Frametime over Time"
        :samples="samples"
        metric="frametime"
        unit="ms"
        color="#38bdf8"
      />

      <!-- Hardware and settings -->
      <div class="grid grid-cols-1 gap-4 xl:grid-cols-2">

        <section
          class="rounded-xl border border-slate-800
                 bg-[#131c29] p-5"
        >
          <h3 class="mb-4 flex items-center gap-2 font-semibold">
            <Cpu :size="20" class="text-sky-400" />
            Hardware Metadata
          </h3>

          <dl class="divide-y divide-slate-800">
            <div
              v-for="(value, key) in result.hardware_metadata"
              :key="key"
              class="flex justify-between gap-4 py-3 text-sm"
            >
              <dt class="text-slate-400">
                {{ formatKey(key) }}
              </dt>

              <dd class="break-all text-right text-slate-200">
                {{ formatValue(value) }}
              </dd>
            </div>
          </dl>
        </section>

        <section
          class="rounded-xl border border-slate-800
                 bg-[#131c29] p-5"
        >
          <h3 class="mb-4 font-semibold">
            Benchmark Settings
          </h3>

          <dl class="divide-y divide-slate-800">
            <div
              v-for="(value, key) in benchmark.parameters"
              :key="key"
              class="flex justify-between gap-4 py-3 text-sm"
            >
              <dt class="text-slate-400">
                {{ formatKey(key) }}
              </dt>

              <dd class="text-right text-slate-200">
                {{ formatValue(value) }}
              </dd>
            </div>
          </dl>

          <p class="mt-4 text-xs text-slate-500">
            Settings are manually declared at import time.
          </p>
        </section>

      </div>

      <!-- Native summary -->
      <section
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-5"
      >
        <h3 class="font-semibold">
          Native MangoHud Summary
        </h3>

        <p class="mb-4 mt-2 text-sm text-slate-400">
          Raw statistics reported by MangoHud.
          Values may differ from sampled metrics
          or contain unavailable sensor readings.
        </p>

        <div
          v-if="Object.keys(result.native_summary).length"
          class="grid grid-cols-1 gap-x-8 xl:grid-cols-2"
        >
          <div
            v-for="(value, key) in result.native_summary"
            :key="key"
            class="flex justify-between gap-4
                   border-b border-slate-800 py-3 text-sm"
          >
            <span class="text-slate-400">
              {{ key }}
            </span>

            <span class="font-mono text-slate-200">
              {{ value }}
            </span>
          </div>
        </div>

        <p v-else class="text-sm text-slate-500">
          No native summary available.
        </p>
      </section>

      <!-- Recording information -->
      <section
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-5"
      >
        <h3 class="mb-4 font-semibold">
          Recording Information
        </h3>

        <p class="text-sm text-slate-400">
          Source file
        </p>

        <p class="mt-1 break-all font-mono text-sm text-sky-400">
          {{ result.source_file }}
        </p>

        <template v-if="benchmark.notes">
          <p class="mt-5 text-sm text-slate-400">
            Notes
          </p>

          <p class="mt-2 whitespace-pre-wrap text-sm">
            {{ benchmark.notes }}
          </p>
        </template>
      </section>

    </template>

  </section>
</template>