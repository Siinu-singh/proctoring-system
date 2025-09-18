export default function AlertPanel({ alerts }) {
  const getAlertClass = (type) => {
    switch (type) {
      case 'danger':
        return 'alert-danger'
      case 'warning':
        return 'alert-warning'
      case 'success':
        return 'alert-success'
      default:
        return 'bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded'
    }
  }

  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString()
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Real-time Alerts</h3>
      
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {alerts.length === 0 ? (
          <div className="text-gray-500 text-center py-4">
            No alerts yet
          </div>
        ) : (
          alerts.map((alert, index) => (
            <div key={index} className={`${getAlertClass(alert.type)} text-sm`}>
              <div className="flex justify-between items-start">
                <span className="flex-1">{alert.message}</span>
                <span className="text-xs opacity-75 ml-2">
                  {formatTime(alert.timestamp)}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
      
      {alerts.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="text-sm text-gray-600">
            Total alerts: {alerts.length}
          </div>
        </div>
      )}
    </div>
  )
}