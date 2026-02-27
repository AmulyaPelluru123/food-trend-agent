import React, { useState, useEffect } from 'react'

const TICKER_ITEMS = [
  '🌶️ Gochujang is taking over kitchens worldwide',
  '🫒 Pistachio cream pastries trending in local bakeries',
  '🍔 Smash burgers dominating weekend specials',
  '🧀 Burrata still reigning supreme on appetizer menus',
  '🍜 Miso butter becoming the secret weapon of top chefs',
  '🌮 Birria tacos: from street food to fine dining',
  '🍫 Dubai chocolate with kataifi pastry going viral',
]

export default function Header({ activePage, onNavigate }) {
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <header style={{
      position: 'sticky', top: 0, zIndex: 100,
      background: scrolled ? 'rgba(250,247,242,0.96)' : 'var(--cream)',
      backdropFilter: scrolled ? 'blur(12px)' : 'none',
      borderBottom: '1px solid var(--border)',
      transition: 'all 0.3s ease'
    }}>
      {/* Ticker */}
      <div style={{
        background: 'var(--ember)', color: '#fff',
        fontSize: 11, fontWeight: 500, letterSpacing: '0.08em',
        overflow: 'hidden', height: 28, display: 'flex', alignItems: 'center'
      }}>
        <div style={{
          display: 'flex', gap: 64, whiteSpace: 'nowrap',
          animation: 'ticker 30s linear infinite'
        }}>
          {[...TICKER_ITEMS, ...TICKER_ITEMS].map((item, i) => (
            <span key={i}>{item}</span>
          ))}
        </div>
      </div>

      {/* Main nav */}
      <div style={{
        maxWidth: 1200, margin: '0 auto', padding: '0 24px',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        height: 64
      }}>
        <button onClick={() => onNavigate('home')} style={{
          display: 'flex', flexDirection: 'column', gap: 2
        }}>
          <span style={{
            fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 900,
            letterSpacing: '-0.02em', lineHeight: 1, color: 'var(--ink)'
          }}>TRENDFORK</span>
          <span style={{
            fontSize: 9, letterSpacing: '0.18em', color: 'var(--gold)',
            fontWeight: 600, textTransform: 'uppercase'
          }}>Hyper-Local Food Intelligence</span>
        </button>

        <nav style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          {[
            { id: 'home', label: 'Analyze' },
            { id: 'reports', label: 'Reports' },
          ].map(({ id, label }) => (
            <button key={id} onClick={() => onNavigate(id)} style={{
              padding: '6px 16px', borderRadius: 4, fontSize: 13, fontWeight: 500,
              letterSpacing: '0.04em',
              background: activePage === id ? 'var(--ink)' : 'transparent',
              color: activePage === id ? 'var(--cream)' : 'var(--charcoal)',
              transition: 'all 0.2s'
            }}>{label}</button>
          ))}
        </nav>
      </div>
    </header>
  )
}
