<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'

import {
  Gamepad2,
  Upload,
  Search,
  RefreshCw,
  Eye,
  Trash2,
  Timer,
  Database,
} from 'lucide-vue-next'

import { useGamingStore } from '../stores/gaming'

import GamingImportModal from '../components/GamingImportModal.vue'
import ResultCard from '../components/ResultCard.vue'

const router = useRouter()
const store = useGamingStore()

const {
  benchmarks,
  loading,
  error,
} = storeToRefs(store)

const showImport = ref(false)
const search = ref('')
const deleting = ref(false)

const filteredBenchmarks = computed(() => {
  const query = search.value.trim().toLowerCase()

  return benchmarks.value.filter(benchmark =>
    [benchmark.name, benchmark.model].some(
      value => value.toLowerCase().includes(query),
    ),
  )
})

const totalDuration = computed(() =>
  benchmarks.value.reduce(
    (total, benchmark) => total + (benchmark.duration ?? 0),
    0,
  ),
)

const gameCount = computed(() =>
  new Set(
    benchmarks.value.map(benchmark => benchmark.model),
  ).size,
)

function formatDate(value: string): string {
  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
    ? value
    : `${value}Z`

  return new Date(normalized).toLocaleString()
}

function onImported(id: string) {
  showImport.value = false

  void router.push({
    name: 'gaming-detail',
    params: { id },
  })
}

async function removeBenchmark(id: string, name: string) {
  if (deleting.value) return

  if (!window.confirm(`Delete "${name}"?`)) return

  deleting.value = true

  try {
    await store.deleteBenchmark(id)
  } finally {
    deleting.value = false
  }
}

onMounted(() => store.loadBenchmarks())
</script>

<template>
  <section class="flex flex-col gap-5">

    <!-- Page header -->
    <div class="flex items-center justify-between">
      <div>
        <h2 class="flex items-center gap-3 text-2xl font-semibold">
          <Gamepad2 :size="26" class="text-sky-400" />
          Gaming Benchmarks
        </h2>

        <p class="mt-2 text-sm text-slate-400">
          Import and analyze gaming performance recordings.
        </p>
      </div>

      <button
        class="flex items-center gap-2 rounded-lg
               bg-sky-600 px-4 py-3 text-sm font-semibold
               hover:bg-sky-500"
        @click="showImport = true"
      >
        <Upload :size="18" />
        Import Recording
      </button>
    </div>

    <!-- Statistics -->
    <div class="grid grid-cols-3 gap-4">
      <ResultCard
        label="Total Benchmarks"
        :value="benchmarks.length"
        :icon="Database"
      />

      <ResultCard
        label="Games Tested"
        :value="gameCount"
        :icon="Gamepad2"
        color="#4ade80"
      />

      <ResultCard
        label="Total Recording Time"
        :value="totalDuration.toFixed(1)"
        unit="s"
        :icon="Timer"
        color="#c084fc"
      />
    </div>

    <!-- Errors -->
    <div
      v-if="error && !showImport"
      class="rounded-lg border border-red-500/30
             bg-red-500/10 p-4 text-sm text-red-400"
    >
      {{ error }}
    </div>

    <!-- History -->
    <div
      class="overflow-hidden rounded-xl
             border border-slate-800 bg-[#131c29]"
    >
      <div
        class="flex items-center gap-3
               border-b border-slate-800 p-4"
      >
        <div class="relative flex-1">
          <Search
            :size="18"
            class="absolute left-3 top-1/2
                   -translate-y-1/2 text-slate-500"
          />

          <input
            v-model="search"
            class="w-full rounded-lg border border-slate-700
                   bg-[#0b1018] py-2 pl-10 pr-3
                   text-sm outline-none focus:border-sky-400"
            placeholder="Search gaming benchmarks..."
            aria-label="Search gaming benchmarks"
          />
        </div>

        <button
          class="rounded-lg p-2 hover:bg-slate-700"
          :disabled="loading"
          aria-label="Refresh benchmarks"
          @click="store.loadBenchmarks()"
        >
          <RefreshCw
            :size="18"
            class="text-slate-400"
            :class="{ 'animate-spin': loading }"
          />
        </button>
      </div>

      <div
        v-if="loading"
        class="py-16 text-center text-slate-400"
      >
        Loading gaming benchmarks...
      </div>

      <div
        v-else-if="filteredBenchmarks.length === 0"
        class="flex flex-col items-center gap-3
               py-16 text-slate-400"
      >
        <Gamepad2 :size="36" class="text-slate-600" />

        <p>No matching gaming benchmarks.</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full text-left text-sm">
          <thead
            class="bg-[#0f1722] text-xs uppercase
                   tracking-wider text-slate-500"
          >
            <tr>
              <th class="px-5 py-4">Benchmark</th>
              <th class="px-5 py-4">Game</th>
              <th class="px-5 py-4">Date</th>
              <th class="px-5 py-4">Duration</th>
              <th class="px-5 py-4">Status</th>
              <th class="px-5 py-4 text-right">Actions</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-slate-800">
            <tr
              v-for="benchmark in filteredBenchmarks"
              :key="benchmark.id"
              class="hover:bg-slate-800/30"
            >
              <td class="px-5 py-4">
                <RouterLink
                  :to="{
                    name: 'gaming-detail',
                    params: { id: benchmark.id },
                  }"
                  class="font-semibold hover:text-sky-400"
                >
                  {{ benchmark.name }}
                </RouterLink>
              </td>

              <td class="px-5 py-4 text-slate-300">
                {{ benchmark.model }}
              </td>

              <td class="whitespace-nowrap px-5 py-4 text-slate-400">
                {{ formatDate(benchmark.created_at) }}
              </td>

              <td class="px-5 py-4 font-mono text-slate-300">
                {{ (benchmark.duration ?? 0).toFixed(2) }} s
              </td>

              <td class="px-5 py-4">
                <span
                  class="rounded-full px-3 py-1 text-xs
                         font-semibold uppercase"
                  :class="benchmark.status === 'completed'
                    ? 'bg-green-500/10 text-green-400'
                    : 'bg-slate-500/10 text-slate-400'"
                >
                  {{ benchmark.status }}
                </span>
              </td>

              <td class="px-5 py-4">
                <div class="flex justify-end gap-2">
                  <RouterLink
                    :to="{
                      name: 'gaming-detail',
                      params: { id: benchmark.id },
                    }"
                    class="rounded-lg p-2 hover:bg-slate-700"
                    aria-label="View report"
                    title="View report"
                  >
                    <Eye :size="18" class="text-sky-400" />
                  </RouterLink>

                  <button
                    class="rounded-lg p-2 hover:bg-slate-700
                           disabled:opacity-30"
                    :disabled="deleting"
                    aria-label="Delete benchmark"
                    title="Delete benchmark"
                    @click="removeBenchmark(
                      benchmark.id,
                      benchmark.name,
                    )"
                  >
                    <Trash2 :size="18" class="text-red-400" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        class="border-t border-slate-800
               px-5 py-3 text-xs text-slate-500"
      >
        Showing {{ filteredBenchmarks.length }}
        of {{ benchmarks.length }} benchmarks
      </div>
    </div>

    <GamingImportModal
      v-if="showImport"
      @close="showImport = false"
      @imported="onImported"
    />

  </section>
</template>