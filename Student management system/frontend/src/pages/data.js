import { useEffect, useState } from 'react'
import { client } from '../api/client.js'

export function useData(url, initial = null) {
  const [data, setData] = useState(initial), [error, setError] = useState(''), [loading, setLoading] = useState(true), [version, setVersion] = useState(0)
  useEffect(() => {
    let active = true
    setLoading(true); setError('')
    client.get(url).then(response => { if (active) setData(response.data) }).catch(err => { if (active) setError(err.response?.data?.error?.message || 'Unable to load data') }).finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [url, version])
  return { data, loading, error, reload: () => setVersion(v => v + 1) }
}

export function departmentOptions(data) { return [{ value: '', label: 'Select department' }, ...(data?.data || []).map(d => ({ value: d.id, label: `${d.code} — ${d.name}` }))] }
export function apiError(error) { return error.response?.data?.error?.message || 'Something went wrong. Please try again.' }
