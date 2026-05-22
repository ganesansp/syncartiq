'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { orders as ordersApi } from '@/lib/api'
import { Order } from '@/types'
import { formatPrice, formatDate } from '@/lib/utils'
import LoadingSpinner from '@/components/common/LoadingSpinner'
import { useCart } from '@/context/CartContext'

const PAYMENT_LABELS: Record<string, string> = {
  CREDIT_CARD: 'Credit Card', DEBIT_CARD: 'Debit Card', UPI: 'UPI', COD: 'Cash on Delivery',
}

export default function OrderConfirmationPage() {
  const { orderId } = useParams<{ orderId: string }>()
  const [order, setOrder] = useState<Order | null>(null)
  const [loading, setLoading] = useState(true)
  const { refreshCart } = useCart()

  useEffect(() => {
    refreshCart()
    ordersApi.getById(orderId).then(setOrder).catch(() => {}).finally(() => setLoading(false))
  }, [orderId]) // eslint-disable-line react-hooks/exhaustive-deps

  if (loading) return <div className="min-h-screen pt-20 flex items-center justify-center"><LoadingSpinner size="lg" /></div>
  if (!order) return <div className="min-h-screen pt-20 flex items-center justify-center text-gray-500">Order not found.</div>

  return (
    <div className="min-h-screen pt-20 bg-gray-50">
      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-12">
        {/* Success header */}
        <div className="text-center mb-10">
          <div className="w-20 h-20 bg-emerald-100 rounded-full flex items-center justify-center mx-auto mb-5">
            <svg className="w-10 h-10 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Order Placed!</h1>
          <p className="text-gray-500">Thank you for your order. We'll send you a confirmation shortly.</p>
        </div>

        {/* Order card */}
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden mb-6">
          <div className="bg-emerald-50 px-6 py-4 flex items-center justify-between">
            <div>
              <p className="text-xs text-emerald-600 font-medium uppercase tracking-wider">Order Number</p>
              <p className="text-lg font-bold text-gray-900">{order.order_number}</p>
            </div>
            <div className="text-right">
              <p className="text-xs text-gray-500">Placed on</p>
              <p className="text-sm font-medium text-gray-700">{order.order_date ? formatDate(order.order_date) : '—'}</p>
            </div>
          </div>

          <div className="p-6 space-y-5">
            {/* Items */}
            {order.items && order.items.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Items Ordered</p>
                <div className="space-y-2">
                  {order.items.map(item => (
                    <div key={item.order_item_id} className="flex justify-between text-sm">
                      <span className="text-gray-700">{item.product_name_snapshot} × {item.quantity}</span>
                      <span className="font-medium text-gray-900">{formatPrice(item.line_total_inr)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="border-t border-gray-100 pt-4 grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-xs text-gray-400 uppercase tracking-wider mb-1">Payment</p>
                <p className="font-medium text-gray-900">{PAYMENT_LABELS[order.payment_method_code || ''] || order.payment_method_code || '—'}</p>
              </div>
              <div className="text-right">
                <p className="text-xs text-gray-400 uppercase tracking-wider mb-1">Total</p>
                <p className="font-bold text-gray-900 text-base">{formatPrice(order.grand_total)}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-3">
          <Link
            href={`/account/orders/${order.order_id}`}
            className="flex-1 bg-emerald-600 hover:bg-emerald-700 text-white text-center py-3.5 rounded-xl font-semibold transition-colors"
          >
            View Order Details
          </Link>
          <Link
            href="/"
            className="flex-1 border border-gray-200 hover:bg-gray-50 text-gray-700 text-center py-3.5 rounded-xl font-medium transition-colors"
          >
            Continue Shopping
          </Link>
        </div>
      </div>
    </div>
  )
}
