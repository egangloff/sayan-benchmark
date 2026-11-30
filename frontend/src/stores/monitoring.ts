
import { ref } from 'vue'
import { defineStore } from 'pinia'

import type {
  Metrics,
  ConnectionStatus,
} from '../types/monitoring'

export const useMonitoringStore = defineStore(
  'monitoring',
  () => {
    const metrics = ref<Metrics | null>(null)
    const history = ref<Metrics[]>([])
    const status = ref<ConnectionStatus>('disconnected')

    let socket: WebSocket | null = null
    let reconnectTimer: ReturnType<typeof setTimeout>
    let stopped = true

    function connect() {
      if (stopped || socket) return

      status.value = 'connecting'

      const protocol =
        window.location.protocol === 'https:'
          ? 'wss:'
          : 'ws:'

      const ws = new WebSocket(
        `${protocol}//${window.location.host}/ws/metrics`
      )

      socket = ws

      ws.onopen = () => {
        if (socket !== ws) return
        status.value = 'connected'
      }

      ws.onmessage = (event) => {
        if (socket !== ws) return

        try {
          const data: Metrics = JSON.parse(event.data)

          metrics.value = data

          history.value = [
            ...history.value,
            data,
          ].slice(-60)

        } catch (error) {
          console.error('Invalid metrics payload', error)
        }
      }

      ws.onclose = () => {
        if (socket !== ws) return

        socket = null
        status.value = 'disconnected'

        if (!stopped) {
          reconnectTimer = setTimeout(connect, 3000)
        }
      }

      ws.onerror = () => {
        ws.close()
      }
    }

    function start() {
      if (!stopped) return

      stopped = false
      connect()
    }

    function stop() {
      stopped = true
      clearTimeout(reconnectTimer)

      const ws = socket
      socket = null

      ws?.close()

      status.value = 'disconnected'
    }

    return {
      metrics,
      history,
      status,
      start,
      stop,
    }
  }
)
