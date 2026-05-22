'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { useCart } from '@/context/CartContext'
import ProductImage from '@/components/common/ProductImage'
import { formatPrice } from '@/lib/utils'
import { CartItem } from '@/types'

const FREE_DELIVERY_THRESHOLD = 500

export default function MiniCart() {
  const pathname = usePathname()
  const { cart, miniCartOpen, closeMiniCart } = useCart()

  if (pathname.startsWith('/admin')) return null

  useEffect(() => {
    if (miniCartOpen) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => { document.body.style.overflow = '' }
  }, [miniCartOpen])

  if (!miniCartOpen) return null

  const items = cart?.items ?? []
  const subtotal = cart?.subtotal_amount ?? 0
  const total = cart?.grand_total ?? 0
  const itemCount = cart?.item_count ?? 0
  const remaining = Math.max(0, FREE_DELIVERY_THRESHOLD - subtotal)

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm"
        onClick={closeMiniCart}
      />

      {/* Drawer */}
      <div className="fixed right-0 top-0 h-full w-full max-w-sm z-50 bg-white shadow-2xl flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
          <div className="flex items-center gap-2.5">
            <svg className="w-5 h-5 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            <h2 className="font-bold text-gray-900 text-lg">My Cart</h2>
            {itemCount > 0 && (
              <span className="bg-emerald-100 text-emerald-700 text-xs font-semibold px-2.5 py-0.5 rounded-full">
                {itemCount} {itemCount === 1 ? 'item' : 'items'}
              </span>
            )}
          </div>
          <button
            onClick={closeMiniCart}
            className="w-8 h-8 flex items-center justify-center rounded-full bg-gray-100 hover:bg-gray-200 transition-colors"
            aria-label="Close cart"
          >
            <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Items */}
        <div className="flex-1 overflow-y-auto px-5">
          {items.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center py-12">
              <svg className="w-12 h-12 text-gray-300 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
              <p className="text-gray-500 font-medium">Your cart is empty</p>
              <p className="text-gray-400 text-sm mt-1">Add items to get started</p>
            </div>
          ) : (
            items.map((item) => (
              <MiniCartItem key={item.cart_item_id} item={item} />
            ))
          )}
        </div>

        {/* Footer */}
        {items.length > 0 && (
          <div className="border-t border-gray-100 px-5 pt-4 pb-5 space-y-3">
            {remaining > 0 && (
              <div className="bg-amber-50 border border-amber-200 rounded-xl px-4 py-2.5">
                <p className="text-sm text-amber-700 font-medium">
                  Add {formatPrice(remaining)} more for free delivery!
                </p>
              </div>
            )}

            <div className="flex items-center justify-between text-sm text-gray-500">
              <span>Subtotal</span>
              <span>{formatPrice(subtotal)}</span>
            </div>

            <div className="flex items-center justify-between font-bold text-gray-900">
              <span>Total</span>
              <span className="text-lg">{formatPrice(total)}</span>
            </div>

            <div className="flex gap-3 pt-1">
              <Link
                href="/cart"
                onClick={closeMiniCart}
                className="flex-1 py-3 rounded-xl border border-emerald-600 text-emerald-700 font-semibold text-sm text-center hover:bg-emerald-50 transition-colors"
              >
                View Cart
              </Link>
              <Link
                href="/checkout"
                onClick={closeMiniCart}
                className="flex-1 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm text-center transition-colors"
              >
                Checkout →
              </Link>
            </div>

            <div className="flex items-center justify-center gap-1.5 text-xs text-gray-400 pt-0.5">
              <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clipRule="evenodd" />
              </svg>
              <span>Secure checkout</span>
            </div>
          </div>
        )}
      </div>
    </>
  )
}

function MiniCartItem({ item }: { item: CartItem }) {
  const { updateItem, removeItem } = useCart()
  const [loading, setLoading] = useState(false)

  const handleQty = async (qty: number) => {
    setLoading(true)
    try {
      if (qty < 1) await removeItem(item.cart_item_id)
      else await updateItem(item.cart_item_id, qty)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={`flex gap-3 py-4 border-b border-gray-100 last:border-0 transition-opacity ${loading ? 'opacity-50' : ''}`}>
      <div className="w-16 h-16 flex-shrink-0 bg-gray-50 rounded-lg overflow-hidden relative">
        <ProductImage
          src={item.product_image_snapshot}
          alt={item.product_name_snapshot}
          fill
          className="object-contain p-1.5"
          sizes="64px"
        />
      </div>

      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-gray-900 truncate">{item.product_name_snapshot}</p>
        <p className="text-sm font-semibold text-emerald-600 mt-0.5">{formatPrice(item.unit_price_inr)}</p>
        <div className="flex items-center gap-2 mt-2">
          <div className="flex items-center border border-gray-200 rounded-lg overflow-hidden">
            <button
              onClick={() => handleQty(item.quantity - 1)}
              disabled={loading}
              className="w-7 h-7 flex items-center justify-center hover:bg-gray-50 text-gray-500 text-sm transition-colors"
            >
              −
            </button>
            <span className="w-8 text-center text-sm font-medium text-gray-900">{item.quantity}</span>
            <button
              onClick={() => handleQty(item.quantity + 1)}
              disabled={loading}
              className="w-7 h-7 flex items-center justify-center hover:bg-gray-50 text-gray-500 text-sm transition-colors"
            >
              +
            </button>
          </div>
          <button
            onClick={() => handleQty(0)}
            disabled={loading}
            className="text-xs text-gray-400 hover:text-red-500 transition-colors"
          >
            Remove
          </button>
        </div>
      </div>

      <div className="text-right shrink-0">
        <p className="text-sm font-semibold text-gray-900">{formatPrice(item.line_total_inr)}</p>
      </div>
    </div>
  )
}
