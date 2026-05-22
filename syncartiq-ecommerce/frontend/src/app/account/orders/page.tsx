'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { orders as ordersApi } from '@/lib/api'
import { Order } from '@/types'
import { formatPrice, formatDate, orderStatusColor } from '@/lib/utils'
import EmptyState from '@/components/common/EmptyState'
import LoadingSpinner from '@/components/common/LoadingSpinner'

export default function OrderHistoryPage() {
  const [orderList, setOrderList] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)

  useEffect(() => {
    setLoading(true)
    ordersApi.list({ page, page_size: 10 })
      .then(data => { setOrderList(data.items); setTotalPages(data.total_pages) })
      .finally(() => setLoading(false))
  }, [page])

  if (loading) return <LoadingSpinner className="py-16" />

  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
      <h2 className="text-xl font-bold text-gray-900 mb-6">Order History</h2>

      {orderList.length === 0 ? (
        <EmptyState
          title="No orders yet"
          description="You haven't placed any orders. Start shopping!"
          action={
            <Link href="/" className="bg-emerald-600 hover:bg-emerald-700 text-white px-5 py-2.5 rounded-xl text-sm font-medium">
              Shop Now
            </Link>
          }
        />
      ) : (
        <>
          <div className="space-y-3">
            {orderList.map(order => (
              <Link
                key={order.order_id}
                href={`/account/orders/${order.order_id}`}
                className="block p-5 bg-gray-50 hover:bg-gray-100 rounded-xl transition-colors"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="font-semibold text-gray-900 text-sm">{order.order_number}</p>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {order.order_date ? formatDate(order.order_date) : '—'}
                    </p>
                  </div>
                  <div className="flex flex-col items-end gap-1.5">
                    <span className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${orderStatusColor(order.order_status)}`}>
                      {order.order_status}
                    </span>
                    <span className="text-sm font-bold text-gray-900">{formatPrice(order.grand_total)}</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>

          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-6 pt-6 border-t border-gray-100">
              <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Previous</button>
              <span className="text-sm text-gray-500">Page {page} of {totalPages}</span>
              <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Next</button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
