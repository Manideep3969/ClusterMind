import { NodeReport } from '../types'
import { SeverityBadge, SeverityIcon } from './SeverityBadge'

export function NodeCards({ nodes }: { nodes: NodeReport[] }) {
  if (nodes.length === 0) {
    return <div className="text-gray-500 text-center py-8">No node data available</div>
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {nodes.map((node) => (
        <div key={node.name} className="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-mono text-sm font-semibold">{node.name}</h3>
            <SeverityBadge severity={node.severity} />
          </div>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-500">Status</span>
              <span className={`text-xs ${node.status === 'Ready' ? 'text-emerald-400' : 'text-red-400'}`}>
                <SeverityIcon severity={node.severity} /> {node.status}
              </span>
            </div>
            {(node.cpu_usage_percent !== null) && (
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500">CPU</span>
                <span className="text-xs">{node.cpu_usage_percent?.toFixed(1)}%</span>
              </div>
            )}
            {(node.memory_usage_percent !== null) && (
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500">Memory</span>
                <span className="text-xs">{node.memory_usage_percent?.toFixed(1)}%</span>
              </div>
            )}
            {node.issues.length > 0 && (
              <div className="mt-2 pt-2 border-t border-gray-800">
                {node.issues.map((issue, i) => (
                  <div key={i} className="text-xs text-amber-400">{issue}</div>
                ))}
              </div>
            )}
            {node.recommendation && (
              <div className="text-xs text-gray-500 mt-2 italic">{node.recommendation}</div>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}