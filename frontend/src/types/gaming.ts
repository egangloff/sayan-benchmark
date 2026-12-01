export interface GamingFile {
  filename: string
  size: number
  modified_at: number
  has_summary: boolean
}

export interface GamingImport {
  name: string
  game: string
  filename: string
  parameters: Record<string, unknown>
  notes?: string | null
}

export interface GamingSample {
  id: number
  benchmark_id: string
  elapsed: number
  fps: number
  frametime: number
}

export interface GamingResult {
  id: number
  benchmark_id: string

  sample_count: number
  duration: number
  average_sampled_fps: number

  native_summary: Record<string, number>
  hardware_metadata: Record<string, string>

  source_file: string
  created_at: string
}