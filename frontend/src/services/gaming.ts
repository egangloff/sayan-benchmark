import { ApiError, benchmarkApi } from './api'

import type { Benchmark } from '../types/benchmark'

import type {
  GamingFile,
  GamingImport,
  GamingResult,
  GamingSample,
} from '../types/gaming'

const BASE_URL = '/api/gaming'

async function request<T>(
  path = '',
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers)

  if (options.body) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(
    `${BASE_URL}${path}`,
    {
      ...options,
      headers,
    },
  )

  if (!response.ok) {
    const error = await response.json().catch(() => null)

    throw new ApiError(
      response.status,
      typeof error?.detail === 'string'
        ? error.detail
        : `HTTP error ${response.status}`,
    )
  }

  return response.json() as Promise<T>
}

export const gamingApi = {
  async list(): Promise<Benchmark[]> {
    const benchmarks = await benchmarkApi.list()

    return benchmarks.filter(
      benchmark => benchmark.task === 'gaming',
    )
  },

  files() {
    return request<GamingFile[]>('/files')
  },

  importRecording(data: GamingImport) {
    return request<Benchmark>('/import', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },

  get(id: string) {
    return benchmarkApi.get(id)
  },

  results(id: string) {
    return request<GamingResult>(`/${id}/results`)
  },

  samples(id: string) {
    return request<GamingSample[]>(`/${id}/samples`)
  },

  delete(id: string) {
    return benchmarkApi.delete(id)
  },
}