// import React from 'react'
// import { marked } from 'marked'

// export default function ChatMessage({ role, content, cites = [] }) {
//   const isUser = role === 'user'
//   return (
//     <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
//       <div className={`max-w-[85%] whitespace-pre-wrap rounded-2xl p-3 ${isUser ? 'bg-black text-white' : 'bg-neutral-100'}`}>
//         {!isUser ? (
//           <div>
//             <div dangerouslySetInnerHTML={{ __html: marked.parse(content || '') }} />
//             {Array.isArray(cites) && cites.length > 0 && (
//               <div className="mt-2 text-xs text-neutral-500">
//                 Sources: {cites.map((c, i) => <span key={i} className="mr-2">[{c}]</span>)}
//               </div>
//             )}
//           </div>
//         ) : (
//           <span>{content}</span>
//         )}
//       </div>
//     </div>
//   )
// }










import React from 'react'
import { marked } from 'marked'

export default function ChatMessage({ role, content, cites = [] }) {
  const isUser = role === 'user'

  const normCites = Array.isArray(cites)
    ? cites.map((c) => {
        if (typeof c === 'string') return { label: c, url: null }
        if (c && typeof c === 'object') {
          // normalized shape if backend later returns objects
          return { label: c.title || c.source || JSON.stringify(c), url: c.url || c.source || null }
        }
        return { label: String(c), url: null }
      })
    : []

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[85%] whitespace-pre-wrap rounded-2xl p-3 ${isUser ? 'bg-black text-white' : 'bg-neutral-100'}`}>
        {!isUser ? (
          <div>
            <div dangerouslySetInnerHTML={{ __html: marked.parse(content || '') }} />
            {normCites.length > 0 && (
              <div className="mt-2 text-xs text-neutral-600 space-x-2">
                <span>Sources:</span>
                {normCites.map((c, i) =>
                  c.url ? (
                    <a key={i} href={c.url} target="_blank" rel="noreferrer" className="underline">
                      [{c.label}]
                    </a>
                  ) : (
                    <span key={i}>[{c.label}]</span>
                  )
                )}
              </div>
            )}
          </div>
        ) : (
          <span>{content}</span>
        )}
      </div>
    </div>
  )
}
