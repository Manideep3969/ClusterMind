import { LogAnalysis } from '../types'
import { SeverityBadge } from './SeverityBadge'

export function LogAnalysisPanel({ analyses }: { analyses: LogAnalysis[] }) {
  if (analyses.length === 0) {
    return <div className="text-gray-500 text-center py-8">No log analysis available</div>
  }

  return (
    <div className="space-y-3">
      {analyses.map((analysis) => (
        <div key={`${analysis.namespace}/${analysis.pod_name}`} className="bg-gray-900 border border-gray-800 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <span className="font-mono text-sm">{analysis.pod_name}</span>
              <span className="text-xs text-gray-500">({analysis.namespace})</span>
            </div>
            <SeverityBadge severity={analysis.severity} />
          </div>
          <p className="text-sm text-gray-300 mb-2">{analysis.summary}</p>
          {analysis.error_patterns.length > 0 && (
            <div className="mb-2">
              <span className="text-xs text-gray-500">Error patterns:</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {analysis.error_patterns.map((pattern, i) => (
                  <span key={i} className="px-2 py-0.5 bg-red-950 text-red-400 rounded text-xs">
                    {pattern}
                  </span>
                ))}
              </div>
            </div>
          )}
          {analysis.recommendation && (
            <div className="text-xs text-emerald-400 mt-2">
              → {analysis.recommendation}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}