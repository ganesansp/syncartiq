'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { categories as categoriesApi, products as productsApi } from '@/lib/api'
import { useAuth } from '@/context/AuthContext'
import { Category, Product } from '@/types'
import SearchBar from '@/components/common/SearchBar'
import ProductGrid from '@/components/product/ProductGrid'

const VALUE_PROPS = [
  { icon: '🚚', title: 'Free Delivery', desc: 'On orders above ₹499' },
  { icon: '↩️', title: 'Easy Returns', desc: '7-day hassle-free returns' },
  { icon: '🔒', title: 'Secure Payment', desc: 'Encrypted & safe checkout' },
  { icon: '🕐', title: '24/7 Support', desc: 'Always here to help' },
]

const AI_FEATURES = [
  { icon: '⚡', text: 'One-tap checkout with your saved defaults' },
  { icon: '🛒', text: 'Add to cart, place & track orders by chat' },
  { icon: '🔁', text: 'Smart restock reminders for essentials' },
  { icon: '🎯', text: 'Personalised product recommendations' },
]

const TRY_ASKING = [
  { emoji: '🍞', prompt: 'Prepare naan for 6 people' },
  { emoji: '🔁', prompt: 'What should I restock?' },
  { emoji: '🛒', prompt: 'Add 2 Parle G to my cart' },
  { emoji: '📦', prompt: 'Show my recent orders' },
  { emoji: '🍵', prompt: 'Find me a good tea brand' },
  { emoji: '⚡', prompt: 'Help me checkout' },
]

export default function HomePage() {
  const { token } = useAuth()
  const [cats, setCats] = useState<Category[]>([])
  const [featuredProducts, setFeaturedProducts] = useState<Product[]>([])
  const [loadingProducts, setLoadingProducts] = useState(true)
  const [tryIdx, setTryIdx] = useState(0)

  useEffect(() => {
    categoriesApi.list()
      .then(data => setCats(data.filter((c: Category) => c.parent_category_id).slice(0, 8)))
      .catch(() => {})
    productsApi.list({ sort: 'relevance', page_size: 8 })
      .then(data => setFeaturedProducts(data.items))
      .catch(() => {})
      .finally(() => setLoadingProducts(false))
  }, [])

  useEffect(() => {
    const t = setInterval(() => setTryIdx(i => (i + 1) % TRY_ASKING.length), 3000)
    return () => clearInterval(t)
  }, [])

  const handleTryAsking = (prompt: string) => {
    window.dispatchEvent(new CustomEvent('syncartiq:open-chat', { detail: { prompt } }))
  }

  const handleOpenAI = () => {
    const aiUrl = process.env.NEXT_PUBLIC_AI_ASSISTANT_URL || 'http://localhost:3001'
    const storedToken = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null
    if (storedToken) {
      window.open(`${aiUrl}/chat?token=${storedToken}`, '_blank')
    } else {
      window.open(aiUrl, '_blank')
    }
  }

  return (
    <div className="min-h-screen">
      {/* ── Hero ─────────────────────────────────────────────────────────────── */}
      <section className="relative bg-gradient-to-br from-slate-900 via-slate-800 to-slate-700 text-white pt-[124px] md:pt-20 pb-10 overflow-hidden">
        <div className="absolute inset-0 opacity-10 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-emerald-400 to-transparent" />
        <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-8 items-center">

            {/* Left — Store (hidden on mobile; search bar in navbar handles that) */}
            <div className="hidden lg:block">
              <p className="text-emerald-400 font-semibold text-xs uppercase tracking-widest mb-3">Welcome to SynCartIQ</p>
              <h1 className="text-3xl sm:text-4xl font-bold leading-tight mb-3">
                Fresh Essentials,<br />
                <span className="text-emerald-400">Delivered Fast</span>
              </h1>
              <p className="text-slate-300 text-sm mb-5 max-w-md">
                Shop premium FMCG products — groceries, household essentials, and personal care, all in one place.
              </p>
              <div className="hidden md:block">
                <SearchBar size="lg" className="max-w-md" />
              </div>
              <div className="flex items-center gap-5 mt-4">
                <Link href="/categories/all" className="bg-emerald-600 hover:bg-emerald-500 text-white px-6 py-2.5 rounded-xl font-semibold transition-colors text-sm">
                  Shop Now
                </Link>
                <Link href="/search" className="text-white/70 hover:text-white font-medium transition-colors flex items-center gap-1.5 text-sm">
                  Browse All
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </Link>
              </div>
            </div>

            {/* Right — AI Assistant */}
            <div className="bg-white/5 border border-white/10 rounded-2xl p-5 backdrop-blur-sm">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 rounded-xl bg-indigo-500/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </div>
                <div>
                  <p className="text-white font-semibold text-sm">SynCartIQ AI Assistant</p>
                  <p className="text-slate-400 text-xs">Powered by Google Gemini · ADK</p>
                </div>
                <span className="ml-auto flex items-center gap-1.5 text-xs text-emerald-400 font-medium">
                  <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
                  Live
                </span>
              </div>

              <ul className="grid grid-cols-2 gap-x-3 gap-y-1.5 mb-4">
                {AI_FEATURES.map(f => (
                  <li key={f.text} className="flex items-start gap-1.5 text-xs text-slate-300">
                    <span className="text-sm leading-none mt-0.5 flex-shrink-0">{f.icon}</span>
                    {f.text}
                  </li>
                ))}
              </ul>

              {/* Try Asking carousel */}
              <div className="mb-4">
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">Try Asking →</p>
                <button
                  onClick={() => handleTryAsking(TRY_ASKING[tryIdx].prompt)}
                  className="w-full text-left bg-white/8 hover:bg-white/12 border border-white/10 rounded-xl px-3 py-2.5 transition-colors group"
                >
                  <div className="flex items-center gap-2 mb-0.5">
                    <span className="text-lg">{TRY_ASKING[tryIdx].emoji}</span>
                    <span className="text-white font-semibold text-sm">{TRY_ASKING[tryIdx].prompt}</span>
                  </div>
                  <span className="text-indigo-400 text-xs group-hover:text-indigo-300 transition-colors">Tap to ask SynIQ →</span>
                </button>
                <div className="flex justify-center gap-1.5 mt-2">
                  {TRY_ASKING.map((_, i) => (
                    <button
                      key={i}
                      onClick={() => setTryIdx(i)}
                      className={`rounded-full transition-all ${i === tryIdx ? 'w-4 h-1.5 bg-indigo-400' : 'w-1.5 h-1.5 bg-white/20 hover:bg-white/40'}`}
                    />
                  ))}
                </div>
              </div>

              <button
                onClick={handleOpenAI}
                className="w-full bg-indigo-600 hover:bg-indigo-500 text-white py-3 rounded-xl font-semibold text-sm transition-colors flex items-center justify-center gap-2"
              >
                {token ? 'Open AI Assistant →' : 'Try AI Assistant →'}
              </button>
              {token && (
                <p className="text-center text-xs text-slate-500 mt-2">
                  You'll be signed in automatically
                </p>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* ── Value Props ──────────────────────────────────────────────────────── */}
      <section className="bg-white border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 divide-x divide-gray-100">
            {VALUE_PROPS.map(vp => (
              <div key={vp.title} className="py-3 px-4 text-center">
                <span className="text-xl mb-1 block">{vp.icon}</span>
                <p className="font-semibold text-gray-900 text-xs">{vp.title}</p>
                <p className="text-xs text-gray-500">{vp.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Categories ──────────────────────────────────────────────────────── */}
      {cats.length > 0 && (
        <section className="py-8 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-xl font-bold text-gray-900">Shop by Category</h2>
                <p className="text-gray-500 text-sm">Everything you need, organised for you</p>
              </div>
              <Link href="/categories/all" className="text-emerald-600 hover:text-emerald-700 font-medium text-sm">
                View all →
              </Link>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-8 gap-3">
              {cats.map(cat => (
                <Link
                  key={cat.category_id}
                  href={`/categories/${cat.category_slug}`}
                  className="group flex flex-col items-center gap-3 bg-white rounded-2xl p-4 border border-gray-100 hover:border-emerald-200 hover:shadow-sm transition-all"
                >
                  <div className="w-12 h-12 bg-emerald-50 rounded-xl flex items-center justify-center group-hover:bg-emerald-100 transition-colors">
                    <img
                      src={cat.image_url || '/images/category-placeholder.svg'}
                      alt={cat.category_name}
                      className="w-8 h-8 object-contain"
                      onError={e => { (e.currentTarget as HTMLImageElement).src = '/images/category-placeholder.svg' }}
                    />
                  </div>
                  <p className="text-xs font-medium text-gray-700 text-center leading-tight group-hover:text-emerald-700 transition-colors">
                    {cat.category_name}
                  </p>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ── Featured Products ────────────────────────────────────────────────── */}
      <section className="py-10 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl font-bold text-gray-900">Trending Products</h2>
              <p className="text-gray-500 text-sm">Top picks from our catalogue</p>
            </div>
            <Link href="/search" className="text-emerald-600 hover:text-emerald-700 font-medium text-sm">
              View all →
            </Link>
          </div>
          <ProductGrid products={featuredProducts} loading={loadingProducts} />
        </div>
      </section>

      {/* ── AI Banner ────────────────────────────────────────────────────────── */}
      <section className="py-16 bg-gradient-to-r from-slate-900 to-indigo-900">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-white">
          <p className="text-indigo-300 text-sm font-semibold uppercase tracking-widest mb-3">AI-Powered Shopping</p>
          <h2 className="text-3xl font-bold mb-4">Shop smarter with your AI assistant</h2>
          <p className="text-slate-300 mb-8 max-w-xl mx-auto">
            Set your defaults once — address, payment, shipping — and check out any order with a single confirmation message.
          </p>
          <button
            onClick={handleOpenAI}
            className="bg-indigo-600 hover:bg-indigo-500 text-white px-8 py-3.5 rounded-xl font-semibold transition-colors inline-flex items-center gap-2"
          >
            {token ? 'Open AI Assistant' : 'Try AI Assistant'}
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
            </svg>
          </button>
        </div>
      </section>
    </div>
  )
}
