export interface Workstation {
  id: string
  name: string
  gpu_name: string
  gpu_vram: number
  cpu_name: string
  cpu_cores: number
  cpu_threads: number
  ram_total: number
  os: string
  created_at: string
}