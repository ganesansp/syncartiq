'use client'

import React, {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  ReactNode,
} from 'react'
import { auth as authApi } from '@/lib/api'
import { User, LoginPayload, RegisterPayload } from '@/types'

interface AuthContextValue {
  user: User | null
  token: string | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  loginWithGoogle: (token: string) => Promise<void>
  register: (data: RegisterPayload) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // ─── Restore session on mount ──────────────────────────────────────────────
  useEffect(() => {
    const stored = localStorage.getItem('access_token')
    if (stored) {
      setToken(stored)
      authApi
        .me()
        .then((u) => setUser(u))
        .catch(() => {
          localStorage.removeItem('access_token')
          setToken(null)
        })
        .finally(() => setIsLoading(false))
    } else {
      setIsLoading(false)
    }
  }, [])

  // ─── Login ─────────────────────────────────────────────────────────────────
  const login = useCallback(async (email: string, password: string) => {
    const res = await authApi.login({ email, password } as LoginPayload)
    localStorage.setItem('access_token', res.access_token)
    setToken(res.access_token)
    setUser(res.user)
  }, [])

  // ─── Login with Google ─────────────────────────────────────────────────────
  const loginWithGoogle = useCallback(async (googleToken: string) => {
    const res = await authApi.loginWithGoogle(googleToken)
    localStorage.setItem('access_token', res.access_token)
    setToken(res.access_token)
    setUser(res.user)
  }, [])

  // ─── Register ──────────────────────────────────────────────────────────────
  const register = useCallback(async (payload: RegisterPayload) => {
    const res = await authApi.register(payload)
    localStorage.setItem('access_token', res.access_token)
    setToken(res.access_token)
    setUser(res.user)
  }, [])

  // ─── Logout ────────────────────────────────────────────────────────────────
  const logout = useCallback(() => {
    localStorage.removeItem('access_token')
    setToken(null)
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        isAuthenticated: !!user,
        login,
        loginWithGoogle,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
