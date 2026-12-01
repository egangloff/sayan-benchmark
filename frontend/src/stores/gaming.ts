import { ref } from 'vue'
import { defineStore } from 'pinia'

import { gamingApi } from '../services/gaming'

import type { Benchmark } from '../types/benchmark'

import type {
  GamingFile,
  GamingImport,
  GamingResult,
  GamingSample,
} from '../types/gaming'

export const useGamingStore = defineStore(
  'gaming',
  () => {
    const benchmarks = ref<Benchmark[]>([])
    const files = ref<GamingFile[]>([])

    const selectedBenchmark = ref<Benchmark | null>(null)
    const result = ref<GamingResult | null>(null)
    const samples = ref<GamingSample[]>([])

    const loading = ref(false)
    const loadingFiles = ref(false)
    const loadingDetail = ref(false)
    const importing = ref(false)

    const error = ref<string | null>(null)

    let detailRequestId = 0

    function clearError() {
      error.value = null
    }

    function setError(err: unknown) {
      error.value = err instanceof Error
        ? err.message
        : 'An unexpected error occurred'
    }

    async function loadBenchmarks() {
      loading.value = true
      clearError()

      try {
        benchmarks.value = await gamingApi.list()
      } catch (err) {
        setError(err)
      } finally {
        loading.value = false
      }
    }

    async function loadFiles() {
      loadingFiles.value = true
      clearError()

      try {
        files.value = await gamingApi.files()
      } catch (err) {
        setError(err)
      } finally {
        loadingFiles.value = false
      }
    }

    async function importRecording(data: GamingImport) {
      if (importing.value) return null

      importing.value = true
      clearError()

      try {
        const benchmark =
          await gamingApi.importRecording(data)

        benchmarks.value.unshift(benchmark)

        return benchmark

      } catch (err) {
        setError(err)
        return null

      } finally {
        importing.value = false
      }
    }

    async function loadDetail(id: string) {
      const requestId = ++detailRequestId

      loadingDetail.value = true
      clearError()

      selectedBenchmark.value = null
      result.value = null
      samples.value = []

      try {
        const [benchmark, gamingResult, gamingSamples] =
          await Promise.all([
            gamingApi.get(id),
            gamingApi.results(id),
            gamingApi.samples(id),
          ])

        if (requestId !== detailRequestId) return

        selectedBenchmark.value = benchmark
        result.value = gamingResult
        samples.value = gamingSamples

      } catch (err) {
        if (requestId === detailRequestId) {
          setError(err)
        }

      } finally {
        if (requestId === detailRequestId) {
          loadingDetail.value = false
        }
      }
    }

    async function deleteBenchmark(id: string) {
      clearError()

      try {
        await gamingApi.delete(id)

        benchmarks.value = benchmarks.value.filter(
          benchmark => benchmark.id !== id,
        )

        if (selectedBenchmark.value?.id === id) {
          selectedBenchmark.value = null
          result.value = null
          samples.value = []
        }

        return true

      } catch (err) {
        setError(err)
        return false
      }
    }

    return {
      benchmarks,
      files,
      selectedBenchmark,
      result,
      samples,
      loading,
      loadingFiles,
      loadingDetail,
      importing,
      error,
      clearError,
      loadBenchmarks,
      loadFiles,
      importRecording,
      loadDetail,
      deleteBenchmark,
    }
  },
)