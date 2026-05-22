'use client'

import type { CartViewData } from '@/lib/message-parser'

const STOREFRONT = (process.env.NEXT_PUBLIC_STOREFRONT_URL ?? 'http://localhost:3000').replace(/\/$/, '')

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

export default function CartCard({ cart }: { cart: CartViewData }) {
  if (!cart.items.length) {
    return (
      <div className="mt-1 bg-white rounded-xl border border-surface-700 shadow-sm p-4 text-center text-xs text-gray-500">
        Your cart is empty.
      </div>
    )
  }

  return (
    <div className="mt-1 bg-white rounded-xl border border-surface-700 shadow-sm overflow-hidden w-full">
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-2 bg-brand-600">
        <p className="text-white font-semibold text-xs">Your Cart</p>
        <span className="text-brand-100 text-[10px]">{cart.item_count} item{cart.item_count !== 1 ? 's' : ''}</span>
      </div>

      {/* Items */}
      <div className="px-3 py-2 space-y-2">
        {cart.items.map((item) => (
          <div key={item.cart_item_id} className="flex items-start gap-2">
            {item.product_image_snapshot && (
              <img
                src={item.product_image_snapshot}
                alt={item.product_name_snapshot}
                className="w-8 h-8 rounded-lg object-cover flex-shrink-0 border border-gray-100"
                onError={(e) => { (e.currentTarget as HTMLImageElement).style.display = 'none' }}
              />
            )}
            <div className="flex-1 min-w-0">
              <p className="text-xs text-gray-800 truncate font-medium">{item.product_name_snapshot}</p>
              {item.sku && <p className="text-[10px] text-gray-400">{item.sku}</p>}
            </div>
            <div className="text-right flex-shrink-0">
              <p className="text-[10px] text-gray-500">×{item.quantity} · {INR(item.unit_price_inr)}</p>
              <p className="text-xs font-semibold text-gray-800">{INR(item.line_total_inr)}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Totals */}
      <div className="px-3 py-2 border-t border-gray-100 space-y-0.5">
        <div className="flex justify-between text-[10px] text-gray-500">
          <span>Subtotal</span>
          <span>{INR(cart.subtotal_amount)}</span>
        </div>
        <div className="flex justify-between text-[10px] text-gray-500">
          <span>Tax</span>
          <span>{INR(cart.tax_amount)}</span>
        </div>
        <div className="flex justify-between text-xs font-bold text-gray-900 pt-0.5 border-t border-gray-100">
          <span>Total</span>
          <span className="text-brand-600">{INR(cart.grand_total)}</span>
        </div>
      </div>

      {/* Actions */}
      <div className="px-3 pb-3 grid grid-cols-2 gap-2">
        <a
          href={`${STOREFRONT}/cart`}
          className="block text-center py-1.5 rounded-lg border border-gray-200 text-gray-700 text-[10px] font-semibold hover:bg-gray-50 transition-colors"
        >
          View cart
        </a>
        <a
          href={`${STOREFRONT}/checkout`}
          className="block text-center py-1.5 rounded-lg bg-brand-600 hover:bg-brand-700 text-white text-[10px] font-semibold transition-colors"
        >
          Checkout →
        </a>
      </div>
    </div>
  )
}
