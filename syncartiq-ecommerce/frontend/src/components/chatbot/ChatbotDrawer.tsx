'use client'

import { useEffect, useRef, useState, useCallback } from 'react'
import { useAuth } from '@/context/AuthContext'
import { useCart } from '@/context/CartContext'
import { createAISession, streamChat, ChatMessage } from '@/lib/ai-api'
import { parseMessage } from '@/lib/message-parser'
import ProductCards from './cards/ProductCards'
import AddressCards from './cards/AddressCards'
import OrderSummaryCard from './cards/OrderSummaryCard'
import PaymentGatewayCard from './cards/PaymentGatewayCard'
import OrderHistoryCard from './cards/OrderHistoryCard'
import CartCard from './cards/CartCard'

interface ChatbotDrawerProps {
  isOpen: boolean
  onClose: () => void
  initialPrompt?: string
  onPromptConsumed?: () => void
}

// ── Suggestion chips ─────────────────────────────────────────────────────────
const SUGGESTIONS_GUEST = [
  'Help me find a product',
  'Show organic options',
  'What brands do you carry?',
  'Browse new arrivals',
]

const SUGGESTIONS_AUTH = [
  'What did I order recently?',
  'What should I restock?',
  'Show my cart',
  'Help me checkout',
  'Recommend good ghee',
  'Find me a good toothpaste',
  'What\'s trending now?',
  'Show top-rated chocolates',
]

// ── Render text with markdown links and **bold** ─────────────────────────────
function RichText({ text, light }: { text: string; light?: boolean }) {
  // Split on markdown links [label](url) and bare https:// URLs
  const parts = text.split(/(\[([^\]]+)\]\((https?:\/\/[^)]+)\)|https?:\/\/\S+)/g)
  const els: React.ReactNode[] = []
  let i = 0
  while (i < parts.length) {
    const chunk = parts[i]
    if (!chunk) { i++; continue }
    // Markdown link: [label](url)
    const mdLink = chunk.match(/^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/)
    if (mdLink) {
      els.push(
        <a key={i} href={mdLink[2]} target="_blank" rel="noopener noreferrer"
          className={`underline font-medium ${light ? 'text-emerald-100 hover:text-white' : 'text-emerald-600 hover:text-emerald-700'}`}>
          {mdLink[1]}
        </a>
      )
      i++; continue
    }
    // Bare URL
    if (/^https?:\/\//.test(chunk)) {
      els.push(
        <a key={i} href={chunk} target="_blank" rel="noopener noreferrer"
          className={`underline break-all ${light ? 'text-emerald-100 hover:text-white' : 'text-emerald-600 hover:text-emerald-700'}`}>
          {chunk}
        </a>
      )
      i++; continue
    }
    // Plain text — render **bold**
    const boldParts = chunk.split(/(\*\*[^*]+\*\*)/g)
    boldParts.forEach((bp, bi) => {
      const boldMatch = bp.match(/^\*\*([^*]+)\*\*$/)
      if (boldMatch) {
        els.push(<strong key={`${i}-${bi}`}>{boldMatch[1]}</strong>)
      } else if (bp) {
        els.push(<span key={`${i}-${bi}`}>{bp}</span>)
      }
    })
    i++
  }
  return <>{els}</>
}

// ── Individual message bubble ─────────────────────────────────────────────────
function MessageBubble({ msg, onAction }: { msg: ChatMessage; onAction?: (text: string) => void }) {
  const isUser = msg.role === 'user'

  const BotAvatar = () => (
    <div className="w-7 h-7 rounded-full bg-emerald-600 flex items-center justify-center mr-2 flex-shrink-0 mt-0.5">
      <svg className="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
      </svg>
    </div>
  )

  // Parse cards only for final assistant messages
  if (!isUser) {
    const segments = parseMessage(msg.content)
    const hasCards = segments.some((s) => s.type !== 'text')

    if (hasCards) {
      return (
        <div className="flex justify-start mb-3">
          <BotAvatar />
          <div className="flex-1 min-w-0 space-y-1.5">
            {segments.map((seg, i) => {
              if (seg.type === 'text') {
                return (
                  <div key={i} className="inline-block max-w-[90%] px-3.5 py-2.5 rounded-2xl rounded-bl-sm bg-gray-100 text-gray-800 text-sm leading-relaxed whitespace-pre-wrap">
                    <RichText text={seg.content} />
                  </div>
                )
              }
              if (seg.type === 'product-cards') {
                return <ProductCards key={i} products={seg.data} onAction={onAction ?? (() => {})} />
              }
              if (seg.type === 'address-cards') {
                return <AddressCards key={i} addresses={seg.data} onAction={onAction ?? (() => {})} />
              }
              if (seg.type === 'order-summary') {
                return <OrderSummaryCard key={i} data={seg.data} />
              }
              if (seg.type === 'payment-gateway') {
                return <PaymentGatewayCard key={i} data={seg.data} />
              }
              if (seg.type === 'order-history') {
                return <OrderHistoryCard key={i} orders={seg.data} />
              }
              if (seg.type === 'cart-view') {
                return <CartCard key={i} cart={seg.data} />
              }
              return null
            })}
          </div>
        </div>
      )
    }
  }

  // Plain text bubble (user messages and simple assistant replies)
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-3`}>
      {!isUser && <BotAvatar />}
      <div
        className={`max-w-[82%] px-3.5 py-2.5 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
          isUser
            ? 'bg-emerald-600 text-white rounded-br-sm'
            : 'bg-gray-100 text-gray-800 rounded-bl-sm'
        }`}
      >
        <RichText text={msg.content} light={isUser} />
      </div>
    </div>
  )
}

// ── Typing indicator ──────────────────────────────────────────────────────────
function TypingIndicator({ streamingText }: { streamingText: string }) {
  return (
    <div className="flex justify-start mb-3">
      <div className="w-7 h-7 rounded-full bg-emerald-600 flex items-center justify-center mr-2 flex-shrink-0 mt-0.5">
        <svg className="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
        </svg>
      </div>
      <div className="max-w-[82%] px-3.5 py-2.5 rounded-2xl rounded-bl-sm bg-gray-100 text-gray-800 text-sm leading-relaxed whitespace-pre-wrap">
        {streamingText || (
          <span className="flex gap-1 items-center py-0.5">
            <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: '0ms' }} />
            <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: '150ms' }} />
            <span className="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style={{ animationDelay: '300ms' }} />
          </span>
        )}
      </div>
    </div>
  )
}

// ── Main drawer ───────────────────────────────────────────────────────────────
export default function ChatbotDrawer({ isOpen, onClose, initialPrompt, onPromptConsumed }: ChatbotDrawerProps) {
  const { token, isAuthenticated, user } = useAuth()
  const { refreshCart } = useCart()

  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [inputValue, setInputValue] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [anonUserId, setAnonUserId] = useState<string | null>(null)
  const [sessionError, setSessionError] = useState<string | null>(null)

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  // Tracks what auth mode the current session was created in so we can detect changes
  const activeSessionMode = useRef<'auth' | 'anon' | null>(null)

  // Auto-scroll on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingText])

  // Focus input when drawer opens
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 300)
    }
  }, [isOpen])

  // Create/upgrade session when drawer opens or auth state changes while open
  useEffect(() => {
    if (!isOpen) return

    const needed: 'auth' | 'anon' = isAuthenticated && token ? 'auth' : 'anon'
    if (activeSessionMode.current === needed) return  // already have the right session

    activeSessionMode.current = needed
    setSessionId(null)
    setAnonUserId(null)
    setMessages([])
    setSessionError(null)

    const sessionToken = isAuthenticated && token ? token : null

    createAISession(sessionToken)
      .then(({ sessionId: sid, userId: uid }) => {
        setSessionId(sid)
        if (!sessionToken) setAnonUserId(uid)

        const greeting = sessionToken
          ? `Hi ${user?.first_name ?? 'there'}! 👋 I'm your SynCartIQ shopping assistant. I can help you with your order history, suggest items to restock, manage your cart, or guide you through checkout. What can I help you with?`
          : `Hi! 👋 I can help you find products and answer questions about our store. Sign in for personalized order history, recommendations, and checkout. What are you looking for?`

        setMessages([{ role: 'assistant', content: greeting, timestamp: Date.now() }])
      })
      .catch((err) => {
        setSessionError('Could not connect to AI assistant. Please try again later.')
        console.error('AI session error:', err)
      })
  }, [isOpen, isAuthenticated, token]) // eslint-disable-line react-hooks/exhaustive-deps

  // Auto-send initialPrompt once the session is ready
  useEffect(() => {
    if (!initialPrompt || !sessionId || isStreaming) return
    sendMessage(initialPrompt)
    onPromptConsumed?.()
  }, [initialPrompt, sessionId]) // eslint-disable-line react-hooks/exhaustive-deps

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || isStreaming || !sessionId) return

    const userMsg: ChatMessage = { role: 'user', content: text.trim(), timestamp: Date.now() }
    setMessages((prev) => [...prev, userMsg])
    setInputValue('')
    setIsStreaming(true)
    setStreamingText('')

    await streamChat(
      token,
      text.trim(),
      sessionId,
      anonUserId,
      (chunk) => setStreamingText((prev) => prev + chunk),
      (fullText) => {
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: fullText, timestamp: Date.now() },
        ])
        setStreamingText('')
        setIsStreaming(false)
        if (isAuthenticated) refreshCart()
      },
      (err) => {
        setMessages((prev) => [
          ...prev,
          {
            role: 'assistant',
            content: 'Sorry, something went wrong. Please try again.',
            timestamp: Date.now(),
          },
        ])
        setStreamingText('')
        setIsStreaming(false)
        console.error('Stream error:', err)
      },
    )
  }, [isStreaming, sessionId, token, anonUserId, isAuthenticated, refreshCart])

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(inputValue)
    }
  }

  const handleSuggestion = (text: string) => {
    if (!isStreaming) sendMessage(text)
  }

  const showSuggestions = messages.length <= 1 && !isStreaming
  const suggestions = isAuthenticated ? SUGGESTIONS_AUTH : SUGGESTIONS_GUEST

  return (
    <>
      {/* Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/10"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      {/* Drawer */}
      <div
        className={`fixed bottom-20 right-3 sm:bottom-24 sm:right-6 z-50 w-[calc(100vw-24px)] sm:w-[360px] flex flex-col bg-white rounded-2xl shadow-2xl border border-gray-100 overflow-hidden transition-all duration-300 ${
          isOpen
            ? 'opacity-100 translate-y-0 scale-100'
            : 'opacity-0 translate-y-4 scale-95 pointer-events-none'
        }`}
        style={{ height: 'min(520px, calc(100dvh - 100px))' }}
        role="dialog"
        aria-label="Chat assistant"
      >
        {/* ── Header ── */}
        <div className="flex items-center justify-between px-4 py-3.5 bg-emerald-600 flex-shrink-0">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center">
              <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
            </div>
            <div>
              <p className="text-white font-semibold text-sm leading-none">SynCartIQ Assistant</p>
              <p className="text-emerald-100 text-xs mt-0.5">
                {isStreaming ? 'Thinking…' : 'Online'}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-white/70 hover:text-white transition-colors p-1"
            aria-label="Close chat"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* ── Body ── */}
        {sessionError ? (
          <div className="flex-1 flex items-center justify-center px-6 text-center">
            <p className="text-sm text-red-500">{sessionError}</p>
          </div>
        ) : (
          <>
            {/* Messages */}
            <div className="flex-1 overflow-y-auto px-4 py-4 space-y-0.5">
              {messages.map((msg, i) => (
                <MessageBubble key={i} msg={msg} onAction={sendMessage} />
              ))}
              {isStreaming && <TypingIndicator streamingText={streamingText} />}
              <div ref={messagesEndRef} />
            </div>

            {/* Suggestion chips */}
            {showSuggestions && (
              <div className="px-4 pb-2 flex flex-wrap gap-1.5">
                {suggestions.map((s) => (
                  <button
                    key={s}
                    onClick={() => handleSuggestion(s)}
                    disabled={!sessionId}
                    className="text-xs bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 px-2.5 py-1 rounded-full transition-colors disabled:opacity-40"
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}

            {/* Input */}
            <div className="flex-shrink-0 border-t border-gray-100 px-3 py-2.5 flex items-end gap-2">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask me anything…"
                disabled={isStreaming || !sessionId}
                rows={1}
                className="flex-1 resize-none text-sm border border-gray-200 rounded-xl px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent placeholder-gray-400 disabled:opacity-50 max-h-24 overflow-y-auto"
                style={{ lineHeight: '1.4' }}
              />
              <button
                onClick={() => sendMessage(inputValue)}
                disabled={isStreaming || !inputValue.trim() || !sessionId}
                className="w-9 h-9 flex-shrink-0 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 disabled:cursor-not-allowed text-white rounded-xl flex items-center justify-center transition-colors"
                aria-label="Send"
              >
                <svg className="w-4 h-4 rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5}
                    d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              </button>
            </div>
          </>
        )}

        {/* ── Footer ── */}
        <div className="flex-shrink-0 px-4 py-2 bg-gray-50 border-t border-gray-100">
          <p className="text-xs text-center text-gray-400">Powered by SynCartIQ AI · Google ADK</p>
        </div>
      </div>
    </>
  )
}
