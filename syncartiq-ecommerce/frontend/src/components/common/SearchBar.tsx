'use client'

import { useState, FormEvent } from 'react'
import { useRouter } from 'next/navigation'

interface SearchBarProps {
  defaultValue?: string
  placeholder?: string
  className?: string
  size?: 'sm' | 'lg'
  variant?: 'default' | 'light'
}

export default function SearchBar({ defaultValue = '', placeholder = 'Search products, brands...', className = '', size = 'lg', variant = 'default' }: SearchBarProps) {
  const [query, setQuery] = useState(defaultValue)
  const router = useRouter()

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      router.push(`/search?q=${encodeURIComponent(query.trim())}`)
    }
  }

  return (
    <form onSubmit={handleSubmit} className={`relative flex items-center ${className}`}>
      <input
        type="text"
        value={query}
        onChange={e => setQuery(e.target.value)}
        placeholder={placeholder}
        className={`w-full ${size === 'lg' ? 'py-3.5 pl-5 pr-14 text-base' : 'py-2.5 pl-4 pr-12 text-sm'} ${variant === 'light' ? 'bg-white/10 border-white/20 text-white placeholder:text-white/60 focus:bg-white/20' : 'bg-white border-gray-200'} border rounded-xl focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent shadow-sm`}
      />
      <button
        type="submit"
        className={`absolute right-2 ${size === 'lg' ? 'p-2.5' : 'p-2'} bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg transition-colors`}
        aria-label="Search"
      >
        <svg className={`${size === 'lg' ? 'w-5 h-5' : 'w-4 h-4'}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
      </button>
    </form>
  )
}
