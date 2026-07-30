import { ClusterHealthReport } from '../types'
import { SeverityBadge, severityConfig } from './SeverityBadge'

export function HealthSummary({ report }: { report: ClusterHealthReport }) {
  const config = severityConfig[report.overall_severity]

  return (
    <div className={`rounded-lg border ${config.border} ${config.bg} p-6`}>
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold">Cluster Health</h2>
        <SeverityBadge severity={report.overall_severity} />
      </div>
      <p className="text-gray-300 mb-4">{report.summary || 'No data yet'}</p>
      <div className="grid grid-cols-4 gap-4">
        <StatCard label="Healthy Pods" value={report.healthy_pods} color="emerald" />
        <StatCard label="Unhealthy Pods" value={report.unhealthy_pods} color="red" />
        <StatCard label="Healthy Nodes" value={report.healthy_nodes} color="emerald" />
        <StatCard label="Unhealthy Nodes" value={report.unhealthy_nodes} color="red" />
      </div>
    </div>
  )
}

function StatCard({ label, value, color }: { label: string; value: number; color: string }) {
  const colorClass = color === 'emerald' ? 'text-emerald-400' : 'text-red-400'
  return (
    <div className="bg-gray-900 rounded-lg p-3 text-center">
      <div className={`text-2xl font-bold ${colorClass}`}>{value}</div>
      <div className="text-xs text-gray-500 mt-1">{label}</div>
    </div>
  )
}