
import { ref, onMounted, onUnmounted } from 'vue'
import type {
  Metrics,
  ConnectionStatus,
} from '../types/monitoring'

export function useMonitoring() {
  const metrics = ref<Metrics | null>(null)
  const history = ref<Metrics[]>([])
  const status = ref<ConnectionStatus>('connecting')

  let socket: WebSocket | null = null
  let reconnectTimer: ReturnType<typeof setTimeout>
  let stopped = false

  function connect() {
    if (stopped) return

    status.value = 'connecting'

    const protocol =
      window.location.protocol === 'https:' ? 'wss:' : 'ws:'

    socket = new WebSocket(
      `${protocol}//${window.location.host}/ws/metrics`
    )

    socket.onopen = () => {
      status.value = 'connected'
    }

    socket.onmessage = (event) => {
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

    socket.onclose = () => {
      status.value = 'disconnected'

      if (!stopped) {
        reconnectTimer = setTimeout(connect, 3000)
      }
    }

    socket.onerror = () => {
      socket?.close()
    }
  }

  onMounted(connect)

  onUnmounted(() => {
    stopped = true
    clearTimeout(reconnectTimer)
    socket?.close()
  })

  return {
    metrics,
    history,
    status,
  }
}
