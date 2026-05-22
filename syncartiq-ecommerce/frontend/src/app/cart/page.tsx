'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useCart } from '@/hooks/useCart'
import { useAuth } from '@/context/AuthContext'
import CartItem from '@/components/cart/CartItem'
import CartSummary from '@/components/cart/CartSummary'
import EmptyState from '@/components/common/EmptyState'
import LoadingSpinner from '@/components/common/LoadingSpinner'

export default function CartPage() {
  const { cart, isLoading, refreshCart } = useCart()
  const { isAuthenticated, isLoading: authLoading } = useAuth()
  const router = useRouter()

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push('/login?next=/cart')
    }
  }, [isAuthenticated, authLoading, router])

  // Always re-fetch on mount so AI-driven cart changes are reflected
  useEffect(() => {
    if (isAuthenticated) refreshCart()
  }, [isAuthenticated]) // eslint-disable-line

  if (authLoading || isLoading) {
    return <div className="min-h-screen pt-20 flex items-center justify-center"><LoadingSpinner size="lg" /></div>
  }

  if (!cart || cart.item_count === 0) {
    return (
      <div className="min-h-screen pt-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <EmptyState
            title="Your cart is empty"
            description="Looks like you haven't added anything yet. Start shopping to fill it up!"
            action={
              <Link href="/" className="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-3 rounded-xl font-medium">
                Continue Shopping
              </Link>
            }
          />
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen pt-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-8">Shopping Cart</h1>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Items */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm px-6">
              {cart.items.map(item => <CartItem key={item.cart_item_id} item={item} />)}
            </div>
          </div>

          {/* Summary */}
          <div className="lg:col-span-1">
            <CartSummary cart={cart} />
          </div>
        </div>
      </div>
    </div>
  )
}
