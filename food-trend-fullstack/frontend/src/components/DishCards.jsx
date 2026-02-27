import React, { useState } from 'react'

const DIFFICULTY_COLOR = { Easy: '#5C7A5A', Medium: '#C9973A', Hard: '#D4440C' }
const COST_COLOR = { Low: '#5C7A5A', Medium: '#C9973A', High: '#D4440C' }

function WowMeter({ score }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
      <span style={{ fontSize: 11, fontFamily: 'var(--font-mono)', color: '#aaa' }}>WOW</span>
      <div style={{ display: 'flex', gap: 2 }}>
        {Array.from({ length: 10 }).map((_, i) => (
          <div key={i} style={{
            width: 6, height: 14, borderRadius: 2,
            background: i < score ? 'var(--ember)' : 'var(--mist)',
            transition: 'background 0.3s'
          }} />
        ))}
      </div>
      <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, fontWeight: 600, color: 'var(--ember)' }}>
        {score}/10
      </span>
    </div>
  )
}

export default function DishCards({ recommendations, actionItems, insights }) {
  const [expanded, setExpanded] = useState(null)

  if (!recommendations?.length) return null

  return (
    <div style={{ animation: 'fadeUp 0.5s ease' }}>
      <div style={{
        display: 'flex', alignItems: 'baseline', gap: 12, marginBottom: 24
      }}>
        <h2 style={{
          fontFamily: 'var(--font-display)', fontSize: 32, fontWeight: 900,
          fontStyle: 'italic', lineHeight: 1
        }}>Weekend Specials</h2>
        <span style={{ fontSize: 13, color: '#aaa' }}>{recommendations.length} AI-generated ideas</span>
      </div>

      {/* Dish cards grid */}
      <div style={{ display: 'grid', gap: 16 }}>
        {recommendations.map((rec, i) => {
          const isOpen = expanded === i
          return (
            <div key={i} style={{
              background: 'white', border: '1px solid var(--border)',
              borderRadius: 12, overflow: 'hidden',
              boxShadow: isOpen ? '0 8px 32px rgba(0,0,0,0.08)' : 'none',
              transition: 'box-shadow 0.3s',
            }}>
              {/* Card header */}
              <button
                onClick={() => setExpanded(isOpen ? null : i)}
                style={{
                  width: '100%', padding: '20px 24px',
                  display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between',
                  gap: 16, textAlign: 'left'
                }}
              >
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
                    <span style={{
                      fontFamily: 'var(--font-mono)', fontSize: 10, fontWeight: 600,
                      color: 'white', background: 'var(--ember)',
                      padding: '2px 8px', borderRadius: 4
                    }}>#{i + 1}</span>
                    <span style={{
                      fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700,
                      lineHeight: 1.2
                    }}>{rec.dish_name}</span>
                  </div>
                  <p style={{
                    fontSize: 12, color: 'var(--gold)', fontWeight: 600,
                    letterSpacing: '0.04em', display: 'flex', alignItems: 'center', gap: 6
                  }}>
                    ⚡ {rec.trending_element}
                    {rec.local_twist && (
                      <span style={{ display: 'block', fontSize: 11, color: '#5C7A5A', marginTop: 3 }}>
                        📍 {rec.local_twist}
                      </span>
                    )}
                  </p>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 6, flexShrink: 0 }}>
                  <span style={{
                    fontFamily: 'var(--font-display)', fontSize: 18, fontWeight: 700,
                    color: 'var(--sage)'
                  }}>{rec.suggested_price_range}</span>
                  <span style={{ fontSize: 18, transform: isOpen ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s' }}>
                    ↓
                  </span>
                </div>
              </button>

              {/* Expanded content */}
              {isOpen && (
                <div style={{
                  padding: '0 24px 24px', borderTop: '1px solid var(--mist)',
                  animation: 'fadeIn 0.3s ease'
                }}>
                  <p style={{
                    fontSize: 14, lineHeight: 1.7, color: 'var(--charcoal)',
                    margin: '16px 0'
                  }}>{rec.description}</p>

                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginBottom: 16 }}>
                    <WowMeter score={rec.wow_factor || 7} />
                    <div style={{
                      display: 'flex', gap: 8, flexWrap: 'wrap'
                    }}>
                      {[
                        { label: 'Difficulty', val: rec.prep_difficulty, colors: DIFFICULTY_COLOR },
                        { label: 'Food Cost', val: rec.estimated_food_cost, colors: COST_COLOR },
                      ].map(({ label, val, colors }) => (
                        <span key={label} style={{
                          fontSize: 11, fontWeight: 600, padding: '4px 10px', borderRadius: 20,
                          background: `${colors[val]}18`,
                          color: colors[val], border: `1px solid ${colors[val]}40`
                        }}>{label}: {val}</span>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Action Items */}
      {actionItems?.length > 0 && (
        <div style={{
          marginTop: 32, background: 'var(--ink)', color: 'white',
          borderRadius: 12, padding: 24, animation: 'fadeUp 0.6s ease'
        }}>
          <h3 style={{
            fontFamily: 'var(--font-display)', fontSize: 20, fontStyle: 'italic',
            marginBottom: 16, color: 'var(--gold)'
          }}>✅ This Week's Action Items</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {actionItems.map((item, i) => (
              <label key={i} style={{
                display: 'flex', alignItems: 'flex-start', gap: 10, cursor: 'pointer'
              }}>
                <input type="checkbox" style={{ marginTop: 2, accentColor: 'var(--ember)', flexShrink: 0 }} />
                <span style={{ fontSize: 13, lineHeight: 1.5, color: '#ddd' }}>{item}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      {/* Market Insights */}
      {insights?.length > 0 && (
        <div style={{ marginTop: 20, display: 'flex', flexDirection: 'column', gap: 10 }}>
          <h3 style={{
            fontFamily: 'var(--font-display)', fontSize: 20, fontStyle: 'italic', marginBottom: 4
          }}>💡 Market Insights</h3>
          {insights.map((ins, i) => (
            <div key={i} style={{
              padding: '14px 18px', background: 'white',
              border: '1px solid var(--border)', borderLeft: '4px solid var(--gold)',
              borderRadius: 8, fontSize: 13, color: 'var(--charcoal)', lineHeight: 1.6,
              animation: `fadeUp ${0.5 + i * 0.1}s ease`
            }}>{ins}</div>
          ))}
        </div>
      )}
    </div>
  )
}
