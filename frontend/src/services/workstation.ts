
import type { Workstation } from '../types/workstation'
import { ApiError } from './api'

const BASE_URL = '/api/workstations'

async function request<T>(path = ''): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`)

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

export const workstationApi = {
  current: () =>
    request<Workstation>('/current'),

  list: () =>
    request<Workstation[]>(),

  get: (id: string) =>
    request<Workstation>(`/${id}`),
}
