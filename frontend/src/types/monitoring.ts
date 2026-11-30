
export interface GPUStats {
  name: string
  utilization: number
  temperature: number
  memory_used: number
  memory_total: number
  power: number
  power_limit: number
  clock: number
}

export interface CPUStats {
  utilization: number
  physical_cores: number
  logical_cores: number
  frequency: number
}

export interface MemoryStats {
  used: number
  total: number
  utilization: number
}

export interface Metrics {
  timestamp: number
  gpu: GPUStats
  cpu: CPUStats
  memory: MemoryStats
}

export type ConnectionStatus =
  | 'connecting'
  | 'connected'
  | 'disconnected'
