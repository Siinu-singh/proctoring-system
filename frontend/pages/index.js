import { useState } from 'react'
import { useRouter } from 'next/router'

export default function Home() {
  const [candidateName, setCandidateName] = useState('')
  const [interviewType, setInterviewType] = useState('technical')
  const [loading, setLoading] = useState(false)
  const router = useRouter()

  const startInterview = async (e) => {
    e.preventDefault()
    if (!candidateName.trim()) return

    setLoading(true)
    try {
      const response = await fetch('http://localhost:8000/api/start-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          candidate_name: candidateName,
          interview_type: interviewType
        })
      })
      
      const data = await response.json()
      router.push(`/interview?session=${data.session_id}&name=${candidateName}`)
    } catch (error) {
      alert('Failed to start session: ' + error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-6">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">ProctorTrack</h1>
          <p className="text-gray-600 mt-2">Video Interview Proctoring System</p>
        </div>

        <form onSubmit={startInterview}>
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Candidate Name
              </label>
              <input
                type="text"
                value={candidateName}
                onChange={(e) => setCandidateName(e.target.value)}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                placeholder="Enter your full name"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">
                Interview Type
              </label>
              <select
                value={interviewType}
                onChange={(e) => setInterviewType(e.target.value)}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="technical">Technical Interview</option>
                <option value="behavioral">Behavioral Interview</option>
                <option value="coding">Coding Interview</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
            >
              {loading ? 'Starting...' : 'Start Interview'}
            </button>
          </div>
        </form>

        <div className="mt-6 text-center">
          <button
            onClick={() => router.push('/reports')}
            className="text-blue-600 hover:text-blue-500 text-sm"
          >
            View Previous Reports
          </button>
        </div>
      </div>
    </div>
  )
}