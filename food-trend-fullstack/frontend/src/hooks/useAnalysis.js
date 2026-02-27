import { useState, useEffect, useRef } from 'react'
import { startAnalysis, getJob } from '../api/client'

export function useAnalysis() {
  const [state, setState] = useState({
    jobId: null,
    status: 'idle', // idle | running | done | error
    progress: 0,
    message: '',
    report: null,
    error: null
  })
  const pollRef = useRef(null)

  const run = async (location, subreddits) => {
    setState({ jobId: null, status: 'running', progress: 0, message: 'Starting...', report: null, error: null })
    try {
      const { job_id } = await startAnalysis(location, subreddits)
      setState(s => ({ ...s, jobId: job_id }))
      // Poll every 1.2s
      pollRef.current = setInterval(async () => {
        const job = await getJob(job_id)
        setState(s => ({
          ...s,
          status: job.status,
          progress: job.progress,
          message: job.message,
          report: job.result || null,
          error: job.status === 'error' ? job.message : null
        }))
        if (job.status === 'done' || job.status === 'error') {
          clearInterval(pollRef.current)
        }
      }, 1200)
    } catch (e) {
      setState(s => ({ ...s, status: 'error', error: e.message }))
    }
  }

  const reset = () => {
    clearInterval(pollRef.current)
    setState({ jobId: null, status: 'idle', progress: 0, message: '', report: null, error: null })
  }

  useEffect(() => () => clearInterval(pollRef.current), [])

  return { ...state, run, reset }
}
