import { useState } from 'react'
import './App.css'

function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  async function askQuestion() {
    const response = await fetch('http://127.0.0.1:8000/ask', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        question: question,
      }),
    })

    const data = await response.json()
    setAnswer(data.answer)

    console.log(data)
  }
  return (
    < div className="app" >
      <div className="brand">
        <div className="brand-icon">⚡</div>
        <h1>StudyMate</h1>
      </div>
      <div className="welcome">
        <p className="greeting">YOUR PERSONAL AI STUDY COMPANION ✨</p>

        <h2>Hey, future engineer!</h2>

      </div>
      <div className="question-box">
        <input
          type="text"
          placeholder="Ask anything about electrical engineering..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />

        <button onClick={askQuestion}>Ask StudyMate</button>
      </div>

      {
        answer && (
          <div className="answer-box">

            <p>{answer}</p>
          </div>
        )
      }
    </div >
  )
}

export default App