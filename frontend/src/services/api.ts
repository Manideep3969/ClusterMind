import { ClusterHealthReport } from '../types'

const API_BASE = '/api'

export async function fetchClusterHealth(): Promise<ClusterHealthReport> {
  const res = await fetch(`${API_BASE}/scan`, { method: 'POST' })
  if (!res.ok) throw new Error('Failed to trigger scan')
  return res.json()
}

export async function fetchPods() {
  const res = await fetch(`${API_BASE}/pods`)
  if (!res.ok) throw new Error('Failed to fetch pods')
  return res.json()
}

export async function fetchNodes() {
  const res = await fetch(`${API_BASE}/nodes`)
  if (!res.ok) throw new Error('Failed to fetch nodes')
  return res.json()
}

export async function fetchMetrics() {
  const res = await fetch(`${API_BASE}/metrics`)
  if (!res.ok) throw new Error('Failed to fetch metrics')
  return res.json()
}

export function createWebSocket(onMessage: (data: ClusterHealthReport) => void): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const ws = new WebSocket(`${protocol}//${window.location.host}/ws`)

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      if (data.type !== 'heartbeat') {
        onMessage(data)
      }
    } catch {
      // ignore non-JSON messages
    }
  }

  ws.onclose = () => {
    setTimeout(() => {
      const newWs = createWebSocket(onMessage)
      Object.assign(ws, newWs)
    }, 5000)
  }

  return ws
}