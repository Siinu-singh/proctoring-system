export default function SessionInfo({ stats }) {
  const calculateIntegrityScore = () => {
    let score = 100
    score -= stats.focusLoss * 5
    score -= stats.suspiciousEvents * 10
    return Math.max(0, score)
  }

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600'
    if (score >= 60) return 'text-yellow-600'
    return 'text-red-600'
  }

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const integrityScore = calculateIntegrityScore()

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Session Statistics</h3>
      
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <span className="text-gray-600">Duration:</span>
          <span className="font-semibold">{formatDuration(stats.duration)}</span>
        </div>
        
        <div className="flex justify-between items-center">
          <span className="text-gray-600">Focus Loss Events:</span>
          <span className="font-semibold text-yellow-600">{stats.focusLoss}</span>
        </div>
        
        <div className="flex justify-between items-center">
          <span className="text-gray-600">Suspicious Events:</span>
          <span className="font-semibold text-red-600">{stats.suspiciousEvents}</span>
        </div>
        
        <div className="border-t pt-4">
          <div className="flex justify-between items-center">
            <span className="text-gray-600">Integrity Score:</span>
            <span className={`text-2xl font-bold ${getScoreColor(integrityScore)}`}>
              {integrityScore}%
            </span>
          </div>
          
          <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
            <div
              className={`h-2 rounded-full transition-all duration-300 ${
                integrityScore >= 80 ? 'bg-green-500' :
                integrityScore >= 60 ? 'bg-yellow-500' : 'bg-red-500'
              }`}
              style={{ width: `${integrityScore}%` }}
            ></div>
          </div>
        </div>
        
        <div className="text-xs text-gray-500 mt-4">
          <p>Score calculation:</p>
          <p>• Base: 100 points</p>
          <p>• Focus loss: -5 points each</p>
          <p>• Violations: -10 points each</p>
        </div>
      </div>
    </div>
  )
}