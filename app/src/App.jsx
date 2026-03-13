import { useState } from 'react'
import Chat from './components/Chat'
import Results from './components/Results'
import RoleDetail from './components/RoleDetail'
import './App.css'

const API = 'http://localhost:8000'

function App() {
  const [view, setView] = useState('welcome')
  const [sessionId, setSessionId] = useState(null)
  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [chatHistory, setChatHistory] = useState([])
  const [results, setResults] = useState(null)
  const [selectedRole, setSelectedRole] = useState(null)

  const startChat = async () => {
    const res = await fetch(`${API}/chat/start`)
    const data = await res.json()
    setSessionId(data.session_id)
    setCurrentQuestion(data.question)
    setChatHistory([])
    setView('chat')
  }

  const submitAnswer = async (questionId, value, label) => {
    setChatHistory(prev => [
      ...prev,
      { type: 'question', text: currentQuestion.question },
      { type: 'answer', text: label },
    ])

    const res = await fetch(`${API}/chat/answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        question_id: questionId,
        value: value,
      }),
    })
    const data = await res.json()

    if (data.is_complete) {
      const resultRes = await fetch(`${API}/chat/result/${sessionId}`)
      const resultData = await resultRes.json()
      setResults(resultData)
      setView('results')
    } else {
      setCurrentQuestion(data.question)
    }
  }

  const viewRole = async (roleId) => {
    const res = await fetch(`${API}/roles/${roleId}`)
    const data = await res.json()
    setSelectedRole(data)
  }

  const restart = () => {
    setView('welcome')
    setSessionId(null)
    setCurrentQuestion(null)
    setChatHistory([])
    setResults(null)
    setSelectedRole(null)
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1 onClick={restart} style={{ cursor: 'pointer' }}>
          Tesco Career Coach
        </h1>
        <span className="badge">MVP</span>
      </header>

      <main className="app-main">
        {view === 'welcome' && (
          <div className="welcome">
            <div className="welcome-card">
              <h2>Find your next role at Tesco</h2>
              <p>
                Answer a few quick questions and we'll suggest roles that match
                your skills, interests, and career goals.
              </p>
              <ul className="welcome-features">
                <li>6 short questions</li>
                <li>Personalised role suggestions</li>
                <li>Career path ideas</li>
                <li>Clear explanations for every suggestion</li>
              </ul>
              <button className="btn-primary" onClick={startChat}>
                Start exploring
              </button>
            </div>
          </div>
        )}

        {view === 'chat' && currentQuestion && (
          <Chat
            question={currentQuestion}
            history={chatHistory}
            onAnswer={submitAnswer}
          />
        )}

        {view === 'results' && results && (
          <Results
            results={results}
            onViewRole={viewRole}
            onRestart={restart}
          />
        )}
      </main>

      {selectedRole && (
        <RoleDetail role={selectedRole} onClose={() => setSelectedRole(null)} />
      )}
    </div>
  )
}

export default App
