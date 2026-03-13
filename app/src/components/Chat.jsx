import { useRef, useEffect } from 'react'

function Chat({ question, history, onAnswer }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history, question])

  const progress = question
    ? Math.round(((question.step) / question.total_steps) * 100)
    : 100

  return (
    <div className="chat">
      <div className="chat-progress">
        <div className="progress-bar">
          <div className="progress-fill" style={{ width: `${progress}%` }} />
        </div>
        <span className="progress-text">
          Question {question.step + 1} of {question.total_steps}
        </span>
      </div>

      <div className="chat-messages">
        {history.map((msg, i) => (
          <div key={i} className={`message message-${msg.type}`}>
            {msg.type === 'question' && (
              <div className="message-avatar">CC</div>
            )}
            <div className="message-bubble">{msg.text}</div>
          </div>
        ))}

        <div className="message message-question">
          <div className="message-avatar">CC</div>
          <div className="message-bubble">{question.question}</div>
        </div>

        <div className="options">
          {question.options.map((opt) => (
            <button
              key={opt.value}
              className="option-chip"
              onClick={() => onAnswer(question.id, opt.value, opt.label)}
            >
              {opt.label}
            </button>
          ))}
        </div>

        <div ref={bottomRef} />
      </div>
    </div>
  )
}

export default Chat
