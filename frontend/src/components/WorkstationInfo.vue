
<script setup lang="ts">
import {
  Cpu,
  MemoryStick,
  Server,
  Terminal,
} from 'lucide-vue-next'

import type { Workstation } from '../types/workstation'

withDefaults(
  defineProps<{
    workstation: Workstation
    compact?: boolean
  }>(),
  {
    compact: false,
  },
)
</script>

<template>
  <section
    class="shrink-0 rounded-xl border
           border-slate-800 bg-[#131c29]"
    :class="compact ? 'p-4' : 'p-5'"
  >
    <div class="flex items-center gap-3">
      <Server
        :size="compact ? 24 : 30"
        class="shrink-0 text-sky-400"
      />

      <div class="min-w-0 flex-1">
        <p
          class="text-xs uppercase tracking-wider
                 text-slate-500"
        >
          Workstation
        </p>

        <h3
          class="font-semibold text-slate-100"
          :class="compact ? 'text-lg' : 'text-xl'"
        >
          {{ workstation.gpu_name }}
        </h3>

        <p
          v-if="compact"
          class="mt-1 text-sm text-slate-400"
        >
          {{ workstation.cpu_name }}
          · {{ workstation.ram_total.toFixed(1) }} GiB RAM
          · {{ workstation.os }}
        </p>
      </div>

      <span
        v-if="compact"
        class="whitespace-nowrap font-mono
               text-sm text-sky-400"
      >
        {{ workstation.gpu_vram.toFixed(2) }} GiB VRAM
      </span>
    </div>

    <div
      v-if="!compact"
      class="mt-5 grid grid-cols-2 gap-5
             border-t border-slate-800 pt-5"
    >
      <div class="flex items-center gap-3">
        <Cpu :size="20" class="text-slate-500" />

        <div>
          <p class="text-xs text-slate-500">
            Processor
          </p>

          <p class="text-sm">
            {{ workstation.cpu_name }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <MemoryStick
          :size="20"
          class="text-slate-500"
        />

        <div>
          <p class="text-xs text-slate-500">
            GPU Memory
          </p>

          <p class="text-sm">
            {{ workstation.gpu_vram.toFixed(2) }} GiB
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <Cpu :size="20" class="text-slate-500" />

        <div>
          <p class="text-xs text-slate-500">
            CPU Architecture
          </p>

          <p class="text-sm">
            {{ workstation.cpu_cores }} Cores /
            {{ workstation.cpu_threads }} Threads
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <MemoryStick
          :size="20"
          class="text-slate-500"
        />

        <div>
          <p class="text-xs text-slate-500">
            System Memory
          </p>

          <p class="text-sm">
            {{ workstation.ram_total.toFixed(2) }} GiB
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <Terminal
          :size="20"
          class="text-slate-500"
        />

        <div>
          <p class="text-xs text-slate-500">
            Operating System
          </p>

          <p class="text-sm">
            {{ workstation.os }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3">
        <Server
          :size="20"
          class="text-slate-500"
        />

        <div>
          <p class="text-xs text-slate-500">
            Hostname
          </p>

          <p class="text-sm">
            {{ workstation.name }}
          </p>
        </div>
      </div>
    </div>
  </section>
</template>
