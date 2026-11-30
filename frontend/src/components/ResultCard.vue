
<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  label: string
  value: string | number
  unit?: string
  color?: string
  icon?: Component
}>()
</script>

<template>
  <div
    class="flex flex-col gap-3 rounded-xl
           border border-slate-800 bg-[#131c29] p-5"
  >
    <div class="flex items-center justify-between">
      <span
        class="text-xs font-medium uppercase
               tracking-wider text-slate-400"
      >
        {{ label }}
      </span>

      <component
        :is="icon"
        v-if="icon"
        :size="20"
        :style="{ color: color ?? '#38bdf8' }"
      />
    </div>

    <div class="flex items-baseline gap-2">
      <span
        class="text-3xl font-bold tabular-nums"
        :style="{ color: color ?? '#38bdf8' }"
      >
        {{ value }}
      </span>

      <span
        v-if="unit"
        class="text-sm text-slate-400"
      >
        {{ unit }}
      </span>
    </div>
  </div>
</template>
