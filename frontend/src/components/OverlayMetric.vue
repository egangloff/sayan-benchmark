
<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  label: string
  value: string | number
  unit?: string
  color: string
  progress?: number
  banner?: boolean
}>()

const percentage = computed(() =>
  Math.min(100, Math.max(0, props.progress ?? 0)),
)
</script>

<template>
  <div
    class="flex min-w-0 flex-col"
    :class="banner ? 'gap-3' : 'gap-1.5'"
  >

    <!-- Metric label and value -->
    <div
      class="flex"
      :class="banner
        ? 'flex-col gap-2'
        : 'items-baseline justify-between gap-4'"
    >

      <span
        class="font-semibold uppercase
               tracking-wider text-slate-400"
        :class="banner ? 'text-sm' : 'text-xs'"
      >
        {{ label }}
      </span>

      <div class="flex items-baseline gap-1 whitespace-nowrap">

        <span
          class="font-mono font-bold tabular-nums"
          :class="banner ? 'text-3xl' : 'text-xl'"
          :style="{ color }"
        >
          {{ value }}
        </span>

        <span
          v-if="unit"
          class="text-slate-400"
          :class="banner ? 'text-sm' : 'text-xs'"
        >
          {{ unit }}
        </span>

      </div>

    </div>

    <!-- Progress bar -->
    <div
      v-if="progress !== undefined"
      class="overflow-hidden rounded-full bg-slate-700/60"
      :class="banner ? 'h-2' : 'h-1.5'"
    >
      <div
        class="h-full rounded-full
               transition-all duration-500"
        :style="{
          width: `${percentage}%`,
          backgroundColor: color,
        }"
      />
    </div>

    <!-- Preserve alignment for metrics without progress -->
    <div
      v-else-if="banner"
      class="h-2"
    />

  </div>
</template>
