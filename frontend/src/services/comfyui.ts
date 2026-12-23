
import type {
  AutoRecordConfig,
  AutoRecordStatus,
} from '../types/comfyui'

import { ApiError } from './api'

const BASE_URL = '/api/comfyui'

async function request<T>(
  path: string,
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
      cache: 'no-store',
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

export const comfyuiApi = {

  getAutoRecord(signal?: AbortSignal) {
    return request<AutoRecordStatus>(
      '/auto-record',
      signal ? { signal } : {},
    )
  },

  configureAutoRecord(config: AutoRecordConfig) {
    return request<AutoRecordStatus>(
      '/auto-record',
      {
        method: 'PUT',
        body: JSON.stringify(config),
      },
    )
  },
  
  resetCounter() {
    return request<AutoRecordStatus>(
        '/auto-record/reset-counter',
        {
        method: 'POST',
        },
    )
    },
}
