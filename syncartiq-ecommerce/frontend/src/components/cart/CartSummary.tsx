import Link from 'next/link'
import { Cart } from '@/types'
import { formatPrice } from '@/lib/utils'

interface CartSummaryProps {
  cart: Cart
  showCheckout?: boolean
  showTitle?: boolean
}

export default function CartSummary({ cart, showCheckout = true, showTitle = true }: CartSummaryProps) {
  return (
    <div className="bg-white border border-gray-100 rounded-xl p-6 shadow-sm">
      {showTitle && <h3 className="font-semibold text-gray-900 mb-5">Order Summary</h3>}

      <div className="space-y-3 text-sm">
        <div className="flex justify-between text-gray-600">
          <span>Subtotal ({cart.item_count} item{cart.item_count !== 1 ? 's' : ''})</span>
          <span>{formatPrice(cart.subtotal_amount)}</span>
        </div>
        <div className="flex justify-between text-gray-600">
          <span>Tax (18% GST)</span>
          <span>{formatPrice(cart.tax_amount)}</span>
        </div>
        <div className="flex justify-between text-gray-600">
          <span>Shipping</span>
          <span className={cart.shipping_amount === 0 ? 'text-emerald-600 font-medium' : ''}>
            {cart.shipping_amount === 0 ? 'Calculated at checkout' : formatPrice(cart.shipping_amount)}
          </span>
        </div>
        {cart.discount_amount > 0 && (
          <div className="flex justify-between text-emerald-600">
            <span>Discount</span>
            <span>−{formatPrice(cart.discount_amount)}</span>
          </div>
        )}
        <div className="border-t border-gray-100 pt-3 flex justify-between font-semibold text-gray-900 text-base">
          <span>Total</span>
          <span>{formatPrice(cart.grand_total)}</span>
        </div>
      </div>

      {showCheckout && (
        <Link
          href="/checkout"
          className="mt-5 block w-full bg-emerald-600 hover:bg-emerald-700 text-white text-center py-3.5 rounded-xl font-medium transition-colors"
        >
          Proceed to Checkout
        </Link>
      )}
      <Link
        href="/"
        className="mt-3 block w-full text-center text-sm text-gray-500 hover:text-gray-700 py-2"
      >
        Continue Shopping
      </Link>
    </div>
  )
}
