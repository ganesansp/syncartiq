/**
 * ai-api.ts — SSE streaming client for the SyncArtiq AI Assistant backend.
 */

const AI_BASE = process.env.NEXT_PUBLIC_AI_API_URL ?? 'http://localhost:8001'

function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' }
}

const isDemoToken = (token: string) => token === 'demo_token'

/** Create or resume a session. Returns session_id. */
export async function createSession(token: string): Promise<string> {
  if (isDemoToken(token)) return `demo_session_${Date.now()}`
  const res = await fetch(`${AI_BASE}/ai/session`, {
    method: 'POST',
    headers: authHeaders(token),
  })
  if (!res.ok) throw new Error(`Session error ${res.status}`)
  const data = await res.json()
  return data.session_id as string
}

/** Delete a session. */
export async function deleteSession(token: string, sessionId: string): Promise<void> {
  await fetch(`${AI_BASE}/ai/session/${sessionId}`, {
    method: 'DELETE',
    headers: authHeaders(token),
  })
}

/**
 * Stream a chat turn.
 * onChunk: called with each streaming text fragment
 * onComplete: called with the full assembled text when done
 * onError: called on network/parse failure
 */
export async function streamChat(
  token: string,
  message: string,
  sessionId: string,
  onChunk: (text: string) => void,
  onComplete: (fullText: string) => void,
  onError: (err: Error) => void,
): Promise<void> {
  let full = ''
  try {
    const res = await fetch(`${AI_BASE}/ai/chat`, {
      method: 'POST',
      headers: authHeaders(token),
      body: JSON.stringify({ message, session_id: sessionId, source: 'ai_chat' }),
    })
    if (!res.ok) throw new Error(`Chat error ${res.status}`)
    const reader = res.body?.getReader()
    if (!reader) throw new Error('No response body')

    const decoder = new TextDecoder()
    let buf = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buf += decoder.decode(value, { stream: true })
      const lines = buf.split('\n')
      buf = lines.pop() ?? ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const raw = line.slice(6).trim()
        if (!raw) continue
        try {
          const chunk = JSON.parse(raw)
          if (chunk.type === 'error') {
            onError(new Error(chunk.content ?? 'Unknown agent error'))
            return
          } else if ((chunk.type === 'chunk' || chunk.type === 'message') && chunk.content) {
            full += chunk.content
            onChunk(chunk.content)
          } else if (chunk.type === 'done') {
            onComplete(full)
            return
          }
        } catch { /* partial line */ }
      }
    }
    onComplete(full)
  } catch (err) {
    onError(err instanceof Error ? err : new Error(String(err)))
  }
}

/** Fetch top replenishment items for the sidebar panel (direct endpoint). */
export async function getReplenishment(token: string) {
  if (isDemoToken(token)) {
    return [
      { product_id: 'p1', product_name: 'Tata Salt', sku: 'SKU001', brand_name: 'Tata', price_inr: 28, avg_usage_days: 30, days_since_purchase: 42, urgency_score: 12, status: 'overdue' },
      { product_id: 'p2', product_name: 'Aashirvaad Atta 5kg', sku: 'SKU002', brand_name: 'Aashirvaad', price_inr: 270, avg_usage_days: 25, days_since_purchase: 27, urgency_score: 2, status: 'overdue' },
      { product_id: 'p3', product_name: 'Amul Butter 500g', sku: 'SKU003', brand_name: 'Amul', price_inr: 260, avg_usage_days: 14, days_since_purchase: 12, urgency_score: -2, status: 'upcoming' },
    ]
  }
  const res = await fetch(`${AI_BASE}/ai/replenishment`, {
    headers: authHeaders(token),
  })
  if (!res.ok) return []
  return res.json()
}
