
<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

import {
  Search,
  Eye,
  Pencil,
  Trash2,
  RefreshCw,
  FileJson,
  FileSpreadsheet,
  Timer,
  CheckCircle2,
  Database,
  Plus,
  X,
} from 'lucide-vue-next'

import { benchmarkApi } from '../services/api'

import type {
  Benchmark,
  BenchmarkStatus,
} from '../types/benchmark'

const benchmarks = ref<Benchmark[]>([])
const loading = ref(false)
const saving = ref(false)
const error = ref<string | null>(null)

const search = ref('')
const statusFilter = ref<BenchmarkStatus | 'all'>('all')

const editing = ref<Benchmark | null>(null)
const deleting = ref<Benchmark | null>(null)

const editName = ref('')
const editNotes = ref('')

const statusClasses: Record<BenchmarkStatus, string> = {
  pending: 'bg-slate-500/10 text-slate-400',
  running: 'bg-sky-500/10 text-sky-400',
  completed: 'bg-green-500/10 text-green-400',
  interrupted: 'bg-yellow-500/10 text-yellow-400',
  failed: 'bg-red-500/10 text-red-400',
}

const completedCount = computed(() =>
  benchmarks.value.filter(
    benchmark => benchmark.status === 'completed',
  ).length,
)

const totalDuration = computed(() =>
  benchmarks.value.reduce(
    (total, benchmark) => total + (benchmark.duration ?? 0),
    0,
  ),
)

const filteredBenchmarks = computed(() => {
  const query = search.value.trim().toLowerCase()

  return benchmarks.value.filter(benchmark => {
    const matchesStatus =
      statusFilter.value === 'all' ||
      benchmark.status === statusFilter.value

    const matchesSearch = [
      benchmark.name,
      benchmark.model,
      benchmark.task,
    ].some(value => value.toLowerCase().includes(query))

    return matchesStatus && matchesSearch
  })
})

function formatDuration(duration: number | null): string {
  if (duration === null) return '—'

  const seconds = Math.floor(duration)

  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const remaining = seconds % 60

  return [hours, minutes, remaining]
    .map(value => String(value).padStart(2, '0'))
    .join(':')
}

function formatDate(value: string): string {
  // Backend timestamps are stored in UTC.
  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
    ? value
    : `${value}Z`

  return new Date(normalized).toLocaleString()
}

function setError(err: unknown) {
  error.value = err instanceof Error
    ? err.message
    : 'An unexpected error occurred'
}

async function loadBenchmarks() {
  if (loading.value) return

  loading.value = true
  error.value = null

  try {
    const items = await benchmarkApi.list()

    benchmarks.value = items.filter(
      benchmark => benchmark.task !== 'gaming',
    )
    
  } catch (err) {
    setError(err)
  } finally {
    loading.value = false
  }
}

function openEdit(benchmark: Benchmark) {
  error.value = null
  editing.value = benchmark
  editName.value = benchmark.name
  editNotes.value = benchmark.notes ?? ''
}

async function saveEdit() {
  if (!editing.value || saving.value) return

  if (!editName.value.trim()) {
    error.value = 'Benchmark name is required'
    return
  }

  saving.value = true
  error.value = null

  try {
    const updated = await benchmarkApi.update(
      editing.value.id,
      {
        name: editName.value.trim(),
        notes: editNotes.value.trim() || null,
      },
    )

    benchmarks.value = benchmarks.value.map(benchmark =>
      benchmark.id === updated.id ? updated : benchmark,
    )

    editing.value = null

  } catch (err) {
    setError(err)
  } finally {
    saving.value = false
  }
}

function openDelete(benchmark: Benchmark) {
  error.value = null
  deleting.value = benchmark
}

async function confirmDelete() {
  if (!deleting.value || saving.value) return

  saving.value = true
  error.value = null

  try {
    const id = deleting.value.id

    await benchmarkApi.delete(id)

    benchmarks.value = benchmarks.value.filter(
      benchmark => benchmark.id !== id,
    )

    deleting.value = null

  } catch (err) {
    setError(err)
  } finally {
    saving.value = false
  }
}

function closeModal() {
  if (saving.value) return

  editing.value = null
  deleting.value = null
  error.value = null
}

onMounted(loadBenchmarks)

const inputClass =
  'w-full rounded-lg border border-slate-700 ' +
  'bg-[#0b1018] px-3 py-2 text-sm text-slate-100 ' +
  'outline-none focus:border-sky-400'

const actionClass =
  'inline-flex items-center justify-center rounded-lg ' +
  'p-2 transition-colors hover:bg-slate-700 ' +
  'disabled:cursor-not-allowed disabled:opacity-30'
</script>

<template>
  <section class="flex flex-col gap-5">

    <!-- Page header -->
    <div class="flex items-center justify-between">
      <div>
        <h2 class="text-2xl font-semibold">
          Benchmark Results
        </h2>

        <p class="mt-2 text-sm text-slate-400">
          Browse and analyze recorded benchmark sessions.
        </p>
      </div>

      <RouterLink
        :to="{ name: 'benchmark' }"
        class="flex items-center gap-2 rounded-lg
               bg-sky-600 px-4 py-3 text-sm font-semibold
               transition-colors hover:bg-sky-500"
      >
        <Plus :size="18" />
        New Benchmark
      </RouterLink>
    </div>

    <!-- Global statistics -->
    <div class="grid grid-cols-3 gap-4">

      <div
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-5"
      >
        <div class="flex items-center justify-between">
          <span class="text-sm text-slate-400">
            Total Benchmarks
          </span>

          <Database :size="20" class="text-sky-400" />
        </div>

        <p class="mt-3 text-3xl font-bold text-sky-400">
          {{ benchmarks.length }}
        </p>
      </div>

      <div
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-5"
      >
        <div class="flex items-center justify-between">
          <span class="text-sm text-slate-400">
            Completed
          </span>

          <CheckCircle2
            :size="20"
            class="text-green-400"
          />
        </div>

        <p class="mt-3 text-3xl font-bold text-green-400">
          {{ completedCount }}
        </p>
      </div>

      <div
        class="rounded-xl border border-slate-800
               bg-[#131c29] p-5"
      >
        <div class="flex items-center justify-between">
          <span class="text-sm text-slate-400">
            Total Recording Time
          </span>

          <Timer :size="20" class="text-purple-400" />
        </div>

        <p
          class="mt-3 font-mono text-3xl font-bold
                 text-purple-400"
        >
          {{ formatDuration(totalDuration) }}
        </p>
      </div>

    </div>

    <!-- Errors -->
    <div
      v-if="error && !editing && !deleting"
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

      <!-- Toolbar -->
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
            :class="inputClass"
            class="pl-10"
            placeholder="Search benchmarks..."
            aria-label="Search benchmarks"
          />
        </div>

        <select
          v-model="statusFilter"
          aria-label="Filter by status"
          class="rounded-lg border border-slate-700
                 bg-[#0b1018] px-3 py-2 text-sm
                 text-slate-300 outline-none"
        >
          <option value="all">All statuses</option>
          <option value="completed">Completed</option>
          <option value="running">Running</option>
          <option value="pending">Pending</option>
          <option value="interrupted">Interrupted</option>
          <option value="failed">Failed</option>
        </select>

        <button
          :class="actionClass"
          :disabled="loading"
          title="Refresh benchmarks"
          aria-label="Refresh benchmarks"
          @click="loadBenchmarks"
        >
          <RefreshCw
            :size="18"
            class="text-slate-400"
            :class="{ 'animate-spin': loading }"
          />
        </button>
      </div>

      <!-- Loading -->
      <div
        v-if="loading"
        class="py-16 text-center text-slate-400"
      >
        Loading benchmarks...
      </div>

      <!-- Empty state -->
      <div
        v-else-if="filteredBenchmarks.length === 0"
        class="flex flex-col items-center gap-3
               py-16 text-slate-400"
      >
        <Database :size="36" class="text-slate-600" />

        <p>
          {{
            benchmarks.length === 0
              ? 'No benchmarks recorded yet.'
              : 'No matching benchmarks found.'
          }}
        </p>

        <RouterLink
          v-if="benchmarks.length === 0"
          :to="{ name: 'benchmark' }"
          class="text-sm text-sky-400 hover:underline"
        >
          Create your first benchmark
        </RouterLink>
      </div>

      <!-- Results table -->
      <div v-else class="overflow-x-auto">
        <table class="w-full text-left text-sm">

          <thead
            class="bg-[#0f1722] text-xs uppercase
                   tracking-wider text-slate-500"
          >
            <tr>
              <th class="px-5 py-4">Benchmark</th>
              <th class="px-5 py-4">Model / Task</th>
              <th class="px-5 py-4">Date</th>
              <th class="px-5 py-4">Duration</th>
              <th class="px-5 py-4">Status</th>
              <th class="px-5 py-4 text-right">
                Actions
              </th>
            </tr>
          </thead>

          <tbody class="divide-y divide-slate-800">

            <tr
              v-for="benchmark in filteredBenchmarks"
              :key="benchmark.id"
              class="transition-colors
                     hover:bg-slate-800/30"
            >

              <td class="px-5 py-4">
                <RouterLink
                  :to="{
                    name: 'benchmark-detail',
                    params: { id: benchmark.id },
                  }"
                  class="font-semibold text-slate-100
                         hover:text-sky-400"
                >
                  {{ benchmark.name }}
                </RouterLink>
              </td>

              <td class="px-5 py-4">
                <p class="text-slate-200">
                  {{ benchmark.model }}
                </p>

                <p class="mt-1 text-xs text-slate-500">
                  {{ benchmark.task }}
                </p>
              </td>

              <td
                class="whitespace-nowrap px-5 py-4
                       text-slate-400"
              >
                {{ formatDate(benchmark.created_at) }}
              </td>

              <td
                class="whitespace-nowrap px-5 py-4
                       font-mono text-slate-300"
              >
                {{ formatDuration(benchmark.duration) }}
              </td>

              <td class="px-5 py-4">
                <span
                  class="rounded-full px-3 py-1 text-xs
                         font-semibold uppercase"
                  :class="statusClasses[benchmark.status]"
                >
                  {{ benchmark.status }}
                </span>
              </td>

              <td class="px-5 py-4">
                <div class="flex justify-end gap-1">

                  <RouterLink
                    :to="{
                      name: 'benchmark-detail',
                      params: { id: benchmark.id },
                    }"
                    :class="actionClass"
                    title="View report"
                    aria-label="View report"
                  >
                    <Eye
                      :size="18"
                      class="text-sky-400"
                    />
                  </RouterLink>

                  <button
                    :class="actionClass"
                    title="Edit benchmark"
                    aria-label="Edit benchmark"
                    @click="openEdit(benchmark)"
                  >
                    <Pencil
                      :size="18"
                      class="text-slate-400"
                    />
                  </button>

                  <template
                    v-if="benchmark.status !== 'running'"
                  >
                    <a
                      :href="
                        benchmarkApi.exportUrl(
                          benchmark.id,
                          'json',
                        )
                      "
                      :class="actionClass"
                      title="Export JSON"
                      aria-label="Export JSON"
                    >
                      <FileJson
                        :size="18"
                        class="text-purple-400"
                      />
                    </a>

                    <a
                      :href="
                        benchmarkApi.exportUrl(
                          benchmark.id,
                          'csv',
                        )
                      "
                      :class="actionClass"
                      title="Export CSV"
                      aria-label="Export CSV"
                    >
                      <FileSpreadsheet
                        :size="18"
                        class="text-green-400"
                      />
                    </a>
                  </template>

                  <button
                    :class="actionClass"
                    :disabled="benchmark.status === 'running'"
                    title="Delete benchmark"
                    aria-label="Delete benchmark"
                    @click="openDelete(benchmark)"
                  >
                    <Trash2
                      :size="18"
                      class="text-red-400"
                    />
                  </button>

                </div>
              </td>

            </tr>
          </tbody>
        </table>
      </div>

      <!-- Table footer -->
      <div
        class="border-t border-slate-800
               px-5 py-3 text-xs text-slate-500"
      >
        Showing {{ filteredBenchmarks.length }}
        of {{ benchmarks.length }} benchmarks
      </div>

    </div>

    <!-- Edit modal -->
    <Teleport to="body">
      <div
        v-if="editing"
        class="fixed inset-0 z-50 flex items-center
               justify-center bg-black/70 p-4
               backdrop-blur-sm"
        @click.self="closeModal"
      >
        <form
          role="dialog"
          aria-modal="true"
          aria-label="Edit benchmark"
          class="flex w-full max-w-lg flex-col gap-5
                 rounded-xl border border-slate-700
                 bg-[#131c29] p-6 text-slate-100"
          @submit.prevent="saveEdit"
        >
          <div class="flex items-center justify-between">
            <h3 class="text-xl font-semibold">
              Edit Benchmark
            </h3>

            <button
              type="button"
              :disabled="saving"
              aria-label="Close"
              @click="closeModal"
            >
              <X :size="20" class="text-slate-400" />
            </button>
          </div>

          <div
            v-if="error"
            class="text-sm text-red-400"
          >
            {{ error }}
          </div>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Benchmark Name
            </span>

            <input
              v-model="editName"
              :class="inputClass"
              :disabled="saving"
              maxlength="200"
              required
            />
          </label>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Notes
            </span>

            <textarea
              v-model="editNotes"
              :class="inputClass"
              :disabled="saving"
              class="resize-y"
              rows="4"
            />
          </label>

          <div class="flex justify-end gap-3">
            <button
              type="button"
              :disabled="saving"
              class="rounded-lg bg-slate-800
                     px-4 py-2 text-sm"
              @click="closeModal"
            >
              Cancel
            </button>

            <button
              type="submit"
              :disabled="saving"
              class="rounded-lg bg-sky-600 px-4 py-2
                     text-sm font-semibold
                     hover:bg-sky-500 disabled:opacity-50"
            >
              {{ saving ? 'Saving...' : 'Save Changes' }}
            </button>
          </div>

        </form>
      </div>
    </Teleport>

    <!-- Delete modal -->
    <Teleport to="body">
      <div
        v-if="deleting"
        class="fixed inset-0 z-50 flex items-center
               justify-center bg-black/70 p-4
               backdrop-blur-sm"
        @click.self="closeModal"
      >
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Delete benchmark"
          class="flex w-full max-w-md flex-col gap-5
                 rounded-xl border border-slate-700
                 bg-[#131c29] p-6 text-slate-100"
        >
          <div class="flex items-center gap-3">
            <div class="rounded-lg bg-red-500/10 p-3">
              <Trash2
                :size="24"
                class="text-red-400"
              />
            </div>

            <h3 class="text-xl font-semibold">
              Delete Benchmark
            </h3>
          </div>

          <p class="text-sm leading-relaxed text-slate-400">
            Are you sure you want to delete
            <strong class="text-slate-100">
              {{ deleting.name }}
            </strong>?
            All recorded samples and results will be
            permanently deleted.
          </p>

          <p
            v-if="error"
            class="text-sm text-red-400"
          >
            {{ error }}
          </p>

          <div class="flex justify-end gap-3">
            <button
              :disabled="saving"
              class="rounded-lg bg-slate-800
                     px-4 py-2 text-sm"
              @click="closeModal"
            >
              Cancel
            </button>

            <button
              :disabled="saving"
              class="rounded-lg bg-red-600 px-4 py-2
                     text-sm font-semibold
                     hover:bg-red-500 disabled:opacity-50"
              @click="confirmDelete"
            >
              {{ saving ? 'Deleting...' : 'Delete Benchmark' }}
            </button>
          </div>

        </div>
      </div>
    </Teleport>

  </section>
</template>
