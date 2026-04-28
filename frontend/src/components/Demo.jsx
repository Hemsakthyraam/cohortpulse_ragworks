import { useState } from 'react'
import axios from 'axios'
import './Demo.css'

function Demo() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [formData, setFormData] = useState({
    studentId: 'student_demo',
    content: `def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)`,
    submissionType: 'code'
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setResult(null)

    try {
      const response = await axios.post('/api/run-agent', {
        goal: 'Evaluate this submission and provide guidance',
        data: {
          student_id: formData.studentId,
          content: formData.content,
          submission_type: formData.submissionType
        }
      })

      setResult(response.data.result)
    } catch (error) {
      setResult({
        error: true,
        message: error.response?.data?.detail || 'Failed to connect to API. Make sure the backend is running on port 8000.'
      })
    } finally {
      setLoading(false)
    }
  }

  const examples = [
    {
      name: 'Python Code',
      content: `def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)`,
      type: 'code'
    },
    {
      name: 'Simple Function',
      content: `def add(a, b):
    return a + b`,
      type: 'code'
    },
    {
      name: 'Essay',
      content: 'Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed.',
      type: 'text'
    }
  ]

  return (
    <section className="demo">
      <div className="container">
        <div className="section-header">
          <h2 className="section-title">
            Try <span className="gradient-text">Live Demo</span>
          </h2>
          <p className="section-description">
            Submit code or text and see how our AI evaluates and provides personalized feedback
          </p>
        </div>

        <div className="demo-grid">
          <div className="demo-form card">
            <h3 className="form-title">Submit Your Work</h3>
            
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Student ID</label>
                <input
                  type="text"
                  value={formData.studentId}
                  onChange={(e) => setFormData({ ...formData, studentId: e.target.value })}
                  placeholder="student_demo"
                  required
                />
              </div>

              <div className="form-group">
                <label>Submission Type</label>
                <select
                  value={formData.submissionType}
                  onChange={(e) => setFormData({ ...formData, submissionType: e.target.value })}
                >
                  <option value="code">Code</option>
                  <option value="text">Text</option>
                </select>
              </div>

              <div className="form-group">
                <label>Content</label>
                <textarea
                  value={formData.content}
                  onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                  placeholder="Enter your code or text here..."
                  rows="10"
                  required
                />
              </div>

              <div className="form-examples">
                <span>Quick examples:</span>
                {examples.map((example, index) => (
                  <button
                    key={index}
                    type="button"
                    className="example-btn"
                    onClick={() => setFormData({
                      ...formData,
                      content: example.content,
                      submissionType: example.type
                    })}
                  >
                    {example.name}
                  </button>
                ))}
              </div>

              <button type="submit" className="btn btn-primary btn-large" disabled={loading} style={{ width: '100%' }}>
                {loading ? (
                  <>
                    <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                    Evaluating...
                  </>
                ) : (
                  <>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                      <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.7088 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                      <path d="M22 4L12 14.01L9 11.01" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                    Evaluate Submission
                  </>
                )}
              </button>
            </form>
          </div>

          <div className="demo-result card">
            <h3 className="form-title">AI Response</h3>
            
            {!result && !loading && (
              <div className="result-placeholder">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
                  <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="var(--gray)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M12 16V12" stroke="var(--gray)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M12 8H12.01" stroke="var(--gray)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
                <p>Submit your work to see AI evaluation and feedback</p>
              </div>
            )}

            {loading && (
              <div className="result-loading">
                <div className="spinner"></div>
                <p>AI is analyzing your submission...</p>
              </div>
            )}

            {result && !result.error && (
              <div className="result-content fade-in">
                {result.score !== undefined && (
                  <div className="result-score">
                    <div className="score-badge gradient-bg">{result.score}</div>
                    <div>
                      <div className="score-label">Score</div>
                      {result.performance_level && (
                        <div className={`badge ${
                          result.performance_level === 'High Performer' ? 'badge-success' :
                          result.performance_level === 'At Risk' ? 'badge-danger' :
                          'badge-warning'
                        }`}>
                          {result.performance_level}
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {result.feedback && (
                  <div className="result-section">
                    <h4>📝 Feedback</h4>
                    <p>{result.feedback}</p>
                  </div>
                )}

                {result.message && (
                  <div className="result-section highlight">
                    <h4>💬 Message</h4>
                    <p>{result.message}</p>
                  </div>
                )}

                {result.learning_plan && result.learning_plan.length > 0 && (
                  <div className="result-section">
                    <h4>📚 Learning Plan</h4>
                    <ul>
                      {result.learning_plan.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.trace && result.trace.length > 0 && (
                  <div className="result-section">
                    <h4>🔍 Execution Trace</h4>
                    <div className="trace-list">
                      {result.trace.map((step, index) => (
                        <div key={index} className="trace-item">
                          <span className="trace-step">{step.step}</span>
                          <span className="trace-tool">{step.tool}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {result && result.error && (
              <div className="result-error fade-in">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
                  <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="var(--danger)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M15 9L9 15" stroke="var(--danger)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M9 9L15 15" stroke="var(--danger)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
                <h4>Connection Error</h4>
                <p>{result.message}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}

export default Demo
