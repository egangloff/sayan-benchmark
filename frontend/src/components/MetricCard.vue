
<script setup lang="ts">
import { computed } from 'vue'
import type { Component } from 'vue'

const props = withDefaults(
  defineProps<{
    label: string
    value: string | number
    unit?: string
    percent: number
    color: string
    icon: Component
    compact?: boolean
  }>(),
  {
    compact: false,
  },
)

const progress = computed(() =>
  Math.max(0, Math.min(100, props.percent))
)
</script>

<template>
  <div
    class="min-w-0 border border-slate-800 bg-slate-900"
    :class="
      compact
        ? 'rounded-xl p-2.5'
        : 'rounded-2xl p-5'
    "
  >
    <!-- Label and icon -->
    <div
      class="flex items-center justify-between"
      :class="compact ? 'mb-1' : 'mb-3'"
    >
      <span
        class="font-semibold uppercase
               tracking-widest text-slate-400"
        :class="compact ? 'text-[10px]' : 'text-xs'"
      >
        {{ label }}
      </span>

      <component
        :is="icon"
        :size="compact ? 17 : 22"
        :style="{ color }"
      />
    </div>

    <!-- Metric value -->
    <div
      class="flex items-baseline gap-2"
      :class="compact ? 'mb-1' : 'mb-3'"
    >
      <span
        class="font-bold tabular-nums"
        :class="compact ? 'text-2xl' : 'text-4xl'"
        :style="{ color }"
      >
        {{ value }}
      </span>

      <span
        class="text-slate-400"
        :class="compact ? 'text-xs' : 'text-sm'"
      >
        {{ unit }}
      </span>
    </div>

    <!-- Progress bar -->
    <div
      class="overflow-hidden rounded-full bg-slate-800"
      :class="compact ? 'h-1.5' : 'h-2'"
    >
      <div
        class="h-full rounded-full
               transition-all duration-500"
        :style="{
          width: `${progress}%`,
          backgroundColor: color,
        }"
      />
    </div>
  </div>
</template>
