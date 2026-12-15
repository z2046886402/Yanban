import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from '/vite.svg'
import './App.css'

function App() {
  const [count, setCount] = useState(0)
  const [message, setMessage] = useState('')
  const [answer, setAnswer] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [requestError, setRequestError] = useState('')
  async function checkBackend() {
    const response = await fetch('/api/health')
    const data = await response.json()
    console.log(data)
  }

 async function sendMessage() {
  setIsSending(true)
  setRequestError('')

  try {
    const response = await fetch('/api/ai_search/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    })

    if (!response.ok) {
      throw new Error(`问答请求失败（HTTP ${response.status}）`)
    }

    const data = await response.json()
    setAnswer(data.answer)
  } catch (error) {
    console.error(error)
    setRequestError('暂时无法获取回答，请稍后重试。')
  } finally {
    setIsSending(false)
  }
}

  

  return (
    <>
      <div>
        <a href="https://vite.dev" target="_blank">
          <img src={viteLogo} className="logo" alt="Vite logo" />
        </a>
        <a href="https://react.dev" target="_blank">
          <img src={reactLogo} className="logo react" alt="React logo" />
        </a>
      </div>
      <h1>Yanban</h1>

      <label>
        请输入问题
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
        />
      </label>
      <button onClick={sendMessage} disabled={isSending}>
        {isSending ? '正在生成…' : '发送'}
      </button>
      {requestError && <p role="alert">{requestError}</p>}
      {answer && <p>回答：{answer}</p>}
      <button onClick={checkBackend}>检查后端</button>
      <div className="card">
        <button onClick={() => setCount((count) => count + 1)}>
          count is {count}
        </button>
        <p>
          Edit <code>src/App.tsx</code> and save to test HMR
        </p>
      </div>
      <p className="read-the-docs">
        Click on the Vite and React logos to learn more
      </p>
    </>
  )
}

export default App
