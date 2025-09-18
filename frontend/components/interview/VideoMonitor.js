import { useState, useEffect, useRef } from 'react'

export default function VideoMonitor({ sessionId, onAlert, onStatsUpdate, active }) {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const [stream, setStream] = useState(null)
  const [processing, setProcessing] = useState(false)
  const [stats, setStats] = useState({
    focusLoss: 0,
    suspiciousEvents: 0,
    duration: 0
  })

  useEffect(() => {
    if (active) {
      startCamera()
      const interval = setInterval(captureAndProcess, 3000) // Process every 3 seconds
      const durationInterval = setInterval(() => {
        setStats(prev => {
          const newStats = { ...prev, duration: prev.duration + 1 }
          onStatsUpdate(newStats)
          return newStats
        })
      }, 1000)

      return () => {
        clearInterval(interval)
        clearInterval(durationInterval)
        stopCamera()
      }
    }
  }, [active, sessionId])

  const startCamera = async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 },
        audio: false
      })
      
      setStream(mediaStream)
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream
      }
    } catch (error) {
      console.error('Camera access denied:', error)
      onAlert({
        type: 'error',
        message: 'Camera access denied. Please allow camera permissions.',
        timestamp: new Date().toISOString()
      })
    }
  }

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop())
      setStream(null)
    }
  }

  const captureAndProcess = async () => {
    if (!videoRef.current || !canvasRef.current || processing) return

    setProcessing(true)
    
    try {
      const canvas = canvasRef.current
      const video = videoRef.current
      const ctx = canvas.getContext('2d')
      
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      ctx.drawImage(video, 0, 0)
      
      const frameData = canvas.toDataURL('image/jpeg', 0.8)
      
      const response = await fetch('http://localhost:8000/api/process-frame', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          frame_data: frameData,
          timestamp: new Date().toISOString()
        })
      })
      
      const data = await response.json()

      if (data.events && data.events.length > 0) {
        data.events.forEach(event => {
          onAlert({
            type: getAlertType(event),
            message: event,
            timestamp: new Date().toISOString()
          })
        })

        setStats(prev => {
          const newStats = {
            ...prev,
            focusLoss: prev.focusLoss + (data.events.some(e => e.includes('Looking away')) ? 1 : 0),
            suspiciousEvents: prev.suspiciousEvents + data.events.filter(e => e.includes('object') || e.includes('Multiple')).length
          }
          onStatsUpdate(newStats)
          return newStats
        })
      }

    } catch (error) {
      console.error('Frame processing error:', error)
    } finally {
      setProcessing(false)
    }
  }

  const getAlertType = (event) => {
    if (event.includes('No face') || event.includes('Multiple faces')) return 'danger'
    if (event.includes('Looking away')) return 'warning'
    if (event.includes('object')) return 'danger'
    return 'info'
  }

  return (
    <div className="relative">
      <div className="video-container mx-auto">
        <video
          ref={videoRef}
          autoPlay
          muted
          playsInline
          className="w-full h-full object-cover"
        />
        <canvas
          ref={canvasRef}
          className="hidden"
        />
        
        {processing && (
          <div className="absolute top-2 right-2 bg-blue-600 text-white px-2 py-1 rounded text-xs">
            Processing...
          </div>
        )}
        
        <div className="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white px-2 py-1 rounded text-xs">
          Session: {sessionId?.slice(0, 8)}...
        </div>
      </div>
      
      <div className="mt-4 grid grid-cols-3 gap-4 text-center">
        <div className="bg-gray-50 p-3 rounded">
          <div className="text-2xl font-bold text-blue-600">{Math.floor(stats.duration / 60)}:{(stats.duration % 60).toString().padStart(2, '0')}</div>
          <div className="text-sm text-gray-600">Duration</div>
        </div>
        <div className="bg-gray-50 p-3 rounded">
          <div className="text-2xl font-bold text-yellow-600">{stats.focusLoss}</div>
          <div className="text-sm text-gray-600">Focus Loss</div>
        </div>
        <div className="bg-gray-50 p-3 rounded">
          <div className="text-2xl font-bold text-red-600">{stats.suspiciousEvents}</div>
          <div className="text-sm text-gray-600">Violations</div>
        </div>
      </div>
    </div>
  )
}