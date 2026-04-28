import './Footer.css'

function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-content">
          <div className="footer-brand">
            <div className="logo">
              <div className="logo-icon gradient-bg">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                  <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M2 17L12 22L22 17" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M2 12L12 17L22 12" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              </div>
              <span className="logo-text">
                <span className="gradient-text">CohortPulse</span> AI
              </span>
            </div>
            <p className="footer-description">
              Intelligent student support system powered by advanced AI
            </p>
          </div>
          
          <div className="footer-links">
            <div className="footer-column">
              <h4>Product</h4>
              <a href="#features">Features</a>
              <a href="#demo">Demo</a>
              <a href="#docs">Documentation</a>
            </div>
            
            <div className="footer-column">
              <h4>Technology</h4>
              <a href="#mcp">MCP Protocol</a>
              <a href="#rag">RAG System</a>
              <a href="#agents">AI Agents</a>
            </div>
            
            <div className="footer-column">
              <h4>Resources</h4>
              <a href="https://github.com" target="_blank" rel="noopener noreferrer">GitHub</a>
              <a href="#api">API Docs</a>
              <a href="#tests">Tests</a>
            </div>
          </div>
        </div>
        
        <div className="footer-bottom">
          <p>&copy; 2024 CohortPulse AI. Educational Project.</p>
          <div className="footer-badges">
            <span className="badge badge-success">19 Tests Passing</span>
            <span className="badge badge-primary">MCP Integrated</span>
          </div>
        </div>
      </div>
    </footer>
  )
}

export default Footer
