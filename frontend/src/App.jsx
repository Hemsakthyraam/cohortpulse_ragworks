import { useState } from 'react'
import './App.css'
import Header from './components/Header'
import Hero from './components/Hero'
import Features from './components/Features'
import Demo from './components/Demo'
import Stats from './components/Stats'
import Footer from './components/Footer'

function App() {
  const [activeSection, setActiveSection] = useState('home')

  return (
    <div className="app">
      <Header activeSection={activeSection} setActiveSection={setActiveSection} />
      
      <main>
        {activeSection === 'home' && (
          <>
            <Hero setActiveSection={setActiveSection} />
            <Features />
            <Stats />
          </>
        )}
        
        {activeSection === 'demo' && <Demo />}
      </main>
      
      <Footer />
    </div>
  )
}

export default App
