import { Severity } from '../types'

const severityConfig: Record<Severity, { bg: string; text: string; border: string; pulse: string }> = {
  critical: { bg: 'bg-red-950', text: 'text-red-400', border: 'border-red-500', pulse: 'animate-pulse' },
  warning: { bg: 'bg-amber-950', text: 'text-amber-400', border: 'border-amber-500', pulse: '' },
  info: { bg: 'bg-blue-950', text: 'text-blue-400', border: 'border-blue-500', pulse: '' },
  healthy: { bg: 'bg-emerald-950', text: 'text-emerald-400', border: 'border-emerald-500', pulse: '' },
}

export function SeverityBadge({ severity }: { severity: Severity }) {
  const config = severityConfig[severity]
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.bg} ${config.text} ${config.border} border ${config.pulse}`}>
      {severity.toUpperCase()}
    </span>
  )
}

export function SeverityIcon({ severity }: { severity: Severity }) {
  const config = severityConfig[severity]
  switch (severity) {
    case 'critical':
      return <span className={`${config.text} ${config.pulse}`}>✕</span>
    case 'warning':
      return <span className={config.text}>⚠</span>
    case 'info':
      return <span className={config.text}>ℹ</span>
    case 'healthy':
      return <span className={config.text}>✓</span>
  }
}

export { severityConfig }