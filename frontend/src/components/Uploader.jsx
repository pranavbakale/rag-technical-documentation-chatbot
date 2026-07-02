// import React, { useRef, useState } from 'react'

// export default function Uploader({ apiBase, onDone }) {
//   const fileRef = useRef(null)
//   const [busy, setBusy] = useState(false)
//   const [message, setMessage] = useState('')
//   const [urlInput, setUrlInput] = useState('')

//   async function handleUpload(e) {
//     const files = e.target.files
//     if (!files || files.length === 0) return
//     await send({ files })
//     e.target.value = ''
//   }

//   async function ingestText() {
//     const t = prompt('Paste text to ingest:')
//     if (!t || !t.trim()) return
//     await send({ texts: [t.trim()] })
//   }

//   async function ingestUrl() {
//     const u = urlInput.trim()
//     if (!u) return
//     await send({ urls: [u] })
//     setUrlInput('')
//   }

//   async function send({ files, texts, urls }) {
//     setBusy(true)
//     setMessage('')
//     try {
//       const fd = new FormData()
//       if (files) {
//         for (const f of files) fd.append('files', f)
//       }
//       if (texts) {
//         for (const t of texts) fd.append('texts', t)
//       }
//       if (urls) {
//         for (const u of urls) fd.append('urls', u)
//       }
//       const res = await fetch(`${apiBase}/ingest`, { method: 'POST', body: fd })
//       const data = await res.json()
//       if (!res.ok) throw new Error(data?.message || res.statusText)
//       setMessage(`Added ${data.added} item(s).`)
//       onDone?.(data)
//     } catch (e) {
//       setMessage(`Upload failed: ${e.message}`)
//     } finally {
//       setBusy(false)
//     }
//     // optional stats ping
//     try {
//       const s = await fetch(`${apiBase}/stats`).then(r => r.json())
//       if (s?.docs !== undefined) {
//         setMessage(m => `${m} Index now has ${s.docs} doc(s).`)
//       }
//     } catch {}
//   }

//   return (
//     <div className="rounded-2xl border bg-white p-3 mb-4 space-y-2">
//       <div className="flex items-center gap-2">
//         <input
//           ref={fileRef}
//           type="file"
//           multiple
//           accept=".txt,.md,.pdf,.docx"
//           onChange={handleUpload}
//           className="block w-full text-sm text-neutral-600 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:bg-black file:text-white hover:file:opacity-90"
//         />
//         <button
//           onClick={ingestText}
//           disabled={busy}
//           className="px-3 py-2 rounded-xl bg-neutral-800 text-white text-sm disabled:opacity-50"
//         >
//           Paste text
//         </button>
//       </div>
//       <div className="flex items-center gap-2">
//         <input
//           value={urlInput}
//           onChange={e => setUrlInput(e.target.value)}
//           placeholder="https://example.com/docs/page"
//           className="flex-1 rounded-xl border p-2 text-sm"
//         />
//         <button
//           onClick={ingestUrl}
//           disabled={busy || !urlInput.trim()}
//           className="px-3 py-2 rounded-xl bg-neutral-800 text-white text-sm disabled:opacity-50"
//         >
//           Add URL
//         </button>
//       </div>
//       {message && <div className="text-xs text-neutral-600">{message}</div>}
//       <div className="text-[11px] text-neutral-500">
//         Supports .txt, .md, .pdf, .docx and http(s) URLs (basic scrape).
//       </div>
//     </div>
//   )
// }







import React, { useRef, useState } from 'react'

export default function Uploader({ apiBase, onDone }) {
  const fileRef = useRef(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [urlInput, setUrlInput] = useState('')

  async function handleUpload(e) {
    const files = e.target.files
    if (!files || files.length === 0) return
    await send({ files })
    e.target.value = ''
  }

  async function ingestText() {
    const t = prompt('Paste text to ingest:')
    if (!t || !t.trim()) return
    await send({ texts: [t.trim()] })
  }

  async function ingestUrl() {
    const u = urlInput.trim()
    if (!u) return
    await send({ urls: [u] })
    setUrlInput('')
  }

  async function send({ files, texts, urls }) {
    setBusy(true)
    setMessage('')
    try {
      const fd = new FormData()
      if (files) for (const f of files) fd.append('files', f)
      if (texts) for (const t of texts) fd.append('texts', t)
      if (urls) for (const u of urls) fd.append('urls', u)

      const res = await fetch(`${apiBase}/ingest`, { method: 'POST', body: fd })
      const data = await res.json()
      if (!res.ok) throw new Error(data?.message || res.statusText)
      setMessage(`Added ${data.added} item(s).`)
      onDone?.(data)
    } catch (e) {
      setMessage(`Upload failed: ${e.message}`)
    } finally {
      setBusy(false)
    }

    try {
      const s = await fetch(`${apiBase}/stats`).then(r => r.json())
      if (s?.docs !== undefined) setMessage(m => `${m} Index now has ${s.docs} doc(s).`)
    } catch {}
  }

  return (
    <div className="rounded-2xl border bg-white p-3 mb-4 space-y-2">
      <div className="flex items-center gap-2">
        <input
          ref={fileRef}
          type="file"
          multiple
          accept=".txt,.md,.pdf,.docx"
          onChange={handleUpload}
          className="block w-full text-sm text-neutral-600 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:bg-black file:text-white hover:file:opacity-90"
        />
        <button
          onClick={ingestText}
          disabled={busy}
          className="px-3 py-2 rounded-xl bg-neutral-800 text-white text-sm disabled:opacity-50"
        >
          Paste text
        </button>
      </div>
      <div className="flex items-center gap-2">
        <input
          value={urlInput}
          onChange={e => setUrlInput(e.target.value)}
          placeholder="https://example.com/docs/page"
          className="flex-1 rounded-xl border p-2 text-sm"
        />
        <button
          onClick={ingestUrl}
          disabled={busy || !urlInput.trim()}
          className="px-3 py-2 rounded-xl bg-neutral-800 text-white text-sm disabled:opacity-50"
        >
          Add URL
        </button>
      </div>
      {message && <div className="text-xs text-neutral-600">{message}</div>}
      <div className="text-[11px] text-neutral-500">
        Supports .txt, .md, .pdf, .docx and http(s) URLs (basic scrape).
      </div>
    </div>
  )
}
