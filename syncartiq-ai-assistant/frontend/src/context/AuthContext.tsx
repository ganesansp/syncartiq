'use client'

import React, { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { loginWithEmail, loginWithGoogle, getMe } from '@/lib/ecommerce-api'
import type { User } from '@/types'

interface AuthCtx {
  user: User | null
  token: string | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  loginGoogle: (googleToken: string) => Promise<void>
  logout: () => void
}

const Ctx = createContext<AuthCtx | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Demo mode
    if (localStorage.getItem('ai_demo_mode') === 'true') {
      setToken('demo_token')
      setUser({ app_user_id: 'usr_demo', email: 'demo@syncartiq.com', first_name: 'Demo', last_name: 'User' })
      setIsLoading(false)
      return
    }

    // SSO: token passed via URL param from storefront
    const urlToken = new URLSearchParams(window.location.search).get('token')
    const tokenToUse = urlToken || localStorage.getItem('ai_access_token')

    if (tokenToUse) {
      setToken(tokenToUse)
      getMe(tokenToUse)
        .then(u => {
          setUser(u)
          localStorage.setItem('ai_access_token', tokenToUse)
          if (urlToken) {
            const url = new URL(window.location.href)
            url.searchParams.delete('token')
            window.history.replaceState({}, '', url.toString())
          }
        })
        .catch(() => { localStorage.removeItem('ai_access_token'); setToken(null) })
        .finally(() => setIsLoading(false))
    } else {
      setIsLoading(false)
    }
  }, [])

  const _persist = (tok: string, u: User) => {
    localStorage.setItem('ai_access_token', tok)
    setToken(tok)
    setUser(u)
  }

  const login = useCallback(async (email: string, password: string) => {
    const res = await loginWithEmail(email, password)
    _persist(res.access_token, res.user)
  }, [])

  const loginGoogle = useCallback(async (googleToken: string) => {
    const res = await loginWithGoogle(googleToken)
    _persist(res.access_token, res.user)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('ai_access_token')
    setToken(null)
    setUser(null)
  }, [])

  return (
    <Ctx.Provider value={{ user, token, isLoading, isAuthenticated: !!user, login, loginGoogle, logout }}>
      {children}
    </Ctx.Provider>
  )
}

export function useAuth(): AuthCtx {
  const ctx = useContext(Ctx)
  if (!ctx) throw new Error('useAuth must be inside AuthProvider')
  return ctx
}
