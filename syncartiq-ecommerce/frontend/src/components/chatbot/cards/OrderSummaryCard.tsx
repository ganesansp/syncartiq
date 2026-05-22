'use client'

import type { OrderSummaryData } from '@/lib/message-parser'

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { maximumFractionDigits: 2, minimumFractionDigits: 2 })
}

export default function OrderSummaryCard({ data }: { data: OrderSummaryData }) {
  const { shipping_address, shipping_method, payment_method, subtotal, tax, shipping, grand_total, payment_url } = data

  return (
    <div className="mt-1 bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden w-full">
      <div className="bg-emerald-600 px-3 py-2">
        <p className="text-white font-semibold text-xs">Order Summary</p>
      </div>

      <div className="p-3 space-y-2.5">
        {shipping_address && (
          <div className="flex gap-2">
            <span className="text-sm mt-0.5">📍</span>
            <div>
              <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide">Ship to</p>
              <p className="text-xs font-medium text-gray-900">{shipping_address.full_name}</p>
              <p className="text-xs text-gray-500">{shipping_address.address_line_1}, {shipping_address.city} {shipping_address.postal_code}</p>
            </div>
          </div>
        )}

        {shipping_method && (
          <div className="flex gap-2">
            <span className="text-sm mt-0.5">🚚</span>
            <div>
              <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide">Delivery</p>
              <p className="text-xs font-medium text-gray-900">{shipping_method.name}</p>
              {shipping_method.estimated_delivery && (
                <p className="text-[10px] text-gray-500">{shipping_method.estimated_delivery}</p>
              )}
            </div>
          </div>
        )}

        {payment_method && (
          <div className="flex gap-2">
            <span className="text-sm mt-0.5">💳</span>
            <div>
              <p className="text-[10px] font-semibold text-gray-400 uppercase tracking-wide">Payment</p>
              <p className="text-xs font-medium text-gray-900">{payment_method.name}</p>
            </div>
          </div>
        )}

        <div className="border-t border-gray-100 pt-2 space-y-1">
          <div className="flex justify-between text-xs text-gray-500">
            <span>Subtotal</span><span>{INR(subtotal)}</span>
          </div>
          <div className="flex justify-between text-xs text-gray-500">
            <span>Tax (18%)</span><span>{INR(tax)}</span>
          </div>
          <div className="flex justify-between text-xs text-gray-500">
            <span>Shipping</span><span>{shipping === 0 ? 'Free' : INR(shipping)}</span>
          </div>
          <div className="flex justify-between text-sm font-bold text-gray-900 border-t border-gray-100 pt-1.5">
            <span>Total</span>
            <span className="text-emerald-600">{INR(grand_total)}</span>
          </div>
        </div>

        {payment_url && (
          <a
            href={payment_url}
            target="_blank"
            rel="noopener noreferrer"
            className="block w-full text-center py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs transition-colors"
          >
            Pay {INR(grand_total)} now →
          </a>
        )}
      </div>
    </div>
  )
}
