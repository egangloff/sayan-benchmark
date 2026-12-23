
<script setup lang="ts">
import {
  computed,
  onMounted,
  onUnmounted,
  reactive,
  watch,
} from 'vue'

import { storeToRefs } from 'pinia'

import {
  Workflow,
  Save,
  CircleCheck,
  AlertCircle,
  RefreshCw,
  RotateCcw,
} from 'lucide-vue-next'

import { useAutoRecordStore } from '../stores/autoRecord'

import type {
  AutoRecordConfig,
} from '../types/comfyui'

const store = useAutoRecordStore()

const {
  state,
  loading,
  synchronized,
  enabled,
  recording,
  runCount,
  lastError,
  error,
  connectionError,
} = storeToRefs(store)

const form = reactive<AutoRecordConfig>({
  enabled: false,
  naming_strategy: 'automatic',
  prefix: 'ComfyUI',
})

watch(
  () => JSON.stringify(state.value?.config),
  () => {
    const config = state.value?.config

    if (config) {
      Object.assign(form, config)
    }
  },
  { immediate: true },
)

const dirty = computed(() => {
  const config = state.value?.config

  if (!config) return false

  return (
    form.enabled !== config.enabled ||
    form.naming_strategy !== config.naming_strategy ||
    form.prefix !== config.prefix
  )
})

const canSave = computed(() =>
  synchronized.value &&
  !loading.value &&
  !recording.value &&
  dirty.value &&
  (
    form.naming_strategy === 'automatic' ||
    form.prefix.trim().length > 0
  ),
)

const canReset = computed(() =>
  synchronized.value &&
  !loading.value &&
  !recording.value &&
  runCount.value > 0,
)

const nextRun = computed(() =>
  String(runCount.value + 1).padStart(3, '0'),
)

const namePreview = computed(() => {
  const prefix =
    form.naming_strategy === 'custom'
      ? form.prefix.trim() || 'ComfyUI'
      : 'Model family — Model name'

  return `${prefix} — Run ${nextRun.value} — UTC timestamp`
})

async function save() {
  if (!canSave.value) return

  await store.configure({
    ...form,
    prefix: form.prefix.trim() || 'ComfyUI',
  })
}

async function resetCounter() {
  if (!canReset.value) return

  await store.resetCounter()
}

onMounted(() => store.startPolling())
onUnmounted(() => store.stopPolling())

const inputClass =
  'w-full rounded-lg border border-slate-700 ' +
  'bg-[#0b1018] px-3 py-2 text-sm text-slate-100 ' +
  'outline-none focus:border-sky-400 ' +
  'disabled:opacity-50'
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col gap-3">

    <!-- Integration title -->
    <div class="flex shrink-0 items-center gap-2">
      <Workflow :size="20" class="text-sky-400" />

      <h3 class="text-lg font-semibold">
        ComfyUI Auto Record
      </h3>
    </div>

    <!-- Errors -->
    <div
      v-if="connectionError || error || lastError"
      class="flex shrink-0 items-center gap-2 rounded-lg
             border border-amber-500/30 bg-amber-500/10
             p-2 text-xs text-amber-400"
    >
      <AlertCircle :size="16" class="shrink-0" />

      {{ connectionError || error || lastError }}
    </div>

    <!-- Configuration -->
    <fieldset
      class="flex min-h-0 flex-1 flex-col gap-3
             overflow-y-auto pr-1"
      :disabled="!synchronized || loading || recording"
    >

      <!-- Automatic recording switch -->
      <div
        class="flex shrink-0 items-center justify-between
               gap-3 rounded-lg bg-[#0b1018] px-3 py-3"
      >
        <div>
          <p class="text-sm font-semibold">
            Automatic Recording
          </p>

          <p class="mt-1 text-xs text-slate-500">
            One benchmark per detected generation
          </p>
        </div>

        <button
          type="button"
          role="switch"
          aria-label="Automatic Recording"
          :aria-checked="form.enabled"
          class="relative h-6 w-11 shrink-0 rounded-full
                 transition-colors duration-200
                 disabled:opacity-50"
          :class="
            form.enabled
              ? 'bg-green-600'
              : 'bg-slate-700'
          "
          @click="form.enabled = !form.enabled"
        >
          <span
            class="absolute left-1 top-1 h-4 w-4
                   rounded-full bg-white shadow
                   transition-transform duration-200"
            :class="
              form.enabled
                ? 'translate-x-5'
                : 'translate-x-0'
            "
          />
        </button>
      </div>

      <!-- Naming strategy -->
      <label class="flex shrink-0 flex-col gap-1">
        <span class="text-sm text-slate-400">
          Naming Strategy
        </span>

        <select
          v-model="form.naming_strategy"
          :class="inputClass"
        >
          <option value="automatic">
            Automatic Model Detection
          </option>

          <option value="custom">
            Custom Prefix
          </option>
        </select>
      </label>

      <!-- Custom prefix -->
      <label
        v-if="form.naming_strategy === 'custom'"
        class="flex shrink-0 flex-col gap-1"
      >
        <span class="text-sm text-slate-400">
          Benchmark Prefix
        </span>

        <input
          v-model="form.prefix"
          :class="inputClass"
          maxlength="150"
          placeholder="RTX 5090 — SDXL"
        />
      </label>

      <!-- Next benchmark name -->
      <div
        class="shrink-0 rounded-lg
               bg-[#0b1018] px-3 py-2"
      >
        <span
          class="text-xs uppercase tracking-wide
                 text-slate-500"
        >
          Next Benchmark Name
        </span>

        <p
          class="mt-1 break-all font-mono
                 text-xs text-sky-400"
        >
          {{ namePreview }}
        </p>
      </div>

      <!-- Run counter -->
      <div
        class="flex shrink-0 items-center justify-between
               gap-3 rounded-lg bg-[#0b1018] px-3 py-2"
      >
        <div class="flex items-center gap-3">
          <span class="text-sm text-slate-400">
            Run Counter
          </span>

          <span
            class="font-mono text-xl font-semibold
                   tabular-nums text-sky-400"
          >
            {{ String(runCount).padStart(3, '0') }}
          </span>
        </div>

        <button
          type="button"
          :disabled="!canReset"
          title="Reset numbering without deleting benchmarks"
          class="flex items-center gap-2 rounded-lg
                 border border-slate-700 px-3 py-2
                 text-xs font-medium text-slate-300
                 transition-colors hover:bg-slate-800
                 hover:text-white
                 disabled:cursor-not-allowed
                 disabled:opacity-40"
          @click="resetCounter"
        >
          <RotateCcw :size="14" />

          Reset Counter
        </button>
      </div>

      <!-- Workflow extraction -->
      <div
        class="flex shrink-0 items-center gap-2
               text-xs text-green-400"
      >
        <CircleCheck :size="16" />

        Automatic Workflow Extraction
      </div>

    </fieldset>

    <!-- Recorder status -->
    <div
      class="flex shrink-0 items-center justify-center
             gap-2 rounded-lg px-3 py-2
             text-sm font-medium"
      :class="
        !synchronized
          ? 'bg-amber-500/10 text-amber-400'
          : recording
            ? 'bg-red-500/10 text-red-400'
            : enabled
              ? 'bg-green-500/10 text-green-400'
              : 'bg-slate-800 text-slate-400'
      "
    >
      <span
        v-if="synchronized && (recording || enabled)"
        class="h-2 w-2 rounded-full bg-current"
        :class="{ 'animate-pulse': recording }"
      />

      {{
        !synchronized
          ? 'Connecting...'
          : recording
            ? 'Recording Generation'
            : enabled
              ? 'Waiting for Generation'
              : 'Automatic Recording Disabled'
      }}
    </div>

    <!-- Unsaved configuration -->
    <p
      v-if="dirty"
      class="shrink-0 text-center text-xs text-amber-400"
    >
      Unsaved configuration changes
    </p>

    <!-- Save configuration -->
    <button
      type="button"
      :disabled="!canSave"
      class="flex shrink-0 items-center justify-center
             gap-2 rounded-lg bg-sky-600 px-4 py-3
             text-sm font-semibold transition-colors
             hover:bg-sky-500
             disabled:cursor-not-allowed
             disabled:opacity-40"
      @click="save"
    >
      <RefreshCw
        v-if="loading"
        :size="18"
        class="animate-spin"
      />

      <Save v-else :size="18" />

      {{ loading ? 'Please wait...' : 'Save Configuration' }}
    </button>

  </div>
</template>
