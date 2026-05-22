'use client'

import { useEffect, useState } from 'react'
import { usePathname } from 'next/navigation'
import ChatbotDrawer from './ChatbotDrawer'

export default function ChatbotIcon() {
  const pathname = usePathname()
  const [isOpen, setIsOpen] = useState(false)
  const [initialPrompt, setInitialPrompt] = useState<string | undefined>()

  useEffect(() => {
    const handler = (e: Event) => {
      const prompt = (e as CustomEvent<{ prompt: string }>).detail?.prompt
      setInitialPrompt(prompt || undefined)
      setIsOpen(true)
    }
    window.addEventListener('syncartiq:open-chat', handler)
    return () => window.removeEventListener('syncartiq:open-chat', handler)
  }, [])

  if (pathname.startsWith('/admin')) return null

  return (
    <>
      <ChatbotDrawer
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        initialPrompt={initialPrompt}
        onPromptConsumed={() => setInitialPrompt(undefined)}
      />
      <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end gap-2">
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="group relative w-14 h-14 bg-emerald-600 hover:bg-emerald-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center"
          aria-label="Open chat assistant"
        >
          {isOpen ? (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          ) : (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          )}
          {/* Pulse ring — only when closed */}
          {!isOpen && (
            <span className="absolute w-full h-full rounded-full bg-emerald-400 opacity-30 animate-ping" />
          )}
        </button>
      </div>
    </>
  )
}
