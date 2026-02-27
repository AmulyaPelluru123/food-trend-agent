import React, { useEffect, useState } from 'react'
import { listReports, getReport } from '../api/client.js'
import TrendPanel from '../components/TrendPanel.jsx'
import DishCards from '../components/DishCards.jsx'

export default function ReportsPage() {
  const [reports, setReports] = useState([])
  const [selected, setSelected] = useState(null)
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listReports()
      .then(data => { setReports(data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [])

  const loadReport = async (filename) => {
    setSelected(filename)
    setReport(null)
    const data = await getReport(filename)
    setReport(data)
  }

  if (loading) return (
    <div style={{ textAlign: 'center', padding: 80, color: '#aaa' }}>
      <div style={{ fontSize: 32, animation: 'pulse 1.5s infinite' }}>📂</div>
      <p style={{ marginTop: 12 }}>Loading reports...</p>
    </div>
  )

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '40px 24px' }}>
      <div style={{ marginBottom: 32, animation: 'fadeUp 0.4s ease' }}>
        <h1 style={{
          fontFamily: 'var(--font-display)', fontSize: 42, fontWeight: 900,
          fontStyle: 'italic', lineHeight: 1
        }}>Report Archive</h1>
        <p style={{ fontSize: 14, color: '#aaa', marginTop: 8 }}>
          All previously generated trend analyses
        </p>
      </div>

      {reports.length === 0 ? (
        <div style={{
          background: 'white', border: '1px dashed var(--border)',
          borderRadius: 12, padding: 60, textAlign: 'center'
        }}>
          <div style={{ fontSize: 48, marginBottom: 16 }}>📭</div>
          <p style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontStyle: 'italic', color: 'var(--charcoal)' }}>
            No reports yet
          </p>
          <p style={{ fontSize: 13, color: '#aaa', marginTop: 8 }}>
            Run your first trend analysis to see it appear here.
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 24, alignItems: 'start' }}>
          {/* Report list */}
          <div style={{ position: 'sticky', top: 100 }}>
            <div style={{
              background: 'white', border: '1px solid var(--border)',
              borderRadius: 12, overflow: 'hidden'
            }}>
              <div style={{
                padding: '14px 20px', borderBottom: '1px solid var(--border)',
                fontSize: 11, fontWeight: 600, letterSpacing: '0.1em',
                textTransform: 'uppercase', color: 'var(--charcoal)'
              }}>
                {reports.length} Reports
              </div>
              {reports.map((r, i) => (
                <button key={i} onClick={() => loadReport(r.filename)} style={{
                  width: '100%', padding: '14px 20px', textAlign: 'left',
                  borderBottom: i < reports.length - 1 ? '1px solid var(--mist)' : 'none',
                  background: selected === r.filename ? 'var(--mist)' : 'white',
                  borderLeft: selected === r.filename ? '3px solid var(--ember)' : '3px solid transparent',
                  transition: 'all 0.2s'
                }}>
                  <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--ink)', marginBottom: 2 }}>
                    📍 {r.location}
                  </div>
                  <div style={{ fontSize: 11, color: '#aaa', fontFamily: 'var(--font-mono)' }}>
                    {r.week} · {r.generated_at?.slice(0, 10)}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Report detail */}
          <div>
            {!selected && (
              <div style={{
                background: 'white', border: '1px dashed var(--border)',
                borderRadius: 12, padding: 60, textAlign: 'center'
              }}>
                <p style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontStyle: 'italic', color: '#aaa' }}>
                  Select a report to view
                </p>
              </div>
            )}

            {selected && !report && (
              <div style={{ textAlign: 'center', padding: 60, color: '#aaa' }}>
                <div style={{ fontSize: 32, animation: 'pulse 1.5s infinite' }}>📊</div>
                <p style={{ marginTop: 12 }}>Loading report...</p>
              </div>
            )}

            {report && (
              <div style={{ display: 'grid', gap: 32, animation: 'fadeUp 0.4s ease' }}>
                <div style={{
                  background: 'var(--ink)', color: 'white', borderRadius: 12, padding: 24
                }}>
                  <p style={{ fontSize: 11, color: 'var(--gold)', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: 6 }}>
                    {report.report_metadata?.week}
                  </p>
                  <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 28, fontWeight: 900 }}>
                    {report.report_metadata?.title}
                  </h2>
                  <p style={{ fontSize: 12, color: '#888', marginTop: 6, fontFamily: 'var(--font-mono)' }}>
                    Generated: {report.report_metadata?.generated_at?.replace('T', ' ').slice(0, 16)}
                    · Weekend: {report.report_metadata?.weekend_date}
                  </p>
                </div>
                <TrendPanel trends={report.trends} />
                <DishCards
                  recommendations={report.recommendations}
                  actionItems={report.action_items}
                  insights={report.market_insights}
                />
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
