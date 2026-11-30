
export type BenchmarkStatus =
  | 'pending'
  | 'running'
  | 'completed'
  | 'interrupted'
  | 'failed'

export interface BenchmarkCreate {
  name: string
  model: string
  task: string
  parameters: Record<string, unknown>
  notes: string | null
}

export interface Benchmark extends BenchmarkCreate {
  id: string
  workstation_id: string
  status: BenchmarkStatus
  created_at: string
  started_at: string | null
  finished_at: string | null
  duration: number | null
}

export interface BenchmarkUpdate {
  name?: string
  notes?: string | null
}

export interface ActiveBenchmark {
  recording: boolean
  benchmark_id: string | null
  elapsed: number
}

export interface BenchmarkResult {
  benchmark_id: string
  sample_count: number
  peak_vram: number
  peak_ram: number
  max_temperature: number
  average_gpu_utilization: number
  average_cpu_utilization: number
  peak_power: number
  average_power: number
  energy_wh: number
  created_at: string
}

export interface BenchmarkSample {
  id: number
  benchmark_id: string
  timestamp: number
  elapsed: number
  gpu_utilization: number
  gpu_temperature: number
  gpu_clock: number
  gpu_power: number
  gpu_power_limit: number
  vram_used: number
  cpu_utilization: number
  cpu_frequency: number
  ram_used: number
}
