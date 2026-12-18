import { useEffect, useState } from 'react'
import { getHealth } from './api/health.js'

export default function App() {
  const [attempt, setAttempt] = useState(0)
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    const controller = new AbortController()
    getHealth(controller.signal)
      .then((response) => setStatus(response.data?.status === 'ok' ? 'success' : 'error'))
      .catch(() => {
        if (!controller.signal.aborted) setStatus('error')
      })
    return () => controller.abort()
  }, [attempt])

  function handleRetry() {
    setStatus('loading')
    setAttempt((previous) => previous + 1)
  }

  return (
    <main className="card">
      <h1>Student Management System</h1>
      <p>API connection</p>
      <div role="status" aria-live="polite">
        {status === 'loading' && <p>Checking connection...</p>}
        {status === 'success' && <p>API OK</p>}
        {status === 'error' && <p>Unable to reach the API. Check that the backend is running.</p>}
      </div>
      {status === 'error' && <button type="button" onClick={handleRetry}>Retry</button>}
    </main>
  )
}
