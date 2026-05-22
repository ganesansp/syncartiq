'use client'

import { useEffect, useState } from 'react'
import { useAuth } from '@/context/AuthContext'
import { getReplenishment } from '@/lib/ai-api'
import type { ChatSession, ReplenishmentItem } from '@/types'

const QUICK_PROMPTS = [
  { icon: '🔄', label: 'What should I restock?' },
  { icon: '📦', label: 'Show my recent orders' },
  { icon: '📍', label: 'Track my order' },
  { icon: '🛒', label: "What's in my cart?" },
  { icon: '🔍', label: 'Find a product for me' },
  { icon: '💳', label: 'Help me checkout' },
]


interface Props {
  sessions: ChatSession[]
  activeSessionId: string | null
  onSelectSession: (id: string) => void
  onNewChat: () => void
  onQuickPrompt: (text: string) => void
  onDeleteSession: (id: string) => void
  isMobileOpen: boolean
  onMobileClose: () => void
}

export default function Sidebar({
  sessions,
  activeSessionId,
  onSelectSession,
  onNewChat,
  onQuickPrompt,
  onDeleteSession,
  isMobileOpen,
  onMobileClose,
}: Props) {
  const { user, token, logout } = useAuth()
  const [replenishment, setReplenishment] = useState<ReplenishmentItem[]>([])
  const [repLoading, setRepLoading] = useState(false)
  const [hoveredSession, setHoveredSession] = useState<string | null>(null)

  // Fetch replenishment snapshot
  useEffect(() => {
    if (!token) return
    setRepLoading(true)
    getReplenishment(token)
      .then((items: ReplenishmentItem[]) => setReplenishment(items.slice(0, 3)))
      .catch(() => setReplenishment([]))
      .finally(() => setRepLoading(false))
  }, [token])

  const initials = user
    ? `${user.first_name?.[0] ?? ''}${user.last_name?.[0] ?? ''}`.toUpperCase()
    : '?'

  // Group sessions by date
  const today = new Date().toDateString()
  const yesterday = new Date(Date.now() - 86_400_000).toDateString()
  const todaySessions = sessions.filter((s) => new Date(s.updatedAt).toDateString() === today)
  const yesterdaySessions = sessions.filter((s) => new Date(s.updatedAt).toDateString() === yesterday)
  const olderSessions = sessions.filter(
    (s) =>
      new Date(s.updatedAt).toDateString() !== today &&
      new Date(s.updatedAt).toDateString() !== yesterday,
  )

  const SectionHeader = ({ label }: { label: string }) => (
    <p className="px-2 pt-3 pb-1 text-[10px] font-semibold tracking-widest text-gray-400 uppercase">{label}</p>
  )

  const SessionItem = ({ session }: { session: ChatSession }) => {
    const isActive = session.id === activeSessionId
    return (
      <div
        className={`group relative flex items-center gap-2 px-2 py-2 rounded-lg cursor-pointer transition-colors ${
          isActive ? 'bg-surface-800 text-gray-900' : 'text-gray-500 hover:bg-surface-800 hover:text-gray-700'
        }`}
        onClick={() => onSelectSession(session.id)}
        onMouseEnter={() => setHoveredSession(session.id)}
        onMouseLeave={() => setHoveredSession(null)}
      >
        <svg className="w-3.5 h-3.5 flex-shrink-0 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
        </svg>
        <span className="flex-1 text-xs truncate">{session.title || 'New chat'}</span>
        {hoveredSession === session.id && (
          <button
            onClick={(e) => { e.stopPropagation(); onDeleteSession(session.id) }}
            className="text-gray-400 hover:text-red-500 transition-colors p-0.5 rounded"
            aria-label="Delete chat"
          >
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        )}
      </div>
    )
  }

  const sidebarContent = (
    <div className="flex flex-col h-full bg-surface-900 border-r border-surface-700 w-64 flex-shrink-0">
      {/* ── Logo ── */}
      <div className="flex items-center gap-2.5 px-4 py-4 border-b border-surface-700">
        <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center flex-shrink-0">
          <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8}
              d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
        </div>
        <div className="min-w-0">
          <p className="text-sm font-bold text-gray-900 leading-none">SyncArtiq</p>
          <p className="text-[10px] text-brand-600 font-medium mt-0.5">AI Assistant</p>
        </div>
        {/* Mobile close */}
        <button onClick={onMobileClose} className="ml-auto text-gray-400 hover:text-gray-700 md:hidden">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      {/* ── New Chat button ── */}
      <div className="px-3 pt-3">
        <button
          onClick={onNewChat}
          className="w-full flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-600 hover:text-gray-900 bg-white hover:bg-surface-800 border border-surface-700 hover:border-brand-500 rounded-xl transition-all shadow-sm"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          New Chat
        </button>
      </div>

      {/* ── Scrollable middle ── */}
      <div className="flex-1 overflow-y-auto px-3 pb-2">

        {/* Quick Actions */}
        <SectionHeader label="Quick Actions" />
        <div className="space-y-0.5">
          {QUICK_PROMPTS.map((p) => (
            <button
              key={p.label}
              onClick={() => onQuickPrompt(p.label)}
              className="w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-xs text-gray-500 hover:text-gray-800 hover:bg-surface-800 transition-colors text-left"
            >
              <span className="text-sm">{p.icon}</span>
              <span className="truncate">{p.label}</span>
            </button>
          ))}
        </div>

        {/* Replenishment Alerts */}
        <SectionHeader label="Restock Alerts" />
        {repLoading ? (
          <div className="flex gap-1 px-2 py-2">
            <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '0ms' }} />
            <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '120ms' }} />
            <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '240ms' }} />
          </div>
        ) : replenishment.length === 0 ? (
          <p className="px-2 py-1 text-xs text-gray-400 italic">No items due for restock</p>
        ) : (
          <div className="space-y-1">
            {replenishment.map((item) => (
              <button
                key={item.product_id}
                onClick={() => onQuickPrompt(`Add ${item.product_name} to my cart`)}
                className="w-full px-2 py-2 rounded-lg hover:bg-surface-800 transition-colors text-left group"
              >
                <div className="flex items-start justify-between gap-1">
                  <p className="text-xs text-gray-700 truncate font-medium flex-1">{item.product_name}</p>
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-full flex-shrink-0 font-medium ${
                    item.status === 'overdue'
                      ? 'bg-red-100 text-red-600'
                      : 'bg-amber-100 text-amber-600'
                  }`}>
                    {item.status === 'overdue' ? `${item.urgency_score}d overdue` : 'Soon'}
                  </span>
                </div>
                <p className="text-[10px] text-gray-400 mt-0.5">₹{item.price_inr} · {item.brand_name}</p>
              </button>
            ))}
          </div>
        )}

        {/* Chat History */}
        {sessions.length > 0 && (
          <>
            {todaySessions.length > 0 && (
              <>
                <SectionHeader label="Today" />
                {todaySessions.map((s) => <SessionItem key={s.id} session={s} />)}
              </>
            )}
            {yesterdaySessions.length > 0 && (
              <>
                <SectionHeader label="Yesterday" />
                {yesterdaySessions.map((s) => <SessionItem key={s.id} session={s} />)}
              </>
            )}
            {olderSessions.length > 0 && (
              <>
                <SectionHeader label="Earlier" />
                {olderSessions.map((s) => <SessionItem key={s.id} session={s} />)}
              </>
            )}
          </>
        )}
      </div>

      {/* ── User footer ── */}
      <div className="flex-shrink-0 border-t border-surface-700 px-3 py-3">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-full bg-brand-600 flex items-center justify-center text-xs font-bold text-white flex-shrink-0">
            {initials}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-medium text-gray-800 truncate">
              {user?.first_name} {user?.last_name}
            </p>
            <p className="text-[10px] text-gray-400 truncate">{user?.email}</p>
          </div>
          <div className="flex gap-1">
            <a
              href={process.env.NEXT_PUBLIC_STOREFRONT_URL ?? 'http://localhost:3000'}
              target="_blank"
              rel="noopener noreferrer"
              title="Go to storefront"
              className="p-1.5 rounded-lg text-gray-400 hover:text-gray-700 hover:bg-surface-800 transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
              </svg>
            </a>
            <button
              onClick={logout}
              title="Sign out"
              className="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-surface-800 transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  )

  return (
    <>
      {/* Desktop */}
      <div className="hidden md:flex">{sidebarContent}</div>

      {/* Mobile overlay */}
      {isMobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div className="absolute inset-0 bg-black/30" onClick={onMobileClose} />
          <div className="relative z-10 flex">{sidebarContent}</div>
        </div>
      )}
    </>
  )
}
