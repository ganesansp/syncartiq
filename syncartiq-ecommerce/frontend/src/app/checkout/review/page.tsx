'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { checkout as checkoutApi } from '@/lib/api'
import { useCart } from '@/hooks/useCart'
import { CheckoutSession } from '@/types'
import { formatPrice } from '@/lib/utils'
import CheckoutSteps from '@/components/checkout/CheckoutSteps'
import LoadingSpinner from '@/components/common/LoadingSpinner'

export default function CheckoutReviewPage() {
  const router = useRouter()
  const { cart, refreshCart } = useCart()
  const [session, setSession] = useState<CheckoutSession | null>(null)
  const [loading, setLoading] = useState(true)
  const [placing, setPlacing] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const sessionId = localStorage.getItem('checkout_session_id')
    if (!sessionId) { router.push('/checkout'); return }
    Promise.all([
      checkoutApi.getSession(sessionId),
      refreshCart(),
    ])
      .then(([s]) => setSession(s))
      .catch(() => router.push('/checkout'))
      .finally(() => setLoading(false))
  }, [router])

  const handlePlaceOrder = () => {
    if (!session) return
    // Redirect to mock payment gateway instead of placing order directly
    const params = new URLSearchParams({
      session_id: session.checkout_session_id,
      method:     session.payment_method_code ?? 'UPI',
      amount:     String(session.grand_total),
    })
    router.push(`/payment/gateway?${params.toString()}`)
  }

  if (loading) return <div className="py-16 flex justify-center"><LoadingSpinner size="lg" /></div>
  if (!session) return null

  const PAYMENT_LABELS: Record<string, string> = {
    CREDIT_CARD: 'Credit Card', DEBIT_CARD: 'Debit Card', UPI: 'UPI', COD: 'Cash on Delivery',
  }

  return (
    <div>
      <CheckoutSteps currentStep={5} />
      <h2 className="text-xl font-bold text-gray-900 mb-6">Review Your Order</h2>

      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-100 text-red-700 text-sm rounded-xl">{error}</div>
      )}

      <div className="space-y-4 mb-8">
        {/* Cart items */}
        {cart?.items && (
          <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
            <h3 className="font-semibold text-gray-900 mb-4">Items ({cart.item_count})</h3>
            <div className="space-y-3">
              {cart.items.map(item => (
                <div key={item.cart_item_id} className="flex items-center justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{item.product_name_snapshot}</p>
                    <p className="text-xs text-gray-400">Qty {item.quantity} × {formatPrice(item.unit_price_inr)}</p>
                  </div>
                  <p className="text-sm font-semibold text-gray-900">{formatPrice(item.line_total_inr)}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Summary cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">Shipping Method</p>
            <p className="text-sm text-gray-900">{session.shipping_method_name || session.shipping_method_code || '—'}</p>
          </div>
          <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">Payment Method</p>
            <p className="text-sm text-gray-900">{PAYMENT_LABELS[session.payment_method_code || ''] || session.payment_method_code || '—'}</p>
          </div>
        </div>

        {/* Totals */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-4">Order Total</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between text-gray-600">
              <span>Subtotal</span><span>{formatPrice(session.subtotal_amount)}</span>
            </div>
            <div className="flex justify-between text-gray-600">
              <span>Tax (18%)</span><span>{formatPrice(session.tax_amount)}</span>
            </div>
            <div className="flex justify-between text-gray-600">
              <span>Shipping</span><span>{session.shipping_amount === 0 ? 'Free' : formatPrice(session.shipping_amount)}</span>
            </div>
            <div className="flex justify-between font-bold text-gray-900 text-base pt-2 border-t border-gray-100">
              <span>Total</span><span>{formatPrice(session.grand_total)}</span>
            </div>
          </div>
        </div>
      </div>

      <button
        onClick={handlePlaceOrder}
        className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-4 rounded-xl font-bold text-base transition-colors shadow-lg shadow-emerald-200"
      >
        Proceed to Payment · {formatPrice(session.grand_total)}
      </button>
      <p className="text-center text-xs text-gray-400 mt-3">By placing your order, you agree to our Terms of Service.</p>
    </div>
  )
}
