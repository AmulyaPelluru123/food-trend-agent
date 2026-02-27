import React from 'react'
import AnalysisForm from '../components/AnalysisForm.jsx'
import ProgressBar from '../components/ProgressBar.jsx'
import TrendPanel from '../components/TrendPanel.jsx'
import DishCards from '../components/DishCards.jsx'
import { useAnalysis } from '../hooks/useAnalysis.js'

export default function HomePage() {
  const { status, progress, message, report, error, run, reset } = useAnalysis()
  const isRunning = status === 'running'
  const isDone = status === 'done'
  const isError = status === 'error'

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '40px 24px' }}>
      {/* Hero */}
      <div style={{ marginBottom: 40, animation: 'fadeUp 0.5s ease' }}>
        <p style={{
          fontSize: 11, letterSpacing: '0.16em', textTransform: 'uppercase',
          color: 'var(--ember)', fontWeight: 600, marginBottom: 10
        }}>AI-Powered · Real-Time · Hyper-Local</p>
        <h1 style={{
          fontFamily: 'var(--font-display)', fontSize: 'clamp(36px, 6vw, 64px)',
          fontWeight: 900, lineHeight: 1.05, letterSpacing: '-0.02em',
          marginBottom: 16
        }}>
          What's trending<br />
          <em style={{ color: 'var(--ember)' }}>in your city</em> this weekend?
        </h1>
        <p style={{
          fontSize: 16, color: 'var(--charcoal)', maxWidth: 560, lineHeight: 1.7
        }}>
          We scan local social media, identify trending ingredients and viral dishes,
          then generate AI-powered weekend specials for your restaurant.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '380px 1fr', gap: 32, alignItems: 'start' }}>
        {/* Left sidebar */}
        <div style={{ position: 'sticky', top: 100 }}>
          <div style={{
            background: 'white', border: '1px solid var(--border)',
            borderRadius: 12, padding: 24, marginBottom: 16
          }}>
            <h2 style={{
              fontFamily: 'var(--font-display)', fontSize: 18, fontStyle: 'italic',
              marginBottom: 20, display: 'flex', alignItems: 'center', gap: 8
            }}>
              🍽️ New Analysis
            </h2>
            <AnalysisForm onSubmit={run} disabled={isRunning} />
          </div>

          {/* Status card */}
          {(isRunning || isError) && (
            <div>
              <ProgressBar progress={progress} message={isError ? error : message} status={status} />
              {isError && (
                <button onClick={reset} style={{
                  marginTop: 12, fontSize: 13, color: 'var(--ember)',
                  fontWeight: 600, width: '100%', textAlign: 'center'
                }}>↩ Try Again</button>
              )}
            </div>
          )}

          {/* Stats strip when done */}
          {isDone && report && (
            <div style={{
              background: 'var(--sage)', color: 'white', borderRadius: 12,
              padding: 20, animation: 'fadeUp 0.4s ease'
            }}>
              <p style={{ fontSize: 11, letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: 12, opacity: 0.8 }}>
                Analysis Complete
              </p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                {[
                  { label: 'Posts Analyzed', val: report.trends?.total_posts_analyzed },
                  { label: 'Ingredients', val: report.trends?.trending_ingredients?.length },
                  { label: 'Viral Dishes', val: report.trends?.viral_dishes?.length },
                  { label: 'Recommendations', val: report.recommendations?.length },
                ].map(({ label, val }) => (
                  <div key={label}>
                    <div style={{ fontFamily: 'var(--font-display)', fontSize: 28, fontWeight: 900 }}>{val}</div>
                    <div style={{ fontSize: 11, opacity: 0.8 }}>{label}</div>
                  </div>
                ))}
              </div>
              <button onClick={reset} style={{
                marginTop: 16, fontSize: 12, color: 'rgba(255,255,255,0.7)',
                fontWeight: 500, display: 'block', width: '100%', textAlign: 'center'
              }}>↩ New Analysis</button>
            </div>
          )}
        </div>

        {/* Right main area */}
        <div>
          {!isDone && !isRunning && (
            <div style={{
              background: 'white', border: '1px dashed var(--border)',
              borderRadius: 12, padding: 60, textAlign: 'center',
              animation: 'fadeIn 0.5s ease'
            }}>
              <div style={{ fontSize: 52, marginBottom: 16 }}>🍴</div>
              <h3 style={{
                fontFamily: 'var(--font-display)', fontSize: 24, fontStyle: 'italic',
                marginBottom: 8, color: 'var(--charcoal)'
              }}>Ready to discover trends</h3>
              <p style={{ fontSize: 14, color: '#aaa', maxWidth: 320, margin: '0 auto' }}>
                Select a location and run the analysis to see trending ingredients,
                viral dishes, and AI-generated weekend special recommendations.
              </p>
              <div style={{
                marginTop: 32, display: 'flex', gap: 12, justifyContent: 'center', flexWrap: 'wrap'
              }}>
                {['🌮 Birria Tacos', '🍔 Smash Burgers', '🫒 Pistachio Cream', '🌶️ Gochujang'].map(tag => (
                  <span key={tag} style={{
                    padding: '6px 14px', background: 'var(--mist)', borderRadius: 20,
                    fontSize: 13, color: 'var(--charcoal)'
                  }}>{tag}</span>
                ))}
              </div>
            </div>
          )}

          {isRunning && (
            <div style={{
              background: 'white', border: '1px solid var(--border)',
              borderRadius: 12, padding: 60, textAlign: 'center'
            }}>
              <div style={{ fontSize: 48, animation: 'pulse 1.5s ease-in-out infinite' }}>🔍</div>
              <p style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontStyle: 'italic', marginTop: 16, color: 'var(--charcoal)' }}>
                Hunting for food trends...
              </p>
              <p style={{ fontSize: 13, color: '#aaa', marginTop: 8 }}>{message}</p>
            </div>
          )}

          {isDone && report && (
            <div style={{ display: 'grid', gap: 32 }}>
              <TrendPanel trends={report.trends} dataSources={report.data_sources} />
              <DishCards
                recommendations={report.recommendations}
                actionItems={report.action_items}
                insights={report.market_insights}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
