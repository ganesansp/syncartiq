'use client'

import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '@/context/AuthContext'
import { createSession } from '@/lib/ai-api'
import Sidebar from '@/components/sidebar/Sidebar'
import ChatWindow from '@/components/chat/ChatWindow'
import type { ChatSession, Message } from '@/types'

const STORAGE_KEY = 'syncartiq_ai_sessions'

function loadSessions(): ChatSession[] {
  if (typeof window === 'undefined') return []
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]')
  } catch {
    return []
  }
}

function saveSessions(sessions: ChatSession[]) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions))
}

export default function ChatPage() {
  const { token } = useAuth()
  const [sessions, setSessions] = useState<ChatSession[]>([])
  const [activeId, setActiveId] = useState<string | null>(null)
  const [isMobileSidebarOpen, setMobileSidebarOpen] = useState(false)

  // Load sessions from localStorage on mount
  useEffect(() => {
    const stored = loadSessions()
    setSessions(stored)
  }, [])

  const activeSession = sessions.find((s) => s.id === activeId) ?? null

  // Create a new chat session (calls AI backend + stores locally)
  const createNewSession = useCallback(async () => {
    if (!token) return
    try {
      const sid = await createSession(token)
      const session: ChatSession = {
        id: sid,
        title: '',
        createdAt: Date.now(),
        updatedAt: Date.now(),
        messages: [],
      }
      setSessions((prev) => {
        const updated = [session, ...prev]
        saveSessions(updated)
        return updated
      })
      setActiveId(sid)
    } catch (err) {
      console.error('Failed to create session:', err)
    }
  }, [token])

  // Auto-create a session on first load if none exist
  useEffect(() => {
    if (!token) return
    const stored = loadSessions()
    if (stored.length === 0) {
      createNewSession()
    } else {
      setSessions(stored)
      setActiveId(stored[0].id)
    }
  }, [token]) // eslint-disable-line

  const handleSelectSession = useCallback((id: string) => {
    setActiveId(id)
    setMobileSidebarOpen(false)
  }, [])

  const handleDeleteSession = useCallback((id: string) => {
    setSessions((prev) => {
      const updated = prev.filter((s) => s.id !== id)
      saveSessions(updated)
      return updated
    })
    setActiveId((prev) => {
      if (prev !== id) return prev
      const remaining = sessions.filter((s) => s.id !== id)
      return remaining[0]?.id ?? null
    })
  }, [sessions])

  const handleMessagesUpdate = useCallback(
    (sessionId: string, messages: Message[], title?: string) => {
      setSessions((prev) => {
        const updated = prev.map((s) =>
          s.id === sessionId
            ? {
                ...s,
                messages,
                updatedAt: Date.now(),
                title: title ?? s.title,
              }
            : s,
        )
        saveSessions(updated)
        return updated
      })
    },
    [],
  )

  const handleQuickPrompt = useCallback(
    async (text: string) => {
      setMobileSidebarOpen(false)
      // If no active session, create one first
      if (!activeId || !token) {
        await createNewSession()
      }
      // The ChatWindow listens to the session; we'll inject via a ref event
      // Instead, store a pending prompt and let ChatWindow consume it
      setPendingPrompt(text)
    },
    [activeId, token, createNewSession],
  )

  const [pendingPrompt, setPendingPrompt] = useState<string | null>(null)

  // Clear pending prompt after ChatWindow picks it up
  const handlePromptConsumed = useCallback(() => setPendingPrompt(null), [])


  return (
    <div className="flex h-full bg-surface-950 overflow-hidden">
      {/* Sidebar */}
      <Sidebar
        sessions={sessions}
        activeSessionId={activeId}
        onSelectSession={handleSelectSession}
        onNewChat={createNewSession}
        onQuickPrompt={handleQuickPrompt}
        onDeleteSession={handleDeleteSession}
        isMobileOpen={isMobileSidebarOpen}
        onMobileClose={() => setMobileSidebarOpen(false)}
      />

      {/* Main chat area */}
      <div className="flex flex-col flex-1 min-w-0">
        {/* Top bar (mobile) */}
        <div className="flex md:hidden items-center gap-3 px-4 py-3 border-b border-surface-700 bg-surface-950 flex-shrink-0">
          <button
            onClick={() => setMobileSidebarOpen(true)}
            className="text-gray-500 hover:text-gray-900 p-1.5 rounded-lg hover:bg-surface-800 transition-colors"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-md bg-brand-600 flex items-center justify-center">
              <svg className="w-3.5 h-3.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
            </div>
            <span className="text-sm font-semibold text-gray-900">SyncArtiq AI</span>
          </div>
          <button
            onClick={createNewSession}
            className="ml-auto text-gray-500 hover:text-gray-900 p-1.5 rounded-lg hover:bg-surface-800 transition-colors"
            title="New chat"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </button>
        </div>

        {/* Chat window */}
        {activeSession && token ? (
          <ChatWindowWithPrompt
            key={activeSession.id}
            session={activeSession}
            token={token}
            onMessagesUpdate={handleMessagesUpdate}
            pendingPrompt={pendingPrompt}
            onPromptConsumed={handlePromptConsumed}
          />
        ) : (
          <div className="flex-1 flex items-center justify-center text-gray-400 text-sm">
            {token ? 'Starting a new chat…' : 'Please sign in'}
          </div>
        )}
      </div>
    </div>
  )
}

// Thin wrapper that injects a pending prompt into ChatWindow
function ChatWindowWithPrompt({
  session,
  token,
  onMessagesUpdate,
  pendingPrompt,
  onPromptConsumed,
}: {
  session: ChatSession
  token: string
  onMessagesUpdate: (id: string, messages: Message[], title?: string) => void
  pendingPrompt: string | null
  onPromptConsumed: () => void
}) {
  const [injectedMsg, setInjectedMsg] = useState<string | null>(null)

  useEffect(() => {
    if (pendingPrompt) {
      setInjectedMsg(pendingPrompt)
      onPromptConsumed()
    }
  }, [pendingPrompt, onPromptConsumed])

  return (
    <ChatWindow
      session={session}
      token={token}
      onMessagesUpdate={onMessagesUpdate}
      injectedMessage={injectedMsg}
      onInjectedConsumed={() => setInjectedMsg(null)}
    />
  )
}
