
import type {
  Benchmark,
  BenchmarkCreate,
  BenchmarkUpdate,
  ActiveBenchmark,
  BenchmarkResult,
  BenchmarkSample,
} from '../types/benchmark'

const BASE_URL = '/api/benchmarks'

export class ApiError extends Error {
  public readonly status: number

  constructor(status: number, message: string) {
    super(message)

    this.name = 'ApiError'
    this.status = status
  }
}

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

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

export const benchmarkApi = {
  list() {
    return request<Benchmark[]>()
  },

  get(id: string) {
    return request<Benchmark>(`/${id}`)
  },

  create(data: BenchmarkCreate) {
    return request<Benchmark>('', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },

  update(id: string, data: BenchmarkUpdate) {
    return request<Benchmark>(`/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    })
  },

  delete(id: string) {
    return request<void>(`/${id}`, {
      method: 'DELETE',
    })
  },

  start(id: string) {
    return request<Benchmark>(`/${id}/start`, {
      method: 'POST',
    })
  },

  stop(id: string) {
    return request<Benchmark>(`/${id}/stop`, {
      method: 'POST',
    })
  },

  active() {
    return request<ActiveBenchmark>('/active')
  },

  results(id: string) {
    return request<BenchmarkResult>(`/${id}/results`)
  },

  samples(id: string) {
    return request<BenchmarkSample[]>(`/${id}/samples`)
  },

  exportUrl(id: string, format: 'json' | 'csv') {
    return `${BASE_URL}/${id}/export?format=${format}`
  },
}
