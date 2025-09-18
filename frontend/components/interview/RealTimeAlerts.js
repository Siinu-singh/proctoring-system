import { useState, useEffect } from 'react'

export default function RealTimeAlerts({ alerts, onDismiss }) {
  const [visibleAlerts, setVisibleAlerts] = useState([])

  useEffect(() => {
    if (alerts.length > 0) {
      const newAlert = alerts[0]
      setVisibleAlerts(prev => [newAlert, ...prev.slice(0, 2)])
      
      // Auto dismiss after 5 seconds
      setTimeout(() => {
        setVisibleAlerts(prev => prev.filter(alert => alert.timestamp !== newAlert.timestamp))
      }, 5000)
    }
  }, [alerts])

  const getAlertStyle = (type) => {
    switch (type) {
      case 'danger':
        return 'bg-red-500 border-red-600 text-white'
      case 'warning':
        return 'bg-yellow-500 border-yellow-600 text-white'
      default:
        return 'bg-blue-500 border-blue-600 text-white'
    }
  }

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2">
      {visibleAlerts.map((alert, index) => (
        <div
          key={alert.timestamp}
          className={`${getAlertStyle(alert.type)} px-4 py-3 rounded-lg border-l-4 shadow-lg max-w-sm animate-slide-in`}
        >
          <div className="flex justify-between items-start">
            <div>
              <div className="font-semibold text-sm">Real-time Alert</div>
              <div className="text-sm">{alert.message}</div>
            </div>
            <button
              onClick={() => setVisibleAlerts(prev => prev.filter((_, i) => i !== index))}
              className="ml-2 text-white hover:text-gray-200"
            >
              ×
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}