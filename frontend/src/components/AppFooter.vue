<script setup lang="ts">
import { version } from '../../package.json'
</script>

<template>
  <footer
    class="flex shrink-0 justify-between
           border-t border-slate-800 pt-3
           text-xs uppercase tracking-widest
           text-slate-500"
  >
    <span>SAYAN Technology © 2026</span>
    <span>SAYAN Benchmark v{{ version }}</span>
  </footer>
</template>