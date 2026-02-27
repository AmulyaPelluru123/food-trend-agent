import React, { useState } from 'react'
import Header from './components/Header.jsx'
import HomePage from './pages/HomePage.jsx'
import ReportsPage from './pages/ReportsPage.jsx'

export default function App() {
  const [page, setPage] = useState('home')

  return (
    <div style={{ minHeight: '100vh', background: 'var(--cream)' }}>
      <Header activePage={page} onNavigate={setPage} />
      <main>
        {page === 'home' && <HomePage />}
        {page === 'reports' && <ReportsPage />}
      </main>

      {/* Footer */}
      <footer style={{
        borderTop: '1px solid var(--border)', marginTop: 80,
        padding: '24px', textAlign: 'center',
        color: '#aaa', fontSize: 12, fontFamily: 'var(--font-mono)'
      }}>
        TRENDFORK · Hyper-Local Food Intelligence · Powered by Reddit + Groq AI
      </footer>
    </div>
  )
}
