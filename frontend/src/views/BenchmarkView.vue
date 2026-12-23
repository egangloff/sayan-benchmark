
<script setup lang="ts">
import { reactive, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'

import {
  Play,
  Square,
  Timer,
  Activity,
  MemoryStick,
  Thermometer,
  Zap,
  WifiOff,
  RefreshCw,
  Workflow,
} from 'lucide-vue-next'

import MetricCard from '../components/MetricCard.vue'
import AutoRecordPanel from '../components/AutoRecordPanel.vue'

import { useMonitoringStore } from '../stores/monitoring'
import { useBenchmarkStore } from '../stores/benchmark'

const router = useRouter()

const monitoring = useMonitoringStore()
const benchmark = useBenchmarkStore()

const { metrics } = storeToRefs(monitoring)

const {
  activeBenchmark,
  pendingBenchmark,
  recording,
  loading,
  synchronized,
  connectionError,
  error,
  formattedElapsed,
  isAutomatic,
  canStart,
  canStop,
} = storeToRefs(benchmark)

const validationError = ref<string | null>(null)

const sessionMode = ref<'manual' | 'automatic'>('manual')

const form = reactive({
  name: '',
  model: '',
  task: '',
  parameters: '{}',
  notes: '',
})

async function start() {
  validationError.value = null

  let parameters: Record<string, unknown>

  try {
    const parsed: unknown = JSON.parse(form.parameters)

    if (
      typeof parsed !== 'object' ||
      parsed === null ||
      Array.isArray(parsed)
    ) {
      throw new Error('Expected a JSON object')
    }

    parameters = parsed as Record<string, unknown>

  } catch {
    validationError.value =
      'Parameters must be a valid JSON object'

    return
  }

  if (
    !pendingBenchmark.value &&
    (
      !form.name.trim() ||
      !form.model.trim() ||
      !form.task.trim()
    )
  ) {
    validationError.value =
      'Name, model and task are required'

    return
  }

  await benchmark.startBenchmark({
    name: form.name.trim(),
    model: form.model.trim(),
    task: form.task.trim(),
    parameters,
    notes: form.notes.trim() || null,
  })
}

async function stop() {
  if (isAutomatic.value) return

  const result = await benchmark.stopBenchmark()

  if (result) {
    await router.push({
      name: 'benchmark-detail',
      params: { id: result.id },
    })
  }
}

const inputClass =
  'w-full rounded-lg border border-slate-700 ' +
  'bg-[#0b1018] px-3 py-2 text-sm text-slate-100 ' +
  'outline-none focus:border-sky-400 ' +
  'disabled:opacity-50'
</script>

<template>
  <section class="flex h-full min-h-0 flex-col gap-4">

    <!-- Page title -->
    <div class="flex shrink-0 items-center justify-between">
      <div>
        <h2 class="text-2xl font-semibold">
          Benchmark Session
        </h2>

        <p class="mt-2 text-sm text-slate-400">
          Configure and record hardware performance.
        </p>
      </div>

      <span
        class="rounded-full px-4 py-2 text-xs
               font-semibold uppercase tracking-wider"
        :class="
          connectionError
            ? 'bg-amber-500/10 text-amber-400'
            : recording
              ? 'bg-red-500/10 text-red-400'
              : 'bg-slate-800 text-slate-400'
        "
      >
        {{
          connectionError
            ? 'Disconnected'
            : !synchronized
              ? 'Connecting'
              : recording
                ? 'Recording'
                : 'Ready'
        }}
      </span>
    </div>

    <!-- Connection error -->
    <div
      v-if="connectionError"
      class="flex shrink-0 items-center gap-3 rounded-lg
             border border-amber-500/30 bg-amber-500/10
             p-4 text-sm text-amber-400"
    >
      <WifiOff :size="20" class="shrink-0" />

      <div class="flex-1">
        <p class="font-semibold">
          Backend unavailable
        </p>

        <p class="mt-1">
          {{ connectionError }}
        </p>
      </div>

      <RefreshCw :size="18" class="animate-spin" />
    </div>

    <!-- Operation and validation errors -->
    <div
      v-else-if="error || validationError"
      class="shrink-0 rounded-lg border border-red-500/30
             bg-red-500/10 p-4 text-sm text-red-400"
    >
      {{ validationError || error }}
    </div>

    <!-- Main layout -->
    <div
      class="grid min-h-0 flex-1 grid-cols-2
             grid-rows-1 gap-4"
    >

      <!-- Configuration panel -->
      <div
        class="flex min-h-0 min-w-0 flex-col gap-4
               overflow-hidden rounded-xl border
               border-slate-800 bg-[#131c29] p-4"
      >

        <!-- Session mode -->
        <div
          class="grid shrink-0 grid-cols-2 gap-1
                 rounded-lg bg-[#0b1018] p-1"
        >
          <button
            type="button"
            class="flex items-center justify-center gap-2
                   rounded-md px-4 py-2 text-sm
                   font-medium transition-colors"
            :class="
              sessionMode === 'manual'
                ? 'bg-slate-700 text-slate-100'
                : 'text-slate-400 hover:text-slate-100'
            "
            @click="sessionMode = 'manual'"
          >
            <Play :size="16" />
            Manual
          </button>

          <button
            type="button"
            class="flex items-center justify-center gap-2
                   rounded-md px-4 py-2 text-sm
                   font-medium transition-colors"
            :class="
              sessionMode === 'automatic'
                ? 'bg-slate-700 text-slate-100'
                : 'text-slate-400 hover:text-slate-100'
            "
            @click="sessionMode = 'automatic'"
          >
            <Workflow :size="16" />
            Automatic
          </button>
        </div>

        <!-- Manual configuration -->
        <form
          v-show="sessionMode === 'manual'"
          class="flex min-h-0 min-w-0 flex-1
                 flex-col gap-3 overflow-hidden"
          @submit.prevent="start"
        >
          <h3 class="shrink-0 text-lg font-semibold">
            Session Configuration
          </h3>

          <fieldset
            class="flex min-h-0 min-w-0 flex-1 flex-col
                   gap-3 overflow-y-auto pr-2"
            :disabled="
              recording || loading || !!pendingBenchmark
            "
          >

            <!-- Benchmark name -->
            <label class="flex shrink-0 flex-col gap-1">
              <span class="text-sm text-slate-400">
                Benchmark Name
              </span>

              <input
                v-model="form.name"
                :class="inputClass"
                placeholder="Wan 2.2 — RTX 5090"
                maxlength="200"
                required
              />
            </label>

            <!-- Model -->
            <label class="flex shrink-0 flex-col gap-1">
              <span class="text-sm text-slate-400">
                AI Model
              </span>

              <input
                v-model="form.model"
                :class="inputClass"
                placeholder="Wan 2.2 14B FP8"
                maxlength="100"
                required
              />
            </label>

            <!-- Task -->
            <label class="flex shrink-0 flex-col gap-1">
              <span class="text-sm text-slate-400">
                Task
              </span>

              <input
                v-model="form.task"
                :class="inputClass"
                placeholder="Image to Video"
                maxlength="100"
                required
              />
            </label>

            <!-- Parameters -->
            <label class="flex shrink-0 flex-col gap-1">
              <span class="text-sm text-slate-400">
                Parameters (JSON)
              </span>

              <textarea
                v-model="form.parameters"
                :class="inputClass"
                class="resize-none font-mono"
                rows="3"
                spellcheck="false"
              />
            </label>

            <!-- Notes -->
            <label class="flex shrink-0 flex-col gap-1">
              <span class="text-sm text-slate-400">
                Notes
              </span>

              <textarea
                v-model="form.notes"
                :class="inputClass"
                class="resize-none"
                rows="2"
                placeholder="Additional benchmark information..."
              />
            </label>

          </fieldset>

          <!-- Start manual benchmark -->
          <button
            type="submit"
            :disabled="!canStart"
            class="flex shrink-0 items-center justify-center
                   gap-2 rounded-lg bg-green-600 px-5 py-4
                   font-semibold transition-colors
                   hover:bg-green-500
                   disabled:cursor-not-allowed
                   disabled:opacity-40"
          >
            <Play :size="20" />

            {{
              loading
                ? 'Please wait...'
                : pendingBenchmark
                  ? 'Retry Start'
                  : 'Start Benchmark'
            }}
          </button>
        </form>

        <!-- Automatic configuration -->
        <AutoRecordPanel
          v-show="sessionMode === 'automatic'"
        />

      </div>

      <!-- Recording panel -->
      <div
        class="flex min-h-0 min-w-0 flex-col gap-3
               overflow-hidden rounded-xl border
               border-slate-800 bg-[#131c29] p-4"
      >

        <!-- Recording title -->
        <div class="flex shrink-0 items-center gap-2">
          <Timer :size="20" class="text-sky-400" />

          <h3 class="text-lg font-semibold">
            Recording Session
          </h3>

          <span
            v-if="recording && isAutomatic"
            class="ml-auto flex items-center gap-1
                   rounded-md bg-sky-500/10 px-2 py-1
                   text-xs font-medium text-sky-400"
          >
            <Workflow :size="14" />
            Automatic
          </span>
        </div>

        <!-- Timer -->
        <div
          class="flex shrink-0 flex-col items-center gap-2
                 rounded-xl bg-[#0b1018] py-2"
        >
          <span
            class="text-xs uppercase tracking-widest
                   text-slate-500"
          >
            Elapsed Time
          </span>

          <span
            class="font-mono text-4xl font-bold
                   tabular-nums text-sky-400"
          >
            {{ formattedElapsed }}
          </span>

          <!-- Recording indicator -->
          <div
            v-if="recording"
            class="flex items-center gap-2 text-red-400"
          >
            <span
              class="h-3 w-3 animate-pulse
                     rounded-full bg-red-500"
            />

            <span class="text-sm font-medium">
              {{
                isAutomatic
                  ? 'Automatic Recording'
                  : 'Recording'
              }}
            </span>
          </div>

          <span
            v-else
            class="text-sm text-slate-500"
          >
            Waiting to start
          </span>

          <!-- Active benchmark name -->
          <span
            v-if="activeBenchmark"
            class="max-w-full break-all px-3
                   text-center text-sm text-slate-400"
          >
            {{ activeBenchmark.name }}
          </span>
        </div>

        <!-- Live hardware metrics -->
        <div
          v-if="metrics"
          class="grid min-h-0 flex-1 grid-cols-2
            auto-rows-min gap-2 overflow-y-auto"
        >
          <MetricCard
            compact
            label="GPU Load"
            :value="metrics.gpu.utilization"
            unit="%"
            :percent="metrics.gpu.utilization"
            color="#4ade80"
            :icon="Activity"
          />

          <MetricCard
            compact
            label="VRAM Usage"
            :value="metrics.gpu.memory_used.toFixed(2)"
            unit="GiB"
            :percent="
              metrics.gpu.memory_used /
              metrics.gpu.memory_total * 100
            "
            color="#38bdf8"
            :icon="MemoryStick"
          />

          <MetricCard
            compact
            label="Temperature"
            :value="metrics.gpu.temperature"
            unit="°C"
            :percent="metrics.gpu.temperature"
            color="#fbbf24"
            :icon="Thermometer"
          />

          <MetricCard
            compact
            label="Power Draw"
            :value="metrics.gpu.power.toFixed(1)"
            unit="W"
            :percent="
              metrics.gpu.power /
              metrics.gpu.power_limit * 100
            "
            color="#c084fc"
            :icon="Zap"
          />
        </div>

        <!-- Automatic recording information -->
        <div
          v-if="recording && isAutomatic"
          class="shrink-0 rounded-lg border
                 border-sky-500/20 bg-sky-500/5
                 p-3 text-center text-xs text-sky-400"
        >
          This benchmark will stop automatically when
          the ComfyUI generation finishes.
        </div>

        <!-- Stop benchmark -->
        <button
          type="button"
          :disabled="!canStop || isAutomatic"
          class="mt-auto flex shrink-0 items-center
                justify-center gap-2 rounded-lg
                px-5 py-3 font-semibold transition-colors
                disabled:cursor-not-allowed
                disabled:opacity-40"
          :class="
            !canStop || isAutomatic
              ? 'bg-slate-800 text-slate-500'
              : 'bg-red-600 hover:bg-red-500 text-white'
          "
          @click="stop"
        >
          <Workflow v-if="isAutomatic" :size="20" />
          <Square v-else :size="20" />

          {{
            isAutomatic
              ? 'Managed by ComfyUI'
              : 'Stop Benchmark'
          }}
        </button>

      </div>
    </div>
  </section>
</template>
