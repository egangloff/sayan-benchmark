
<script setup lang="ts">
import { computed } from 'vue'
import type { Component } from 'vue'

const props = defineProps<{
  label: string
  value: string | number
  unit?: string
  percent: number
  color: string
  icon: Component
}>()

const progress = computed(() =>
  Math.max(0, Math.min(100, props.percent))
)
</script>

<template>
  <div
    class="rounded-2xl border border-slate-800
           bg-slate-900 p-6"
  >
    <div class="mb-5 flex items-center justify-between">
      <span
        class="text-xs font-semibold uppercase
               tracking-widest text-slate-400"
      >
        {{ label }}
      </span>

      <component
        :is="icon"
        :size="22"
        :style="{ color }"
      />
    </div>

    <div class="mb-5 flex items-baseline gap-2">
      <span
        class="text-4xl font-bold tabular-nums"
        :style="{ color }"
      >
        {{ value }}
      </span>

      <span class="text-sm text-slate-400">
        {{ unit }}
      </span>
    </div>

    <div class="h-2 overflow-hidden rounded-full bg-slate-800">
      <div
        class="h-full rounded-full transition-all duration-500"
        :style="{
          width: `${progress}%`,
          backgroundColor: color,
        }"
      />
    </div>
  </div>
</template>
