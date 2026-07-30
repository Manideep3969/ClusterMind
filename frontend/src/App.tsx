import { useClusterHealth } from './hooks/useClusterHealth'
import { HealthSummary } from './components/HealthSummary'
import { PodTable } from './components/PodTable'
import { NodeCards } from './components/NodeCards'
import { LogAnalysisPanel } from './components/LogAnalysisPanel'
import { Recommendations } from './components/Recommendations'

function App() {
  const { report, loading, connected, scan } = useClusterHealth()

  return (
    <div className="min-h-screen bg-gray-950">
      <header className="border-b border-gray-800 bg-gray-950/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold text-sm">
              K8
            </div>
            <div>
              <h1 className="text-lg font-bold">K8s Agent Watch</h1>
              <p className="text-xs text-gray-500">AI-Powered Cluster Health Monitor</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full ${connected ? 'bg-emerald-400' : 'bg-red-400'}`} />
              <span className="text-xs text-gray-500">{connected ? 'Connected' : 'Disconnected'}</span>
            </div>
            {report.timestamp && (
              <span className="text-xs text-gray-500">
                Last scan: {new Date(report.timestamp).toLocaleTimeString()}
              </span>
            )}
            <button
              onClick={scan}
              disabled={loading}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-sm font-medium transition-colors"
            >
              {loading ? 'Scanning...' : 'Scan Now'}
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        <HealthSummary report={report} />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <section className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <span className="text-blue-400">⎈</span> Node Health
            </h2>
            <NodeCards nodes={report.node_reports} />
          </section>

          <section className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <span className="text-amber-400">📋</span> Log Analysis
            </h2>
            <LogAnalysisPanel analyses={report.log_analyses} />
          </section>
        </div>

        <section className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="text-emerald-400">◉</span> Pod Health
          </h2>
          <PodTable pods={report.pod_reports} />
        </section>

        <section className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="text-purple-400">💡</span> Recommendations
          </h2>
          <Recommendations recommendations={report.recommendations} />
        </section>
      </main>

      <footer className="border-t border-gray-800 mt-8 py-4 text-center text-xs text-gray-600">
        K8s Agent Watch — Open Source AI-Powered Kubernetes Health Monitor
      </footer>
    </div>
  )
}

export default App