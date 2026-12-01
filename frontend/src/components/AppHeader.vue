<script setup lang="ts">
import { storeToRefs } from 'pinia'

import {
  Activity,
  Timer,
  ChartNoAxesCombined,
  Gamepad2,
} from 'lucide-vue-next'

import { useMonitoringStore } from '../stores/monitoring'

const store = useMonitoringStore()
const { status } = storeToRefs(store)

const links = [
  {
    name: 'monitoring',
    label: 'Live Monitoring',
    icon: Activity,
  },
  {
    name: 'benchmark',
    label: 'Benchmark',
    icon: Timer,
  },
  {
    name: 'gaming',
    label: 'Gaming',
    icon: Gamepad2,
  },
  {
    name: 'results',
    label: 'Results',
    icon: ChartNoAxesCombined,
  },
]
</script>

<template>
  <header
    class="flex shrink-0 items-center justify-between
           gap-6 border-b border-slate-800 pb-4"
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
        SAYAN Technology / Performance Lab
      </p>
    </div>

    <nav class="flex items-center gap-2">
      <RouterLink
        v-for="link in links"
        :key="link.name"
        :to="{ name: link.name }"
        class="flex items-center gap-2 rounded-lg
               px-4 py-3 text-sm font-medium
               text-slate-400 transition-colors
               hover:bg-slate-800 hover:text-white"
        :class="{
          'bg-sky-500/10 !text-sky-400':
            $route.name === link.name ||
            (
              link.name === 'results' &&
              $route.name === 'benchmark-detail'
            ) ||
            (
              link.name === 'gaming' &&
              $route.name === 'gaming-detail'
            ),
        }"
      >
        <component :is="link.icon" :size="18" />
        {{ link.label }}
      </RouterLink>
    </nav>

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
</template>
