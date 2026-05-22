'use client'

import type { OrderSummaryData } from '@/lib/message-parser'

interface Props {
  data: OrderSummaryData
}

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { maximumFractionDigits: 2, minimumFractionDigits: 2 })
}

export default function OrderSummaryCard({ data }: Props) {
  const {
    shipping_address,
    shipping_method,
    payment_method,
    subtotal,
    tax,
    shipping,
    grand_total,
    payment_url,
  } = data

  return (
    <div className="mt-2 bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden w-full">
      {/* Header */}
      <div className="bg-brand-600 px-4 py-3">
        <p className="text-white font-semibold text-sm">Order Summary</p>
      </div>

      <div className="p-4 space-y-3">
        {/* Shipping address */}
        {shipping_address && (
          <div className="flex gap-3">
            <span className="text-base mt-0.5">📍</span>
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-0.5">Ship to</p>
              <p className="text-sm font-medium text-gray-900">{shipping_address.full_name}</p>
              <p className="text-sm text-gray-600">{shipping_address.address_line_1}</p>
              <p className="text-sm text-gray-600">{shipping_address.city}, {shipping_address.state} {shipping_address.postal_code}</p>
            </div>
          </div>
        )}

        {/* Delivery */}
        {shipping_method && (
          <div className="flex gap-3">
            <span className="text-base mt-0.5">🚚</span>
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-0.5">Delivery</p>
              <p className="text-sm font-medium text-gray-900">{shipping_method.name}</p>
              {shipping_method.estimated_delivery && (
                <p className="text-xs text-gray-500">{shipping_method.estimated_delivery}</p>
              )}
            </div>
          </div>
        )}

        {/* Payment */}
        {payment_method && (
          <div className="flex gap-3">
            <span className="text-base mt-0.5">💳</span>
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-0.5">Payment</p>
              <p className="text-sm font-medium text-gray-900">{payment_method.name}</p>
            </div>
          </div>
        )}

        {/* Divider */}
        <div className="border-t border-gray-100 pt-3 space-y-1.5">
          <div className="flex justify-between text-sm text-gray-600">
            <span>Subtotal</span>
            <span>{INR(subtotal)}</span>
          </div>
          <div className="flex justify-between text-sm text-gray-600">
            <span>Tax (18%)</span>
            <span>{INR(tax)}</span>
          </div>
          <div className="flex justify-between text-sm text-gray-600">
            <span>Shipping</span>
            <span>{shipping === 0 ? 'Free' : INR(shipping)}</span>
          </div>
          <div className="flex justify-between text-base font-bold text-gray-900 border-t border-gray-100 pt-2 mt-1">
            <span>Total</span>
            <span className="text-brand-600">{INR(grand_total)}</span>
          </div>
        </div>

        {/* Pay button */}
        {payment_url && (
          <a
            href={payment_url}
            target="_blank"
            rel="noopener noreferrer"
            className="block w-full text-center py-3 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-semibold text-sm transition-colors mt-1"
          >
            Pay {INR(grand_total)} now →
          </a>
        )}
      </div>
    </div>
  )
}
