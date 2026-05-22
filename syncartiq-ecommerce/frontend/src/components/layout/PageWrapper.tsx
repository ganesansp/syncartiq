'use client'

interface PageWrapperProps {
  children: React.ReactNode
  className?: string
}

export default function PageWrapper({ children, className = '' }: PageWrapperProps) {
  return (
    <main className={`min-h-screen ${className}`}>
      {children}
    </main>
  )
}
