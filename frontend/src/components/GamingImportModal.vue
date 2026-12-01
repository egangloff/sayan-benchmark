<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { storeToRefs } from 'pinia'
import { X, Upload, RefreshCw } from 'lucide-vue-next'

import { useGamingStore } from '../stores/gaming'

const emit = defineEmits<{
  close: []
  imported: [id: string]
}>()

const store = useGamingStore()

const {
  files,
  loadingFiles,
  importing,
  error,
} = storeToRefs(store)

const filename = ref('')
const name = ref('')
const game = ref('')
const resolution = ref('')
const quality = ref('')
const upscaling = ref('')
const frameGeneration = ref('unknown')
const captureType = ref('unknown')
const notes = ref('')

const inputClass =
  'w-full rounded-lg border border-slate-700 ' +
  'bg-[#0b1018] px-3 py-2 text-sm text-slate-100 ' +
  'outline-none focus:border-sky-400'

function formatSize(size: number): string {
  return `${(size / 1024).toFixed(1)} KB`
}

function close() {
  if (importing.value) return

  store.clearError()
  emit('close')
}

async function submit() {
  if (
    !filename.value ||
    !name.value.trim() ||
    !game.value.trim()
  ) return

  const benchmark = await store.importRecording({
    filename: filename.value,
    name: name.value.trim(),
    game: game.value.trim(),

    parameters: {
      resolution: resolution.value || null,
      quality: quality.value || null,
      upscaling: upscaling.value || null,
      frame_generation: frameGeneration.value,
      capture_type: captureType.value,
    },

    notes: notes.value.trim() || null,
  })

  if (benchmark) {
    emit('imported', benchmark.id)
  }
}

onMounted(() => store.loadFiles())
</script>

<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 z-50 flex items-center
             justify-center bg-black/70 p-4
             backdrop-blur-sm"
      @click.self="close"
    >
      <form
        role="dialog"
        aria-modal="true"
        aria-label="Import gaming recording"
        class="flex max-h-[90vh] w-full max-w-2xl
               flex-col gap-5 overflow-y-auto
               rounded-xl border border-slate-700
               bg-[#131c29] p-6 text-slate-100"
        @submit.prevent="submit"
      >
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-3">
            <Upload :size="24" class="text-sky-400" />

            <h3 class="text-xl font-semibold">
              Import MangoHud Recording
            </h3>
          </div>

          <button
            type="button"
            :disabled="importing"
            aria-label="Close"
            @click="close"
          >
            <X :size="20" class="text-slate-400" />
          </button>
        </div>

        <p class="text-sm text-slate-400">
          Import a completed MangoHud CSV recording
          and describe its benchmark conditions.
        </p>

        <div
          v-if="error"
          class="rounded-lg border border-red-500/30
                 bg-red-500/10 p-3 text-sm text-red-400"
        >
          {{ error }}
        </div>

        <fieldset
          :disabled="importing"
          class="flex flex-col gap-4"
        >
          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              MangoHud Recording
            </span>

            <div class="flex gap-2">
              <select
                v-model="filename"
                :class="inputClass"
                required
              >
                <option value="" disabled>
                  Select a recording
                </option>

                <option
                  v-for="file in files"
                  :key="file.filename"
                  :value="file.filename"
                >
                  {{ file.filename }}
                  ({{ formatSize(file.size) }})
                </option>
              </select>

              <button
                type="button"
                :disabled="loadingFiles"
                class="rounded-lg bg-slate-800 p-3"
                aria-label="Refresh recordings"
                @click="store.loadFiles()"
              >
                <RefreshCw
                  :size="18"
                  :class="{ 'animate-spin': loadingFiles }"
                />
              </button>
            </div>
          </label>

          <p
            v-if="!loadingFiles && files.length === 0"
            class="text-sm text-yellow-400"
          >
            No MangoHud recordings found.
          </p>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Benchmark Name
            </span>

            <input
              v-model="name"
              :class="inputClass"
              placeholder="Where Winds Meet - Ultra 1080p"
              maxlength="200"
              required
            />
          </label>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Game
            </span>

            <input
              v-model="game"
              :class="inputClass"
              placeholder="Where Winds Meet"
              maxlength="100"
              required
            />
          </label>

          <div class="grid grid-cols-2 gap-4">
            <label class="flex flex-col gap-2">
              <span class="text-sm text-slate-400">
                Resolution
              </span>

              <input
                v-model="resolution"
                :class="inputClass"
                placeholder="1920x1080"
              />
            </label>

            <label class="flex flex-col gap-2">
              <span class="text-sm text-slate-400">
                Graphics Quality
              </span>

              <select v-model="quality" :class="inputClass">
                <option value="">Not specified</option>
                <option value="Low">Low</option>
                <option value="Medium">Medium</option>
                <option value="High">High</option>
                <option value="Ultra">Ultra</option>
                <option value="Custom">Custom</option>
              </select>
            </label>

            <label class="flex flex-col gap-2">
              <span class="text-sm text-slate-400">
                Upscaling
              </span>

              <select
                v-model="upscaling"
                :class="inputClass"
              >
                <option value="">Not specified</option>
                <option value="Native">Native</option>
                <option value="DLSS Quality">DLSS Quality</option>
                <option value="DLSS Balanced">DLSS Balanced</option>
                <option value="DLSS Performance">DLSS Performance</option>
                <option value="FSR">FSR</option>
                <option value="XeSS">XeSS</option>
                <option value="Other">Other</option>
              </select>
            </label>

            <label class="flex flex-col gap-2">
              <span class="text-sm text-slate-400">
                Frame Generation
              </span>

              <select
                v-model="frameGeneration"
                :class="inputClass"
              >
                <option value="unknown">Not specified</option>
                <option value="off">Disabled</option>
                <option value="2x">2x</option>
                <option value="3x">3x</option>
                <option value="4x">4x</option>
                <option value="other">Other</option>
              </select>
            </label>
          </div>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Capture Type
            </span>

            <select
              v-model="captureType"
              :class="inputClass"
            >
              <option value="unknown">Not specified</option>
              <option value="gameplay">Gameplay</option>
              <option value="startup">Startup</option>
              <option value="builtin">Built-in Benchmark</option>
              <option value="stress">Stress Test</option>
            </select>
          </label>

          <label class="flex flex-col gap-2">
            <span class="text-sm text-slate-400">
              Notes
            </span>

            <textarea
              v-model="notes"
              :class="inputClass"
              rows="3"
              placeholder="Driver, Proton version, test conditions..."
            />
          </label>
        </fieldset>

        <div class="flex justify-end gap-3">
          <button
            type="button"
            :disabled="importing"
            class="rounded-lg bg-slate-800
                   px-4 py-2 text-sm"
            @click="close"
          >
            Cancel
          </button>

          <button
            type="submit"
            :disabled="
              importing ||
              !filename ||
              !name.trim() ||
              !game.trim()
            "
            class="rounded-lg bg-sky-600 px-4 py-2
                   text-sm font-semibold
                   hover:bg-sky-500 disabled:opacity-50"
          >
            {{ importing ? 'Importing...' : 'Import Recording' }}
          </button>
        </div>
      </form>
    </div>
  </Teleport>
</template>