'use client'

import { useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/context/AuthContext'

declare global {
  interface Window { google?: any }
}

export default function LoginPage() {
  const { login, loginGoogle, isAuthenticated } = useAuth()
  const router = useRouter()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const googleBtnRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (isAuthenticated) router.replace('/chat')
  }, [isAuthenticated, router])

  // Mount Google One-Tap
  useEffect(() => {
    const GCLID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID
    if (!GCLID || typeof window === 'undefined') return

    const script = document.createElement('script')
    script.src = 'https://accounts.google.com/gsi/client'
    script.async = true
    script.onload = () => {
      window.google?.accounts.id.initialize({
        client_id: GCLID,
        callback: async ({ credential }: { credential: string }) => {
          try {
            await loginGoogle(credential)
          } catch (e: any) {
            setError(e.message ?? 'Google login failed')
          }
        },
      })
      window.google?.accounts.id.renderButton(googleBtnRef.current, {
        theme: 'filled_black',
        size: 'large',
        width: 320,
        text: 'signin_with',
        shape: 'rectangular',
      })
    }
    document.head.appendChild(script)
  }, [loginGoogle])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
    } catch (e: any) {
      setError(e.message ?? 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-full flex flex-col items-center justify-center bg-surface-950 px-4 py-12">
      {/* Logo */}
      <div className="mb-8 text-center">
        <div className="inline-flex items-center gap-2.5 mb-3">
          <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8}
                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <span className="text-2xl font-bold text-gray-900 tracking-tight">SyncArtiq <span className="text-brand-600">AI</span></span>
        </div>
        <p className="text-gray-500 text-sm">Your intelligent FMCG shopping assistant</p>
      </div>

      {/* Card */}
      <div className="w-full max-w-sm bg-surface-900 border border-surface-700 rounded-2xl p-8">
        <h1 className="text-lg font-semibold text-gray-900 mb-6 text-center">Sign in to continue</h1>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-600 text-sm px-4 py-3 rounded-xl">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1.5">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              className="w-full bg-white border border-surface-700 text-gray-900 placeholder-gray-400 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1.5">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              className="w-full bg-white border border-surface-700 text-gray-900 placeholder-gray-400 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white font-medium py-2.5 rounded-xl text-sm transition-colors"
          >
            {loading ? 'Signing in…' : 'Sign in'}
          </button>
        </form>

        <div className="my-5 flex items-center gap-3">
          <div className="flex-1 h-px bg-surface-700" />
          <span className="text-xs text-gray-400">or</span>
          <div className="flex-1 h-px bg-surface-700" />
        </div>

        <div ref={googleBtnRef} className="flex justify-center" />

        <p className="mt-6 text-xs text-center text-gray-400">
          Use your SyncArtiq storefront account to sign in.{' '}
          <a href="http://localhost:3000" className="text-brand-400 hover:underline">Go to storefront →</a>
        </p>
      </div>
    </div>
  )
}
