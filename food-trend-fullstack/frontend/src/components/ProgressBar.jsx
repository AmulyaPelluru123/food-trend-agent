import React from 'react'

export default function ProgressBar({ progress, message, status }) {
  const isError = status === 'error'

  return (
    <div style={{
      background: 'white', border: '1px solid var(--border)',
      borderRadius: 12, padding: 24,
      animation: 'fadeUp 0.4s ease'
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
        <span style={{ fontSize: 13, fontWeight: 500, color: isError ? '#c0392b' : 'var(--charcoal)' }}>
          {message || 'Processing...'}
        </span>
        <span style={{
          fontFamily: 'var(--font-mono)', fontSize: 13,
          color: isError ? '#c0392b' : 'var(--ember)', fontWeight: 600
        }}>{progress}%</span>
      </div>

      <div style={{
        height: 6, background: 'var(--mist)', borderRadius: 3, overflow: 'hidden'
      }}>
        <div style={{
          height: '100%', borderRadius: 3,
          width: `${progress}%`,
          background: isError
            ? '#c0392b'
            : progress < 100
            ? 'linear-gradient(90deg, var(--ember), var(--gold))'
            : 'var(--sage)',
          transition: 'width 0.6s ease',
          backgroundSize: '200% 100%',
          animation: progress < 100 && !isError ? 'shimmer 2s infinite' : 'none'
        }} />
      </div>

      {!isError && (
        <div style={{
          display: 'flex', gap: 16, marginTop: 16,
          justifyContent: 'space-between'
        }}>
          {[
            { step: 'Scraping', done: progress >= 40 },
            { step: 'Analyzing', done: progress >= 65 },
            { step: 'AI Recs', done: progress >= 85 },
            { step: 'Report', done: progress >= 100 },
          ].map(({ step, done }) => (
            <div key={step} style={{
              display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4
            }}>
              <div style={{
                width: 28, height: 28, borderRadius: '50%',
                background: done ? 'var(--sage)' : 'var(--mist)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: 13, transition: 'background 0.4s',
                color: done ? 'white' : '#aaa'
              }}>{done ? '✓' : '○'}</div>
              <span style={{ fontSize: 10, color: done ? 'var(--sage)' : '#bbb', fontWeight: 500 }}>{step}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
