'use client'

import type { OrderHistoryItem } from '@/lib/message-parser'

const STOREFRONT = (process.env.NEXT_PUBLIC_STOREFRONT_URL ?? 'http://localhost:3000').replace(/\/$/, '')

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatDate(iso: string) {
  try {
    return new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
  } catch { return iso }
}

const STATUS_COLOR: Record<string, string> = {
  confirmed:       'bg-emerald-100 text-emerald-700',
  processing:      'bg-blue-100 text-blue-700',
  shipped:         'bg-indigo-100 text-indigo-700',
  delivered:       'bg-emerald-100 text-emerald-700',
  pending:         'bg-amber-100 text-amber-700',
  pending_payment: 'bg-amber-100 text-amber-700',
  cancelled:       'bg-red-100 text-red-700',
  refunded:        'bg-red-100 text-red-700',
}

function statusColor(s: string) {
  return STATUS_COLOR[s.toLowerCase()] ?? 'bg-gray-100 text-gray-600'
}

function statusLabel(s: string) {
  return s.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}

export default function OrderHistoryCard({ orders }: { orders: OrderHistoryItem[] }) {
  if (!orders.length) {
    return (
      <div className="mt-1 bg-white rounded-xl border border-surface-700 shadow-sm p-4 text-center text-xs text-gray-500">
        No orders found.
      </div>
    )
  }

  return (
    <div className="mt-1 space-y-2 w-full">
      {orders.map((order) => (
        <div key={order.order_id} className="bg-white rounded-xl border border-surface-700 shadow-sm overflow-hidden">
          {/* Header */}
          <div className="flex items-center justify-between px-3 py-2 bg-gray-50 border-b border-gray-100">
            <div>
              <p className="text-xs font-bold text-gray-900">{order.order_number}</p>
              <p className="text-[10px] text-gray-400">{formatDate(order.order_date)}</p>
            </div>
            <div className="flex flex-col items-end gap-1">
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${statusColor(order.order_status)}`}>
                {statusLabel(order.order_status)}
              </span>
              <p className="text-xs font-bold text-emerald-600">{INR(order.grand_total)}</p>
            </div>
          </div>

          {/* Items */}
          <div className="px-3 py-2 space-y-1">
            {order.items.slice(0, 3).map((item, i) => (
              <div key={i} className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs text-gray-800 truncate">{item.product_name_snapshot}</p>
                  {item.brand_name_snapshot && (
                    <p className="text-[10px] text-gray-400">{item.brand_name_snapshot}</p>
                  )}
                </div>
                <div className="text-right ml-2 flex-shrink-0">
                  <p className="text-[10px] text-gray-500">×{item.quantity}</p>
                  <p className="text-xs font-medium text-gray-700">{INR(item.line_total_inr)}</p>
                </div>
              </div>
            ))}
            {order.items.length > 3 && (
              <p className="text-[10px] text-gray-400">+{order.items.length - 3} more item{order.items.length - 3 > 1 ? 's' : ''}</p>
            )}
          </div>

          {/* Footer */}
          <div className="px-3 pb-2">
            <a
              href={`${STOREFRONT}/account/orders/${order.order_id}`}
              className="block w-full text-center py-1.5 rounded-lg border border-brand-200 text-brand-600 text-[10px] font-semibold hover:bg-brand-50 transition-colors"
            >
              View order details →
            </a>
          </div>
        </div>
      ))}
    </div>
  )
}
