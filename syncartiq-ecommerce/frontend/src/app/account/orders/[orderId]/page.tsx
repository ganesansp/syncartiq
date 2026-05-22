'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { orders as ordersApi } from '@/lib/api'
import { Order } from '@/types'
import { formatPrice, formatDate, orderStatusColor } from '@/lib/utils'
import LoadingSpinner from '@/components/common/LoadingSpinner'
import Breadcrumb from '@/components/common/Breadcrumb'

const PAYMENT_LABELS: Record<string, string> = {
  CREDIT_CARD: 'Credit Card', DEBIT_CARD: 'Debit Card', UPI: 'UPI', COD: 'Cash on Delivery',
}

export default function OrderDetailPage() {
  const { orderId } = useParams<{ orderId: string }>()
  const [order, setOrder] = useState<Order | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    ordersApi.getById(orderId).then(setOrder).catch(() => {}).finally(() => setLoading(false))
  }, [orderId])

  if (loading) return <LoadingSpinner className="py-16" />
  if (!order) return <p className="text-center py-10 text-gray-500">Order not found.</p>

  return (
    <div className="space-y-5">
      <Breadcrumb items={[
        { label: 'My Account', href: '/account' },
        { label: 'Orders', href: '/account/orders' },
        { label: order.order_number },
      ]} />

      {/* Header */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h2 className="text-xl font-bold text-gray-900">{order.order_number}</h2>
            <p className="text-sm text-gray-400 mt-1">{order.order_date ? formatDate(order.order_date) : '—'}</p>
          </div>
          <span className={`text-sm font-semibold px-3 py-1 rounded-full ${orderStatusColor(order.order_status)}`}>
            {order.order_status}
          </span>
        </div>
      </div>

      {/* Items */}
      {order.items && order.items.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Items</h3>
          <div className="space-y-4">
            {order.items.map(item => (
              <div key={item.order_item_id} className="flex items-start gap-4">
                <div className="w-14 h-14 bg-gray-50 rounded-lg flex items-center justify-center flex-shrink-0">
                  <img
                    src={item.product_image_snapshot || '/images/product-placeholder.svg'}
                    alt={item.product_name_snapshot}
                    className="w-12 h-12 object-contain"
                  />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 text-sm">{item.product_name_snapshot}</p>
                  {item.brand_name_snapshot && <p className="text-xs text-gray-400">{item.brand_name_snapshot}</p>}
                  <p className="text-xs text-gray-500 mt-0.5">Qty: {item.quantity} × {formatPrice(item.unit_price_inr)}</p>
                </div>
                <p className="font-semibold text-gray-900 text-sm">{formatPrice(item.line_total_inr)}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Totals + Payment */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
          <h3 className="font-semibold text-gray-900 mb-3 text-sm">Order Total</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between text-gray-500"><span>Subtotal</span><span>{formatPrice(order.subtotal_amount)}</span></div>
            <div className="flex justify-between text-gray-500"><span>Tax</span><span>{formatPrice(order.tax_amount)}</span></div>
            <div className="flex justify-between text-gray-500"><span>Shipping</span><span>{formatPrice(order.shipping_amount)}</span></div>
            <div className="flex justify-between font-bold text-gray-900 pt-2 border-t border-gray-100"><span>Total</span><span>{formatPrice(order.grand_total)}</span></div>
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5 space-y-4">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1">Payment Method</p>
            <p className="text-sm text-gray-900">{PAYMENT_LABELS[order.payment_method_code || ''] || order.payment_method_code || '—'}</p>
          </div>
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1">Shipping Method</p>
            <p className="text-sm text-gray-900">{order.shipping_method_code || '—'}</p>
          </div>
        </div>
      </div>

      {/* Status history */}
      {(order as any).status_history && (order as any).status_history.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Status History</h3>
          <div className="space-y-3">
            {(order as any).status_history.map((h: any) => (
              <div key={h.order_status_history_id} className="flex items-center gap-3 text-sm">
                <span className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${orderStatusColor(h.new_status)}`}>{h.new_status}</span>
                <span className="text-gray-400">{h.changed_at ? formatDate(h.changed_at) : '—'}</span>
                {h.remarks && <span className="text-gray-500">{h.remarks}</span>}
              </div>
            ))}
          </div>
        </div>
      )}

      <Link href="/account/orders" className="inline-flex items-center gap-2 text-sm text-emerald-600 hover:text-emerald-700 font-medium">
        ← Back to Orders
      </Link>
    </div>
  )
}
