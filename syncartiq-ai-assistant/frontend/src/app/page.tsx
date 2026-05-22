'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/context/AuthContext'

export default function Root() {
  const { isAuthenticated, isLoading } = useAuth()
  const router = useRouter()

  useEffect(() => {
    if (!isLoading) {
      router.replace(isAuthenticated ? '/chat' : '/login')
    }
  }, [isAuthenticated, isLoading, router])

  return (
    <div className="flex h-full items-center justify-center bg-surface-950">
      <div className="flex gap-1.5">
        <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '0ms' }} />
        <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '120ms' }} />
        <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce" style={{ animationDelay: '240ms' }} />
      </div>
    </div>
  )
}
