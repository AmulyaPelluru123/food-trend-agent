const BASE = '/api'

export async function startAnalysis(location, subreddits = null) {
  const res = await fetch(`${BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ location, subreddits })
  })
  return res.json()
}

export async function getJob(jobId) {
  const res = await fetch(`${BASE}/job/${jobId}`)
  return res.json()
}

export async function listReports() {
  const res = await fetch(`${BASE}/reports`)
  return res.json()
}

export async function getReport(filename) {
  const res = await fetch(`${BASE}/reports/${filename}`)
  return res.json()
}
