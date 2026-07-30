export function Recommendations({ recommendations }: { recommendations: string[] }) {
  if (recommendations.length === 0) {
    return <div className="text-gray-500 text-center py-4">No recommendations yet</div>
  }

  return (
    <div className="space-y-3">
      {recommendations.map((rec, i) => (
        <div key={i} className="flex items-start gap-3 bg-gray-900 border border-gray-800 rounded-lg p-3">
          <span className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-950 text-blue-400 flex items-center justify-center text-xs font-bold">
            {i + 1}
          </span>
          <p className="text-sm text-gray-300">{rec}</p>
        </div>
      ))}
    </div>
  )
}