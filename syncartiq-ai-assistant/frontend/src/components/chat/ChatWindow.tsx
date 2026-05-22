'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import MessageBubble from './MessageBubble'
import ChatInput from './ChatInput'
import { streamChat } from '@/lib/ai-api'
import type { ChatSession, Message } from '@/types'

const QUICK_ACTIONS = [
  { icon: '🔄', label: 'What should I restock?' },
  { icon: '📦', label: 'Show my recent orders' },
  { icon: '📍', label: 'Track my order' },
  { icon: '🛒', label: 'What\'s in my cart?' },
  { icon: '🔍', label: 'Help me find a product' },
  { icon: '💳', label: 'Help me checkout' },
]

interface Props {
  session: ChatSession
  token: string
  onMessagesUpdate: (sessionId: string, messages: Message[], title?: string) => void
  injectedMessage?: string | null
  onInjectedConsumed?: () => void
}

export default function ChatWindow({ session, token, onMessagesUpdate, injectedMessage, onInjectedConsumed }: Props) {
  const [messages, setMessages] = useState<Message[]>(session.messages)
  const [input, setInput] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)

  // Sync messages when session changes
  useEffect(() => {
    setMessages(session.messages)
    setStreamingText('')
    setIsStreaming(false)
  }, [session.id])

  // Auto-scroll
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingText])

  // Consume injected prompt (from sidebar quick actions)
  useEffect(() => {
    if (injectedMessage) {
      onInjectedConsumed?.()
      sendMessage(injectedMessage)
    }
  }, [injectedMessage]) // eslint-disable-line

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || isStreaming) return

    const userMsg: Message = { role: 'user', content: text.trim(), timestamp: Date.now() }
    const updated = [...messages, userMsg]
    setMessages(updated)
    setInput('')
    setIsStreaming(true)
    setStreamingText('')

    // Title = first user message
    const title = messages.length === 0 ? text.trim().slice(0, 40) : undefined

    await streamChat(
      token,
      text.trim(),
      session.id,
      (chunk) => setStreamingText((prev) => prev + chunk),
      (full) => {
        const assistantMsg: Message = { role: 'assistant', content: full, timestamp: Date.now() }
        const final = [...updated, assistantMsg]
        setMessages(final)
        setStreamingText('')
        setIsStreaming(false)
        onMessagesUpdate(session.id, final, title)
      },
      (_err) => {
        const errMsg: Message = {
          role: 'assistant',
          content: 'Sorry, something went wrong. Please try again.',
          timestamp: Date.now(),
        }
        const final = [...updated, errMsg]
        setMessages(final)
        setStreamingText('')
        setIsStreaming(false)
        onMessagesUpdate(session.id, final, title)
      },
    )
  }, [messages, isStreaming, token, session.id, onMessagesUpdate])

  const isEmpty = messages.length === 0

  return (
    <div className="flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto bg-surface-950">
        {isEmpty ? (
          /* Welcome / empty state */
          <div className="flex flex-col items-center justify-center h-full px-6 py-12 text-center">
            <div className="w-16 h-16 rounded-2xl bg-brand-50 border border-brand-100 flex items-center justify-center mb-5">
              <svg className="w-8 h-8 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.6}
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
            </div>
            <h2 className="text-xl font-semibold text-gray-900 mb-2">How can I help you today?</h2>
            <p className="text-gray-500 text-sm max-w-sm mb-8 leading-relaxed">
              Ask me about your orders, get restocking reminders, manage your cart, or checkout — all in one place.
            </p>
            {/* Quick action grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 w-full max-w-md">
              {QUICK_ACTIONS.map((a) => (
                <button
                  key={a.label}
                  onClick={() => sendMessage(a.label)}
                  className="text-left px-4 py-3 bg-white hover:bg-surface-800 border border-surface-700 hover:border-brand-500 rounded-xl text-sm text-gray-600 hover:text-gray-900 transition-all flex items-center gap-2.5 shadow-sm"
                >
                  <span className="text-base">{a.icon}</span>
                  <span>{a.label}</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-3xl mx-auto px-4 py-6 space-y-5">
            {messages.map((m, i) => (
              <MessageBubble
                key={`${session.id}-${i}`}
                message={m}
                onAction={sendMessage}
              />
            ))}
            {isStreaming && (
              <MessageBubble
                message={{ role: 'assistant', content: streamingText, timestamp: Date.now() }}
                isStreaming
              />
            )}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      {/* Input bar */}
      <div className="flex-shrink-0 border-t border-surface-700 bg-surface-950 px-4 py-4">
        <div className="max-w-3xl mx-auto">
          <ChatInput
            value={input}
            onChange={setInput}
            onSubmit={() => sendMessage(input)}
            disabled={isStreaming}
          />
          <p className="text-center text-xs text-gray-400 mt-2">
            Powered by Google ADK · SyncArtiq AI may make mistakes — always confirm before placing orders.
          </p>
        </div>
      </div>
    </div>
  )
}
