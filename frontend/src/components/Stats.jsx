import './Stats.css'

function Stats() {
  const stats = [
    { value: '19/19', label: 'Tests Passing', icon: '✓' },
    { value: '100%', label: 'Test Coverage', icon: '📊' },
    { value: '6', label: 'Core Concepts', icon: '🎯' },
    { value: '8', label: 'AI Agents', icon: '🤖' }
  ]

  return (
    <section className="stats">
      <div className="container">
        <div className="stats-grid">
          {stats.map((stat, index) => (
            <div key={index} className="stat-card card fade-in" style={{ animationDelay: `${index * 0.1}s` }}>
              <div className="stat-icon">{stat.icon}</div>
              <div className="stat-value gradient-text">{stat.value}</div>
              <div className="stat-label">{stat.label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default Stats
