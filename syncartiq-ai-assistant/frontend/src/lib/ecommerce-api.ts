/**
 * ecommerce-api.ts — Thin client for SyncArtiq ecommerce backend auth endpoints.
 */

const BASE = process.env.NEXT_PUBLIC_ECOMMERCE_API_URL ?? 'http://localhost:8000/api/v1'

export async function loginWithEmail(email: string, password: string) {
  const res = await fetch(`${BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail ?? `Login failed (${res.status})`)
  }
  return res.json()
}

export async function loginWithGoogle(googleToken: string) {
  const res = await fetch(`${BASE}/auth/google`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id_token: googleToken }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail ?? `Google login failed (${res.status})`)
  }
  return res.json()
}

export async function getMe(token: string) {
  const res = await fetch(`${BASE}/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Not authenticated')
  return res.json()
}
