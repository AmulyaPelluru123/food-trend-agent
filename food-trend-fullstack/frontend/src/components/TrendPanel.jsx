import React from 'react'

const WOW_COLORS = ['#D4440C', '#C9973A', '#8B7355', '#5C7A5A', '#7A6A8A']
const SOURCE_COLORS = {
  reddit_praw:    '#FF4500',
  reddit_public:  '#FF6534',
  reddit_search:  '#FF8C00',
  reddit_global:  '#aaa',
  demo:           '#bbb',
}

export default function TrendPanel({ trends, dataSources }) {
  if (!trends) return null
  const ingredients  = trends.trending_ingredients || []
  const viral        = trends.viral_dishes || []
  const topPosts     = trends.top_posts || []
  const intensity    = trends.trend_intensity_score || 0
  const localPosts   = trends.local_posts || 0
  const globalPosts  = trends.global_posts || 0
  const sources      = dataSources || trends.data_sources || {}
  const cityContext  = trends.city_food_context || ''
  const localInsights= trends.local_insights || []
  const aiEnhanced   = trends.ai_enhanced || false
  const isDemo       = sources.demo > 0 && Object.keys(sources).length === 1

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Data source pill row */}
      <div style={{
        background: isDemo ? '#fff8e6' : '#f0fff0',
        border: `1px solid ${isDemo ? '#f0c060' : '#6bcf6b'}`,
        borderRadius: 10, padding: '12px 16px',
      }}>
        <div style={{ fontSize: 10, fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: isDemo ? '#b07800' : '#2a7a2a', marginBottom: 8 }}>
          {isDemo ? '🎭 Demo Data' : `✅ Live Data — ${localPosts} city-specific · ${globalPosts} global`}
          {aiEnhanced && <span style={{ marginLeft: 8, color: '#6a00ff', fontSize: 10 }}>✨ AI-Enhanced</span>}
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {Object.entries(sources).map(([src, count]) => (
            <span key={src} style={{
              fontSize: 11, padding: '3px 9px', borderRadius: 20, fontWeight: 600,
              background: 'white', border: `1.5px solid ${SOURCE_COLORS[src] || '#888'}`,
              color: SOURCE_COLORS[src] || '#888'
            }}>
              {src.replace('_', ' ')}: {count}
            </span>
          ))}
        </div>
      </div>

      {/* City Food Context — from Groq AI */}
      {cityContext && (
        <div style={{
          background: 'linear-gradient(135deg, #1a1209 0%, #2e2416 100%)',
          color: 'white', borderRadius: 12, padding: 20,
        }}>
          <div style={{ fontSize: 10, letterSpacing: '0.14em', textTransform: 'uppercase', color: '#C9973A', marginBottom: 10 }}>
            ✨ City Food Intelligence
          </div>
          <p style={{ fontSize: 14, lineHeight: 1.65, color: '#e8d5b7' }}>{cityContext}</p>
          {localInsights.length > 0 && (
            <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {localInsights.map((insight, i) => (
                <div key={i} style={{ display: 'flex', gap: 8, fontSize: 12, color: '#c9b89a' }}>
                  <span style={{ color: '#C9973A', flexShrink: 0 }}>→</span>
                  <span>{insight}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Trend Intensity */}
      <div style={{
        background: 'var(--ink)', color: 'white', borderRadius: 12, padding: 20,
      }}>
        <div style={{ fontSize: 10, letterSpacing: '0.14em', textTransform: 'uppercase', color: 'var(--gold)', marginBottom: 8 }}>
          Trend Intensity
        </div>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 8 }}>
          <span style={{ fontFamily: 'var(--font-display)', fontSize: 52, fontWeight: 900, lineHeight: 1 }}>{intensity}</span>
          <span style={{ fontSize: 18, color: '#aaa' }}>/100</span>
        </div>
        <div style={{ marginTop: 12, height: 4, background: 'rgba(255,255,255,0.1)', borderRadius: 2 }}>
          <div style={{
            height: '100%', borderRadius: 2, width: `${intensity}%`,
            background: intensity > 70 ? '#D4440C' : intensity > 40 ? '#C9973A' : '#5C7A5A',
            transition: 'width 1s ease'
          }} />
        </div>
        <p style={{ fontSize: 12, color: '#aaa', marginTop: 8 }}>
          {intensity > 70 ? '🔴 Peak trend window — act fast' : intensity > 40 ? '🟡 Strong emerging trends' : '🟢 Steady trend signals'}
        </p>
      </div>

      {/* Trending Ingredients */}
      <div style={{ background: 'white', border: '1px solid var(--border)', borderRadius: 12, padding: 20 }}>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 17, fontStyle: 'italic', marginBottom: 16, borderBottom: '1px solid var(--border)', paddingBottom: 10 }}>
          🔥 Trending Ingredients
        </h3>
        {ingredients.length === 0 ? (
          <p style={{ fontSize: 13, color: '#aaa' }}>No ingredients detected — add GROQ_API_KEY for richer city-specific analysis.</p>
        ) : ingredients.slice(0, 10).map((ing, i) => (
          <div key={ing} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10, fontWeight: 600, color: WOW_COLORS[Math.min(i, 4)], minWidth: 20 }}>
              #{i + 1}
            </span>
            <div style={{ flex: 1 }}>
              <span style={{ fontSize: 13, fontWeight: 500, textTransform: 'capitalize' }}>{ing}</span>
              <div style={{ height: 3, background: 'var(--mist)', borderRadius: 2, marginTop: 4 }}>
                <div style={{
                  height: '100%', borderRadius: 2,
                  width: `${Math.max(100 - i * 9, 15)}%`,
                  background: WOW_COLORS[Math.min(i, 4)]
                }} />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Viral Dishes */}
      <div style={{ background: 'white', border: '1px solid var(--border)', borderRadius: 12, padding: 20 }}>
        <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 17, fontStyle: 'italic', marginBottom: 14, borderBottom: '1px solid var(--border)', paddingBottom: 10 }}>
          📱 Viral Dishes
        </h3>
        {viral.length === 0 ? (
          <p style={{ fontSize: 13, color: '#aaa' }}>No dish patterns detected in posts. Add GROQ_API_KEY for AI-powered city-specific dish discovery.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {viral.slice(0, 8).map(dish => (
              <div key={dish} style={{
                display: 'flex', alignItems: 'center', gap: 8,
                padding: '8px 12px', background: 'var(--mist)', borderRadius: 6,
                fontSize: 13, fontWeight: 500, textTransform: 'capitalize'
              }}>
                <span style={{ color: 'var(--ember)' }}>↗</span> {dish}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Top Posts */}
      {topPosts.length > 0 && (
        <div style={{ background: 'white', border: '1px solid var(--border)', borderRadius: 12, padding: 20 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 17, fontStyle: 'italic', marginBottom: 14, borderBottom: '1px solid var(--border)', paddingBottom: 10 }}>
            📈 Top Posts This Week
          </h3>
          {topPosts.slice(0, 6).map((post, i) => (
            <div key={i} style={{ padding: '10px 0', borderBottom: i < topPosts.length - 1 ? '1px solid var(--mist)' : 'none' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 3 }}>
                <p style={{ fontSize: 11, color: 'var(--ember)', fontWeight: 600 }}>
                  {post.is_local ? '📍' : '🌐'} r/{post.subreddit} · ⬆️ {post.score?.toLocaleString()}
                </p>
                <span style={{
                  fontSize: 9, padding: '1px 6px', borderRadius: 10, fontWeight: 700,
                  background: post.source === 'demo' ? '#fff0d0' : '#e8f5e9',
                  color: post.source === 'demo' ? '#b07800' : '#2a7a2a',
                }}>
                  {post.source === 'demo' ? 'demo' : 'live'}
                </span>
              </div>
              {post.url && post.url.startsWith('http') ? (
                <a href={post.url} target="_blank" rel="noreferrer" style={{ fontSize: 13, color: 'var(--charcoal)', lineHeight: 1.4, textDecoration: 'none' }}>
                  {post.title?.slice(0, 80)}{post.title?.length > 80 ? '...' : ''}
                  <span style={{ color: 'var(--ember)', marginLeft: 4 }}>↗</span>
                </a>
              ) : (
                <p style={{ fontSize: 13, color: 'var(--charcoal)', lineHeight: 1.4 }}>
                  {post.title?.slice(0, 80)}{post.title?.length > 80 ? '...' : ''}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
