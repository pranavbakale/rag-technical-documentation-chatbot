// import React, { useState } from 'react'
// import ChatInput from './components/ChatInput.jsx'
// import ChatMessage from './components/ChatMessage.jsx'

// const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

// export default function App() {
//   const [messages, setMessages] = useState([])
//   const [loading, setLoading] = useState(false)

//   async function sendQuestion(text) {
//     if (!text.trim()) return
//     const userMsg = { role: 'user', content: text, id: crypto.randomUUID() }
//     setMessages(prev => [...prev, userMsg])
//     setLoading(true)
//     try {
//       const res = await fetch(`${API_BASE}/ask`, {
//         method: 'POST',
//         headers: { 'Content-Type': 'application/json' },
//         body: JSON.stringify({ question: text, k: 4 })
//       })
//       if (!res.ok) {
//         const errorText = await res.text()
//         throw new Error(errorText || `HTTP ${res.status}`)
//       }
//       const data = await res.json()
//       const answerText = data.answer ?? JSON.stringify(data)
//       const cites = data.cites ?? []
//       const modelMsg = {
//         role: 'assistant',
//         content: answerText,
//         cites,
//         id: crypto.randomUUID()
//       }
//       setMessages(prev => [...prev, modelMsg])
//     } catch (e) {
//       setMessages(prev => [...prev, {
//         role: 'assistant',
//         content: `Error: ${e.message}`,
//         id: crypto.randomUUID()
//       }])
//     } finally {
//       setLoading(false)
//     }
//   }

//   return (
//     <div className="container">
//       <h1 className="text-2xl font-bold mb-4">RAG React UI</h1>
//       <div className="border rounded-2xl bg-white shadow-sm overflow-hidden">
//         <div className="h-[60vh] overflow-y-auto p-4 space-y-3">
//           {messages.map(m => (
//             <ChatMessage key={m.id} role={m.role} content={m.content} cites={m.cites} />
//           ))}
//           {loading && <div className="text-sm text-neutral-500">Thinking…</div>}
//         </div>
//         <div className="border-t p-3 bg-neutral-50">
//           <ChatInput onSend={sendQuestion} disabled={loading} />
//         </div>
//       </div>
//       <p className="mt-4 text-xs text-neutral-500">
//         Backend: {API_BASE} • Set <code>VITE_API_URL</code> in <code>frontend/.env</code> if needed.
//       </p>
//     </div>
//   )
// }








import React, { useState } from 'react'
import ChatInput from './components/ChatInput.jsx'
import ChatMessage from './components/ChatMessage.jsx'
import Uploader from './components/Uploader.jsx'
import DocsPanel from './components/DocsPanel.jsx'

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export default function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [kbRefreshKey, setKbRefreshKey] = useState(0) // bump after ingest to refresh list

  async function sendQuestion(text) {
    if (!text.trim()) return
    const userMsg = { role: 'user', content: text, id: crypto.randomUUID() }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text, k: 4 })
      })
      if (!res.ok) {
        const errorText = await res.text()
        throw new Error(errorText || `HTTP ${res.status}`)
      }
      const data = await res.json()

      const answerText =
        data.answer ?? data.output ?? data.text ??
        (typeof data === 'string' ? data : JSON.stringify(data, null, 2))

      let cites = []
      if (Array.isArray(data.cites)) cites = data.cites
      else if (Array.isArray(data.citations)) cites = data.citations
      else if (Array.isArray(data.sources)) cites = data.sources
      else if (data.citations && typeof data.citations === 'object') {
        cites = Object.entries(data.citations).map(([k, v]) => v ? `${k}: ${String(v)}` : String(k))
      } else if (data.source_ids && Array.isArray(data.source_ids)) {
        cites = data.source_ids
      }

      const modelMsg = { role: 'assistant', content: answerText, cites, id: crypto.randomUUID() }
      setMessages(prev => [...prev, modelMsg])
    } catch (e) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${e.message}`, id: crypto.randomUUID() }])
    } finally {
      setLoading(false)
    }
  }

  // When ingest finishes, bump the key to refresh DocsPanel list
  function onIngestDone() {
    setKbRefreshKey(k => k + 1)
  }

  return (
    <div className="container">
      <h1 className="text-2xl font-bold mb-3">RAG Chatbot</h1>

      <Uploader apiBase={API_BASE} onDone={onIngestDone} />
      <DocsPanel apiBase={API_BASE} refreshKey={kbRefreshKey} />

      {/* Chat card: flex column so input stays visible; shorter message area */}
      <div className="border rounded-2xl bg-white shadow-sm overflow-hidden flex flex-col"
           style={{ height: '58vh' }}>
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {messages.map(m => (
            <ChatMessage key={m.id} role={m.role} content={m.content} cites={m.cites} />
          ))}
          {loading && <div className="text-sm text-neutral-500">Thinking…</div>}
        </div>
        <div className="border-t p-3 bg-neutral-50">
          <ChatInput onSend={sendQuestion} disabled={loading} />
        </div>
      </div>
    </div>
  )
}
