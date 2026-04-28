import './Hero.css'

function Hero({ setActiveSection }) {
  return (
    <section className="hero">
      <div className="container">
        <div className="hero-content fade-in">
          <div className="hero-badge">
            <span className="badge badge-primary">🚀 AI-Powered Education</span>
          </div>
          
          <h1 className="hero-title">
            Intelligent Student Support
            <br />
            <span className="gradient-text">Powered by AI</span>
          </h1>
          
          <p className="hero-description">
            CohortPulse AI automatically evaluates submissions, monitors engagement, 
            and provides personalized guidance to prevent student dropouts at scale.
          </p>
          
          <div className="hero-stats">
            <div className="stat-item">
              <div className="stat-value gradient-text">100%</div>
              <div className="stat-label">Automated</div>
            </div>
            <div className="stat-item">
              <div className="stat-value gradient-text">8</div>
              <div className="stat-label">AI Agents</div>
            </div>
            <div className="stat-item">
              <div className="stat-value gradient-text">24/7</div>
              <div className="stat-label">Monitoring</div>
            </div>
          </div>
          
          <div className="hero-actions">
            <button 
              className="btn btn-primary btn-large"
              onClick={() => setActiveSection('demo')}
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                <path d="M5 12H19M19 12L12 5M19 12L12 19" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              Try Live Demo
            </button>
            <a 
              href="https://github.com" 
              target="_blank" 
              rel="noopener noreferrer"
              className="btn btn-secondary btn-large"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
              </svg>
              View on GitHub
            </a>
          </div>
        </div>
        
        <div className="hero-visual">
          <div className="floating-card card">
            <div className="card-header">
              <div className="card-icon gradient-bg">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <path d="M9 11L12 14L22 4" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M21 12V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H16" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              </div>
              <div>
                <div className="card-title">Submission Evaluated</div>
                <div className="card-subtitle">Python Assignment</div>
              </div>
            </div>
            <div className="card-content">
              <div className="score-display">
                <div className="score-circle">
                  <svg className="score-ring" viewBox="0 0 100 100">
                    <circle cx="50" cy="50" r="45" fill="none" stroke="var(--border)" strokeWidth="8"/>
                    <circle cx="50" cy="50" r="45" fill="none" stroke="url(#gradient)" strokeWidth="8" strokeDasharray="283" strokeDashoffset="70" strokeLinecap="round" transform="rotate(-90 50 50)"/>
                    <defs>
                      <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stopColor="var(--primary)" />
                        <stop offset="100%" stopColor="var(--secondary)" />
                      </linearGradient>
                    </defs>
                  </svg>
                  <div className="score-value">75</div>
                </div>
                <div className="score-label">Score</div>
              </div>
              <div className="feedback-preview">
                <p>✨ Good recursive approach! Consider adding memoization for better performance.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}

export default Hero
