import { PodReport } from '../types'
import { SeverityBadge, SeverityIcon } from './SeverityBadge'

export function PodTable({ pods }: { pods: PodReport[] }) {
  if (pods.length === 0) {
    return <div className="text-gray-500 text-center py-8">No pod data available</div>
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-800">
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Status</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Pod</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Namespace</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Phase</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Restarts</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Severity</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Issues</th>
            <th className="text-left py-3 px-4 text-gray-500 font-medium">Recommendation</th>
          </tr>
        </thead>
        <tbody>
          {pods.map((pod) => (
            <tr key={`${pod.namespace}/${pod.name}`} className="border-b border-gray-800/50 hover:bg-gray-900/50">
              <td className="py-3 px-4">
                <SeverityIcon severity={pod.severity} />
              </td>
              <td className="py-3 px-4 font-mono text-xs">{pod.name}</td>
              <td className="py-3 px-4 text-gray-400">{pod.namespace}</td>
              <td className="py-3 px-4">
                <span className={`px-2 py-0.5 rounded text-xs ${
                  pod.status === 'Running' ? 'bg-emerald-950 text-emerald-400' :
                  pod.status === 'CrashLoopBackOff' ? 'bg-red-950 text-red-400' :
                  pod.status === 'OOMKilled' ? 'bg-red-950 text-red-400' :
                  pod.status === 'ImagePullBackOff' ? 'bg-amber-950 text-amber-400' :
                  'bg-gray-800 text-gray-400'
                }`}>
                  {pod.status}
                </span>
              </td>
              <td className="py-3 px-4">
                <span className={pod.restarts > 5 ? 'text-red-400 font-bold' : pod.restarts > 0 ? 'text-amber-400' : 'text-gray-400'}>
                  {pod.restarts}
                </span>
              </td>
              <td className="py-3 px-4"><SeverityBadge severity={pod.severity} /></td>
              <td className="py-3 px-4">
                <div className="max-w-xs">
                  {pod.issues.map((issue, i) => (
                    <div key={i} className="text-xs text-gray-400 truncate">{issue}</div>
                  ))}
                </div>
              </td>
              <td className="py-3 px-4 text-xs text-gray-500 max-w-xs truncate">{pod.recommendation}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}