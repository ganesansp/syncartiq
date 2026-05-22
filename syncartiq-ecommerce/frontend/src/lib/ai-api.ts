/**
 * ai-api.ts — SSE streaming client for the SynCartIQ AI Assistant backend.
 */

const AI_BASE_URL = process.env.NEXT_PUBLIC_AI_API_URL ?? 'http://localhost:8001'

export interface SSEChunk {
  type: 'chunk' | 'message' | 'done' | 'error'
  content?: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface AISession {
  sessionId: string
  userId: string
}

function buildHeaders(token: string | null): Record<string, string> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  return headers
}

/** Create or resume an AI session. Pass null token for guest/anonymous sessions. */
export async function createAISession(token: string | null): Promise<AISession> {
  const res = await fetch(`${AI_BASE_URL}/ai/session`, {
    method: 'POST',
    headers: buildHeaders(token),
  })
  if (!res.ok) throw new Error(`Session error: ${res.status}`)
  const data = await res.json()
  return { sessionId: data.session_id as string, userId: data.user_id as string }
}

/**
 * Stream a chat message. Pass null token and the anon userId for guest sessions.
 * Calls onChunk for each streaming token, onComplete with the full assembled response,
 * onError on failure.
 */
export async function streamChat(
  token: string | null,
  message: string,
  sessionId: string,
  userId: string | null,
  onChunk: (text: string) => void,
  onComplete: (fullText: string) => void,
  onError: (err: Error) => void,
): Promise<void> {
  let full = ''
  try {
    const body: Record<string, string> = { message, session_id: sessionId, source: 'ecom_chat' }
    if (!token && userId) body.user_id = userId

    const res = await fetch(`${AI_BASE_URL}/ai/chat`, {
      method: 'POST',
      headers: buildHeaders(token),
      body: JSON.stringify(body),
    })
    if (!res.ok) {
      throw new Error(`Chat error: ${res.status}`)
    }
    const reader = res.body?.getReader()
    if (!reader) throw new Error('No response body')

    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const raw = line.slice(6).trim()
        if (!raw) continue
        try {
          const chunk: SSEChunk = JSON.parse(raw)
          if (chunk.type === 'chunk' && chunk.content) {
            full += chunk.content
            onChunk(chunk.content)
          } else if (chunk.type === 'message' && chunk.content) {
            // Final assembled message (non-streaming fallback)
            full = chunk.content
            onChunk(chunk.content)
          } else if (chunk.type === 'done') {
            onComplete(full)
            return
          }
        } catch {
          // ignore parse errors on partial lines
        }
      }
    }
    onComplete(full)
  } catch (err) {
    onError(err instanceof Error ? err : new Error(String(err)))
  }
}

/** Delete a session (called on drawer close if desired). */
export async function deleteAISession(token: string | null, sessionId: string): Promise<void> {
  await fetch(`${AI_BASE_URL}/ai/session/${sessionId}`, {
    method: 'DELETE',
    headers: buildHeaders(token),
  })
}
