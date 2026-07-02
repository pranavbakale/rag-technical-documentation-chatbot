// import React, { useEffect, useState } from 'react'

// export default function DocsPanel({ apiBase }) {
//   const [docs, setDocs] = useState([])
//   const [busy, setBusy] = useState(false)
//   const [error, setError] = useState('')

//   async function refresh() {
//     try {
//       const res = await fetch(`${apiBase}/knowledgebase`)
//       const data = await res.json()
//       setDocs(data.docs || [])
//     } catch (e) {
//       setError(`Failed to load docs: ${e.message}`)
//     }
//   }

//   useEffect(() => {
//     refresh()
//   }, [])

//   async function remove(idx) {
//     setBusy(true)
//     setError('')
//     try {
//       const res = await fetch(`${apiBase}/knowledgebase/${idx}`, { method: 'DELETE' })
//       if (!res.ok) {
//         const t = await res.text()
//         throw new Error(t || `HTTP ${res.status}`)
//       }
//       await refresh()
//     } catch (e) {
//       setError(`Delete failed: ${e.message}`)
//     } finally {
//       setBusy(false)
//     }
//   }

//   async function clearAll() {
//     if (!confirm('Clear ALL documents?')) return
//     setBusy(true)
//     setError('')
//     try {
//       const res = await fetch(`${apiBase}/docs/clear`, { method: 'POST' })
//       if (!res.ok) {
//         const t = await res.text()
//         throw new Error(t || `HTTP ${res.status}`)
//       }
//       await refresh()
//     } catch (e) {
//       setError(`Clear failed: ${e.message}`)
//     } finally {
//       setBusy(false)
//     }
//   }

//   return (
//     <div className="rounded-2xl border bg-white p-3 mb-4">
//       <div className="flex items-center justify-between mb-2">
//         <h2 className="text-sm font-semibold">Knowledge Base</h2>
//         <button
//           onClick={clearAll}
//           disabled={busy || docs.length === 0}
//           className="px-3 py-1 rounded-lg bg-red-600 text-white text-xs disabled:opacity-50"
//         >
//           Clear all
//         </button>
//       </div>
//       {error && <div className="text-xs text-red-600 mb-2">{error}</div>}
//       {docs.length === 0 ? (
//         <div className="text-xs text-neutral-500">No documents yet.</div>
//       ) : (
//         <ul className="space-y-2">
//           {docs.map(d => (
//             <li key={d.id} className="flex items-center justify-between text-xs">
//               <div className="mr-2 overflow-hidden">
//                 <div className="font-medium truncate max-w-[220px]">{d.title}</div>
//                 <div className="text-neutral-500 truncate max-w-[220px]">{d.source}</div>
//               </div>
//               <div className="flex items-center gap-3">
//                 <span className="text-neutral-500">{d.chars} ch</span>
//                 <button
//                   onClick={() => remove(d.id)}
//                   disabled={busy}
//                   className="px-2 py-1 rounded-lg bg-neutral-800 text-white"
//                 >
//                   Remove
//                 </button>
//               </div>
//             </li>
//           ))}
//         </ul>
//       )}
//       <div className="mt-2 text-[11px] text-neutral-500">Remove individual docs or clear everything.</div>
//     </div>
//   )
// }












import React, { useEffect, useState } from 'react'

export default function DocsPanel({ apiBase, refreshKey = 0 }) {
  const [docs, setDocs] = useState([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function refresh() {
    try {
      const res = await fetch(`${apiBase}/knowledgebase`)
      const data = await res.json()
      setDocs(Array.isArray(data.docs) ? data.docs : [])
      setError('')
    } catch (e) {
      setError(`Failed to load docs: ${e.message}`)
    }
  }

  useEffect(() => {
    refresh()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshKey]) // refetch whenever ingest completes

  async function remove(idx) {
    setBusy(true)
    setError('')
    try {
      const res = await fetch(`${apiBase}/knowledgebase/${idx}`, { method: 'DELETE' })
      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `HTTP ${res.status}`)
      }
      await refresh()
    } catch (e) {
      setError(`Delete failed: ${e.message}`)
    } finally {
      setBusy(false)
    }
  }

  async function clearAll() {
    if (!confirm('Clear ALL documents?')) return
    setBusy(true)
    setError('')
    try {
      const res = await fetch(`${apiBase}/docs/clear`, { method: 'POST' })
      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `HTTP ${res.status}`)
      }
      await refresh()
    } catch (e) {
      setError(`Clear failed: ${e.message}`)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="rounded-2xl border bg-white p-3 mb-4">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-sm font-semibold">Knowledge Base</h2>
        <button
          onClick={clearAll}
          disabled={busy || docs.length === 0}
          className="px-3 py-1 rounded-lg bg-red-600 text-white text-xs disabled:opacity-50"
        >
          Clear all
        </button>
      </div>
      {error && <div className="text-xs text-red-600 mb-2">{error}</div>}
      {docs.length === 0 ? (
        <div className="text-xs text-neutral-500">No documents yet.</div>
      ) : (
        <ul className="space-y-2">
          {docs.map(d => (
            <li key={d.id} className="flex items-center justify-between text-xs">
              <div className="mr-2 overflow-hidden">
                <div className="font-medium truncate max-w-[220px]">{d.title}</div>
                <div className="text-neutral-500 truncate max-w-[220px]">{d.source}</div>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-neutral-500">{d.chars} ch</span>
                <button
                  onClick={() => remove(d.id)}
                  disabled={busy}
                  className="px-2 py-1 rounded-lg bg-neutral-800 text-white"
                >
                  Remove
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
      <div className="mt-2 text-[11px] text-neutral-500">Remove individual docs or clear everything.</div>
    </div>
  )
}
