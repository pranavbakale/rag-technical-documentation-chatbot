import React, { useState } from 'react'

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState('')

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  function submit() {
    const v = value.trim()
    if (v) onSend(v)
    setValue('')
  }

  return (
    <div className="flex gap-2">
      <textarea
        className="flex-1 resize-none rounded-xl border p-3 focus:outline-none focus:ring-2 focus:ring-neutral-400"
        placeholder="Ask something about your docs…"
        value={value}
        onChange={e => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        rows={2}
        disabled={disabled}
      />
      <button
        onClick={submit}
        disabled={disabled}
        className="px-4 py-2 rounded-xl bg-black text-white disabled:opacity-50"
      >
        Send
      </button>
    </div>
  )
}
