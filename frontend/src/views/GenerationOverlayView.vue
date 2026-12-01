
<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { storeToRefs } from 'pinia'

import { useComfyUIStore } from '../stores/comfyui'

const store = useComfyUIStore()

const {
  state,
  status,
  connected,
  formattedElapsed,
} = storeToRefs(store)

const appearance = computed(() => {
  switch (status.value) {
    case 'generating':
      return {
        label: 'GENERATING',
        color: '#38bdf8',
      }

    case 'completed':
      return {
        label: 'COMPLETED',
        color: '#4ade80',
      }

    case 'error':
      return {
        label: 'ERROR',
        color: '#f87171',
      }

    case 'interrupted':
      return {
        label: 'INTERRUPTED',
        color: '#fbbf24',
      }

    case 'idle':
      return {
        label: 'WAITING',
        color: '#94a3b8',
      }

    default:
      return {
        label: 'OFFLINE',
        color: '#64748b',
      }
  }
})

onMounted(() => store.start())
onUnmounted(() => store.stop())
</script>

<template>
  <section
    class="box-border flex h-[140px] w-[420px]
           flex-col justify-between rounded-xl
           border border-slate-700/60
           bg-[#080d15]/90 px-5 py-3 text-slate-100"
  >
    <header class="flex items-center justify-between">
      <h1 class="text-sm font-bold tracking-wide">
        SAYAN
        <span class="text-sky-400">GENERATION TIMER</span>
      </h1>

      <div
        class="flex items-center gap-2
               text-[10px] font-semibold uppercase"
        :class="connected ? 'text-green-400' : 'text-slate-500'"
      >
        <span
          class="h-2 w-2 rounded-full"
          :class="connected ? 'bg-green-400' : 'bg-slate-500'"
        />

        {{ connected ? 'Online' : 'Offline' }}
      </div>
    </header>

    <div
      class="text-center font-mono text-[44px]
             font-bold leading-none tabular-nums"
      :style="{ color: appearance.color }"
    >
      {{ formattedElapsed }}
    </div>

    <footer
      class="flex items-center justify-between
             border-t border-slate-700/60 pt-2"
    >
      <span
        class="text-xs font-semibold uppercase
               tracking-widest text-slate-400"
      >
        ComfyUI
      </span>

      <span
        v-if="status === 'completed'"
        class="text-[10px] text-slate-500"
      >
        {{ state?.cached_nodes ?? 0 }} cached nodes
      </span>

      <div class="flex items-center gap-2">
        <span
          class="h-2 w-2 rounded-full"
          :class="{ 'animate-pulse': status === 'generating' }"
          :style="{ backgroundColor: appearance.color }"
        />

        <span
          class="text-xs font-bold tracking-wider"
          :style="{ color: appearance.color }"
        >
          {{ appearance.label }}
        </span>
      </div>
    </footer>
  </section>
</template>
