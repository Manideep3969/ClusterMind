import { useState, useEffect, useCallback } from 'react'
import { ClusterHealthReport } from '../types'
import { fetchClusterHealth, createWebSocket } from '../services/api'

const INITIAL_REPORT: ClusterHealthReport = {
  cluster_name: '',
  timestamp: '',
  overall_severity: 'healthy',
  pod_reports: [],
  node_reports: [],
  log_analyses: [],
  summary: 'Waiting for first scan...',
  recommendations: [],
  healthy_pods: 0,
  unhealthy_pods: 0,
  healthy_nodes: 0,
  unhealthy_nodes: 0,
}

export function useClusterHealth() {
  const [report, setReport] = useState<ClusterHealthReport>(INITIAL_REPORT)
  const [loading, setLoading] = useState(false)
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    const ws = createWebSocket((data) => {
      setReport(data)
      setConnected(true)
    })

    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)

    return () => ws.close()
  }, [])

  const scan = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchClusterHealth()
      setReport(data)
    } catch (err) {
      console.error('Scan failed:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  return { report, loading, connected, scan }
}