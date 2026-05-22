'use client'

import React, { useState, useEffect, useRef } from 'react'
import Link from 'next/link'
import { useRouter, usePathname } from 'next/navigation'
import { useAuth } from '@/context/AuthContext'
import { useCart } from '@/context/CartContext'
import SearchBar from '@/components/common/SearchBar'
import { categories as categoriesApi } from '@/lib/api'
import type { Category } from '@/types'

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth()
  const { itemCount, openMiniCart } = useCart()
  const router = useRouter()
  const pathname = usePathname()
  const [scrolled, setScrolled] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [categoryMenuOpen, setCategoryMenuOpen] = useState(false)
  const [mobileCatsOpen, setMobileCatsOpen] = useState(false)
  const [categories, setCategories] = useState<Category[]>([])
  const categoryRef = useRef<HTMLDivElement>(null)

  const isAdmin = pathname.startsWith('/admin')
  const isHomepage = pathname === '/'

  useEffect(() => {
    categoriesApi.list().then(setCategories).catch(() => {})
  }, [])

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  useEffect(() => {
    setMobileOpen(false)
    setCategoryMenuOpen(false)
  }, [pathname])

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (categoryRef.current && !categoryRef.current.contains(e.target as Node)) {
        setCategoryMenuOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  if (isAdmin) return null

  const handleLogout = () => {
    logout()
    setUserMenuOpen(false)
    router.push('/')
  }

  const navBg =
    isHomepage && !scrolled
      ? 'bg-transparent text-white'
      : 'bg-white text-gray-900 shadow-sm border-b border-gray-100'

  const logoColor = isHomepage && !scrolled ? 'text-white' : 'text-slate-900'
  const iconColor = isHomepage && !scrolled ? 'text-white' : 'text-gray-700'
  const catBtnColor =
    isHomepage && !scrolled
      ? 'text-white/90 hover:text-white hover:bg-white/10'
      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-40 transition-all duration-300 ${navBg}`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center h-16 gap-4">
          {/* Logo */}
          <Link href="/" className={`font-bold text-xl shrink-0 ${logoColor}`}>
            SynCartIQ
          </Link>

          {/* Search — desktop */}
          <div className="hidden md:flex flex-1 max-w-xl mx-4">
            <SearchBar variant={isHomepage && !scrolled ? 'light' : 'default'} />
          </div>

          {/* Right actions */}
          <div className="flex items-center gap-2 ml-auto">
            {/* Nav links — desktop */}
            <nav className="hidden lg:flex items-center gap-1 mr-2">
              {/* Categories dropdown */}
              <div ref={categoryRef} className="relative">
                <button
                  className={`flex items-center gap-1 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${catBtnColor}`}
                  onClick={() => setCategoryMenuOpen((o) => !o)}
                >
                  Shop
                  <svg
                    className={`w-4 h-4 transition-transform duration-200 ${categoryMenuOpen ? 'rotate-180' : ''}`}
                    fill="none" stroke="currentColor" viewBox="0 0 24 24"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </button>

                {categoryMenuOpen && (
                  <div className="absolute left-0 top-full mt-1 w-64 bg-white rounded-xl shadow-xl border border-gray-100 py-2 z-50">
                    <Link
                      href="/categories/all"
                      className="flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-emerald-600 hover:bg-emerald-50 transition-colors"
                      onClick={() => setCategoryMenuOpen(false)}
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                      </svg>
                      All Products
                    </Link>
                    <hr className="my-1 border-gray-100" />
                    {categories.map((cat) => (
                      <Link
                        key={cat.category_id}
                        href={`/categories/${cat.category_slug}`}
                        className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 hover:text-gray-900 transition-colors"
                        onClick={() => setCategoryMenuOpen(false)}
                      >
                        {cat.category_name}
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            </nav>

            {/* Account */}
            <div className="relative">
              <button
                className={`flex items-center gap-1.5 px-3 py-2 rounded-lg hover:bg-black/10 transition-colors text-sm font-medium ${iconColor}`}
                onClick={() => setUserMenuOpen((o) => !o)}
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                </svg>
                <span className="hidden sm:inline">
                  {isAuthenticated ? (user?.first_name ?? 'Account') : 'Sign In'}
                </span>
              </button>

              {userMenuOpen && (
                <div className="absolute right-0 mt-1 w-48 bg-white rounded-xl shadow-lg border border-gray-100 py-1 z-50">
                  {isAuthenticated ? (
                    <>
                      <Link href="/account" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setUserMenuOpen(false)}>My Account</Link>
                      <Link href="/account/orders" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setUserMenuOpen(false)}>Orders</Link>
                      <hr className="my-1 border-gray-100" />
                      <button onClick={handleLogout} className="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-gray-50">
                        Sign Out
                      </button>
                    </>
                  ) : (
                    <>
                      <Link href="/login" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setUserMenuOpen(false)}>Sign In</Link>
                      <Link href="/register" className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setUserMenuOpen(false)}>Create Account</Link>
                    </>
                  )}
                </div>
              )}
            </div>

            {/* Cart */}
            <button
              onClick={openMiniCart}
              className={`relative flex items-center justify-center w-10 h-10 rounded-lg hover:bg-black/10 transition-colors ${iconColor}`}
              aria-label="Open cart"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
              {itemCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 bg-emerald-600 text-white text-xs font-bold rounded-full w-4 h-4 flex items-center justify-center">
                  {itemCount > 9 ? '9+' : itemCount}
                </span>
              )}
            </button>

            {/* Mobile hamburger */}
            <button
              className={`md:hidden w-10 h-10 flex items-center justify-center rounded-lg hover:bg-black/10 ${iconColor}`}
              onClick={() => setMobileOpen((o) => !o)}
              aria-label="Toggle menu"
            >
              {mobileOpen ? (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              ) : (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              )}
            </button>
          </div>
        </div>

        {/* Mobile search */}
        <div className="md:hidden pb-3">
          <SearchBar variant="default" />
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className="md:hidden bg-white border-t border-gray-100 px-4 py-4 space-y-1">
          {/* Shop / categories */}
          <button
            className="flex items-center justify-between w-full py-2 text-gray-700 font-medium"
            onClick={() => setMobileCatsOpen((o) => !o)}
          >
            <span>Shop</span>
            <svg
              className={`w-4 h-4 transition-transform duration-200 ${mobileCatsOpen ? 'rotate-180' : ''}`}
              fill="none" stroke="currentColor" viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>

          {mobileCatsOpen && (
            <div className="pl-3 border-l-2 border-emerald-100 space-y-1 mb-1">
              <Link href="/categories/all" className="block py-1.5 text-sm text-emerald-600 font-medium">
                All Products
              </Link>
              {categories.map((cat) => (
                <Link
                  key={cat.category_id}
                  href={`/categories/${cat.category_slug}`}
                  className="block py-1.5 text-sm text-gray-600"
                >
                  {cat.category_name}
                </Link>
              ))}
            </div>
          )}

          <hr className="border-gray-100" />

          {isAuthenticated ? (
            <>
              <Link href="/account" className="block py-2 text-gray-700">My Account</Link>
              <Link href="/account/orders" className="block py-2 text-gray-700">Orders</Link>
              <button onClick={handleLogout} className="block py-2 text-red-600 w-full text-left">Sign Out</button>
            </>
          ) : (
            <>
              <Link href="/login" className="block py-2 text-gray-700">Sign In</Link>
              <Link href="/register" className="block py-2 text-gray-700">Create Account</Link>
            </>
          )}
        </div>
      )}

      {/* Backdrop for user menu */}
      {userMenuOpen && (
        <div className="fixed inset-0 z-40" onClick={() => setUserMenuOpen(false)} />
      )}
    </header>
  )
}
