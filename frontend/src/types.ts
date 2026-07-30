export type Severity = 'critical' | 'warning' | 'info' | 'healthy'

export interface PodReport {
  name: string
  namespace: string
  status: string
  restarts: number
  severity: Severity
  issues: string[]
  recommendation: string
  timestamp: string
}

export interface NodeReport {
  name: string
  status: string
  conditions: string[]
  cpu_usage_percent: number | null
  memory_usage_percent: number | null
  severity: Severity
  issues: string[]
  recommendation: string
  timestamp: string
}

export interface LogAnalysis {
  pod_name: string
  namespace: string
  error_patterns: string[]
  anomaly_detected: boolean
  severity: Severity
  summary: string
  recommendation: string
  timestamp: string
}

export interface ClusterHealthReport {
  cluster_name: string
  timestamp: string
  overall_severity: Severity
  pod_reports: PodReport[]
  node_reports: NodeReport[]
  log_analyses: LogAnalysis[]
  summary: string
  recommendations: string[]
  healthy_pods: number
  unhealthy_pods: number
  healthy_nodes: number
  unhealthy_nodes: number
}