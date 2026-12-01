
export type GenerationStatus =
  | 'offline'
  | 'idle'
  | 'generating'
  | 'completed'
  | 'error'
  | 'interrupted'

export interface ComfyUIStatus {
  connected: boolean
  status: GenerationStatus

  prompt_id: string | null

  started_at: number | null
  finished_at: number | null

  elapsed: number
  duration: number | null

  queue_running: number
  queue_pending: number

  cached_nodes: number

  error: string | null
}
