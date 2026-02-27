import React, { useState, useEffect, useRef } from 'react'

const PRESETS = [
  { label: 'New York', icon: '🗽' },
  { label: 'Los Angeles', icon: '🌴' },
  { label: 'Chicago', icon: '🌬️' },
  { label: 'Austin', icon: '🎸' },
  { label: 'Miami', icon: '🌊' },
  { label: 'London', icon: '🎡' },
  { label: 'Tokyo', icon: '🗼' },
  { label: 'Hyderabad', icon: '🕌' },
]

export default function AnalysisForm({ onSubmit, disabled }) {
  const [location, setLocation] = useState('New York')
  const [advanced, setAdvanced] = useState(false)
  const [subreddits, setSubreddits] = useState('')
  const [preview, setPreview] = useState(null)
  const [loadingPreview, setLoadingPreview] = useState(false)
  const debounceRef = useRef(null)

  // Live subreddit preview — debounced 600ms after typing stops
  useEffect(() => {
    if (!location.trim()) { setPreview(null); return }
    clearTimeout(debounceRef.current)
    setLoadingPreview(true)
    debounceRef.current = setTimeout(async () => {
      try {
        const res = await fetch(`/api/resolve-subreddits?location=${encodeURIComponent(location)}`)
        const data = await res.json()
        setPreview(data)
      } catch {
        setPreview(null)
      } finally {
        setLoadingPreview(false)
      }
    }, 600)
    return () => clearTimeout(debounceRef.current)
  }, [location])

  const handleSubmit = (e) => {
    e.preventDefault()
    const subs = advanced && subreddits.trim()
      ? subreddits.split(',').map(s => s.trim()).filter(Boolean)
      : null   // null → backend auto-detects from location
    onSubmit(location, subs)
  }

  return (
    <form onSubmit={handleSubmit} style={{ width: '100%' }}>
      {/* Location label */}
      <label style={{
        display: 'block', fontSize: 11, fontWeight: 600,
        letterSpacing: '0.12em', textTransform: 'uppercase',
        color: 'var(--charcoal)', marginBottom: 10
      }}>Target Location</label>

      {/* City presets */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
        {PRESETS.map(({ label, icon }) => (
          <button key={label} type="button" onClick={() => setLocation(label)} style={{
            padding: '5px 12px', borderRadius: 20, fontSize: 12,
            border: `1.5px solid ${location === label ? 'var(--ember)' : 'var(--border)'}`,
            background: location === label ? 'var(--ember)' : 'white',
            color: location === label ? 'white' : 'var(--charcoal)',
            fontWeight: 500, transition: 'all 0.18s',
            cursor: 'pointer'
          }}>{icon} {label}</button>
        ))}
      </div>

      {/* Free-type input */}
      <input
        type="text"
        value={location}
        onChange={e => setLocation(e.target.value)}
        placeholder="Or type any city, e.g. Nashville, Seoul..."
        style={{
          width: '100%', padding: '11px 14px', borderRadius: 8,
          border: '1.5px solid var(--border)', background: 'white',
          fontSize: 14, color: 'var(--ink)', outline: 'none',
          transition: 'border 0.2s', marginBottom: 12
        }}
        onFocus={e => e.target.style.borderColor = 'var(--ember)'}
        onBlur={e => e.target.style.borderColor = 'var(--border)'}
      />

      {/* Live subreddit preview */}
      <SubredditPreview preview={preview} loading={loadingPreview} location={location} />

      {/* Advanced override */}
      <button type="button" onClick={() => setAdvanced(!advanced)} style={{
        fontSize: 12, color: 'var(--gold)', fontWeight: 600,
        letterSpacing: '0.04em', marginTop: 12,
        display: 'flex', alignItems: 'center', gap: 4
      }}>
        {advanced ? '▼' : '▶'} Override subreddits manually
      </button>

      {advanced && (
        <div style={{ marginTop: 10 }}>
          <input
            type="text"
            value={subreddits}
            onChange={e => setSubreddits(e.target.value)}
            placeholder="food, FoodPorn, Cooking, nyc"
            style={{
              width: '100%', padding: '10px 14px', borderRadius: 8,
              border: '1.5px solid var(--border)', background: 'white',
              fontSize: 13, color: 'var(--ink)', outline: 'none'
            }}
          />
          <p style={{ fontSize: 11, color: '#999', marginTop: 5 }}>
            Comma-separated. Leave empty to use auto-detected list above.
          </p>
        </div>
      )}

      <button
        type="submit"
        disabled={disabled || !location}
        style={{
          marginTop: 20, width: '100%', padding: '13px',
          background: disabled ? '#ccc' : 'var(--ink)',
          color: 'white', borderRadius: 8, fontSize: 13, fontWeight: 600,
          letterSpacing: '0.06em', textTransform: 'uppercase',
          transition: 'all 0.2s', cursor: disabled ? 'not-allowed' : 'pointer',
          display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8
        }}
      >
        {disabled
          ? <><Spinner /> Analyzing...</>
          : `🔍 Analyze ${location || 'Location'}`
        }
      </button>
    </form>
  )
}

function SubredditPreview({ preview, loading, location }) {
  if (!location) return null

  return (
    <div style={{
      background: 'var(--mist)', borderRadius: 8, padding: '12px 14px',
      marginBottom: 4, minHeight: 56,
      border: '1px solid var(--border)'
    }}>
      <p style={{
        fontSize: 10, fontWeight: 700, letterSpacing: '0.1em',
        textTransform: 'uppercase', color: 'var(--charcoal)', marginBottom: 8
      }}>
        📡 Subreddits that will be scraped
      </p>

      {loading && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: '#aaa', fontSize: 12 }}>
          <Spinner size={10} /> Detecting local subreddits...
        </div>
      )}

      {!loading && preview && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
          {/* City-local subreddits */}
          {preview.city_subreddits?.length > 0 && (
            <div>
              <span style={{ fontSize: 10, color: 'var(--ember)', fontWeight: 600 }}>📍 LOCAL</span>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, marginTop: 4 }}>
                {preview.city_subreddits.map(s => (
                  <SubTag key={s} name={s} local />
                ))}
              </div>
            </div>
          )}

          {preview.city_subreddits?.length === 0 && (
            <p style={{ fontSize: 11, color: '#f0a500' }}>
              ⚠️ No dedicated subreddit found for <b>{location}</b>. Using global food communities only.
            </p>
          )}

          {/* Global subreddits (collapsed) */}
          <div>
            <span style={{ fontSize: 10, color: '#888', fontWeight: 600 }}>🌐 GLOBAL</span>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, marginTop: 4 }}>
              {preview.global_subreddits?.slice(0, 4).map(s => (
                <SubTag key={s} name={s} />
              ))}
              {preview.global_subreddits?.length > 4 && (
                <span style={{ fontSize: 10, color: '#aaa', padding: '2px 6px' }}>
                  +{preview.global_subreddits.length - 4} more
                </span>
              )}
            </div>
          </div>
        </div>
      )}

      {!loading && !preview && (
        <p style={{ fontSize: 11, color: '#aaa' }}>Type a location to see which subreddits will be scraped.</p>
      )}
    </div>
  )
}

function SubTag({ name, local }) {
  return (
    <span style={{
      fontSize: 10, padding: '2px 8px', borderRadius: 10, fontWeight: 600,
      background: local ? '#ffeee9' : '#f0f0f0',
      color: local ? 'var(--ember)' : '#888',
      border: `1px solid ${local ? '#ffc5b0' : '#ddd'}`
    }}>r/{name}</span>
  )
}

function Spinner({ size = 12 }) {
  return (
    <span style={{
      display: 'inline-block', width: size, height: size,
      border: `2px solid #ddd`, borderTopColor: 'var(--ember)',
      borderRadius: '50%', animation: 'spin 0.8s linear infinite'
    }} />
  )
}
