'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import { adminApi, AdminOrder } from '@/lib/adminApi'

const ORDER_STATUSES = ['pending', 'confirmed', 'processing', 'shipped', 'delivered', 'cancelled', 'returned']

const STATUS_STYLES: Record<string, string> = {
  pending: 'bg-amber-100 text-amber-700',
  confirmed: 'bg-blue-100 text-blue-700',
  processing: 'bg-blue-100 text-blue-700',
  shipped: 'bg-indigo-100 text-indigo-700',
  delivered: 'bg-emerald-100 text-emerald-700',
  cancelled: 'bg-red-100 text-red-700',
  returned: 'bg-gray-100 text-gray-600',
}

export default function AdminOrderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [order, setOrder] = useState<AdminOrder | null>(null)
  const [loading, setLoading] = useState(true)
  const [newStatus, setNewStatus] = useState('')
  const [remarks, setRemarks] = useState('')
  const [updating, setUpdating] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    adminApi.getOrder(id)
      .then(o => { setOrder(o); setNewStatus(o.order_status) })
      .catch(() => setError('Failed to load order.'))
      .finally(() => setLoading(false))
  }, [id])

  const handleStatusUpdate = async () => {
    if (!order || newStatus === order.order_status) return
    setUpdating(true)
    setError('')
    try {
      const updated = await adminApi.updateOrderStatus(id, { new_status: newStatus, remarks: remarks || undefined })
      setOrder(updated)
      setRemarks('')
    } catch {
      setError('Failed to update status.')
    } finally {
      setUpdating(false)
    }
  }

  if (loading) return <div className="text-gray-400 text-sm">Loading…</div>
  if (!order) return <div className="text-red-600 text-sm">{error || 'Order not found.'}</div>

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/admin/orders" className="text-gray-400 hover:text-gray-600 transition-colors">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
        </Link>
        <h2 className="text-gray-900 font-semibold text-lg">Order {order.order_number}</h2>
        <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${STATUS_STYLES[order.order_status] ?? 'bg-gray-100 text-gray-600'}`}>
          {order.order_status}
        </span>
      </div>

      {/* Order info */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 grid grid-cols-2 gap-4 text-sm">
        <InfoRow label="Customer" value={order.customer_email ?? '—'} />
        <InfoRow label="Order Date" value={order.order_date ? new Date(order.order_date).toLocaleDateString('en-IN') : '—'} />
        <InfoRow label="Payment" value={order.payment_status} />
        <InfoRow label="Payment Method" value={order.payment_method_code ?? '—'} />
        <InfoRow label="Shipping Method" value={order.shipping_method_code ?? '—'} />
        <InfoRow label="Grand Total" value={`₹${order.grand_total.toLocaleString('en-IN')}`} />
      </div>

      {/* Items */}
      {order.items && order.items.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <div className="px-5 py-3.5 border-b border-gray-100 font-medium text-gray-700 text-sm">Items</div>
          <table className="w-full text-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">Product</th>
                <th className="text-right px-5 py-3 text-gray-500 font-medium">Unit Price</th>
                <th className="text-right px-5 py-3 text-gray-500 font-medium">Qty</th>
                <th className="text-right px-5 py-3 text-gray-500 font-medium">Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {order.items.map(item => (
                <tr key={item.order_item_id}>
                  <td className="px-5 py-3">{item.product_name_snapshot}</td>
                  <td className="px-5 py-3 text-right">₹{item.unit_price_inr.toLocaleString('en-IN')}</td>
                  <td className="px-5 py-3 text-right">{item.quantity}</td>
                  <td className="px-5 py-3 text-right font-medium">₹{item.line_total_inr.toLocaleString('en-IN')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Status update */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 space-y-4">
        <h3 className="text-gray-700 font-semibold text-sm">Update Order Status</h3>
        <div className="flex items-end gap-3 flex-wrap">
          <div className="flex-1 min-w-[160px]">
            <label className="block text-xs text-gray-500 mb-1">New Status</label>
            <select value={newStatus} onChange={e => setNewStatus(e.target.value)} className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-slate-400 bg-white">
              {ORDER_STATUSES.map(s => <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>)}
            </select>
          </div>
          <div className="flex-1 min-w-[200px]">
            <label className="block text-xs text-gray-500 mb-1">Remarks (optional)</label>
            <input value={remarks} onChange={e => setRemarks(e.target.value)} placeholder="e.g. Dispatched via DTDC" className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-slate-400" />
          </div>
          <button
            onClick={handleStatusUpdate}
            disabled={updating || newStatus === order.order_status}
            className="bg-slate-900 hover:bg-slate-700 text-white px-5 py-2.5 rounded-xl text-sm font-semibold disabled:opacity-40 transition-colors"
          >
            {updating ? 'Updating…' : 'Update'}
          </button>
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
      </div>

      {/* Status history */}
      {order.status_history && order.status_history.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
          <h3 className="text-gray-700 font-semibold text-sm mb-4">Status History</h3>
          <div className="space-y-3">
            {order.status_history.map(h => (
              <div key={h.order_status_history_id} className="flex items-start gap-3 text-sm">
                <div className="mt-0.5 w-2 h-2 rounded-full bg-slate-400 shrink-0 mt-1.5" />
                <div>
                  <span className="font-medium text-gray-900">{h.new_status}</span>
                  {h.old_status && <span className="text-gray-400"> ← {h.old_status}</span>}
                  {h.remarks && <span className="text-gray-500"> — {h.remarks}</span>}
                  <p className="text-xs text-gray-400 mt-0.5">
                    {h.changed_at ? new Date(h.changed_at).toLocaleString('en-IN') : ''} by {h.changed_by ?? 'system'}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-gray-400 mb-0.5">{label}</p>
      <p className="text-gray-900 font-medium">{value}</p>
    </div>
  )
}
