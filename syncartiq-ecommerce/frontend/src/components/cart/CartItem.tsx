'use client'

import ProductImage from '@/components/common/ProductImage'
import { CartItem as CartItemType } from '@/types'
import { useCart } from '@/hooks/useCart'
import { formatPrice } from '@/lib/utils'
import { useState } from 'react'

interface CartItemProps {
  item: CartItemType
}

export default function CartItem({ item }: CartItemProps) {
  const { updateItem, removeItem } = useCart()
  const [loading, setLoading] = useState(false)

  const handleQty = async (qty: number) => {
    setLoading(true)
    try {
      if (qty < 1) await removeItem(item.cart_item_id)
      else await updateItem(item.cart_item_id, qty)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={`flex gap-4 py-5 border-b border-gray-100 last:border-0 ${loading ? 'opacity-50' : ''}`}>
      {/* Image */}
      <div className="w-20 h-20 flex-shrink-0 bg-gray-50 rounded-lg overflow-hidden relative">
        <ProductImage
          src={item.product_image_snapshot}
          alt={item.product_name_snapshot}
          fill
          className="object-contain p-2"
          sizes="80px"
        />
      </div>

      {/* Details */}
      <div className="flex-1 min-w-0">
        <p className="font-medium text-gray-900 text-sm leading-snug truncate">{item.product_name_snapshot}</p>
        <p className="text-sm text-gray-500 mt-0.5">{formatPrice(item.unit_price_inr)} each</p>

        {/* Qty controls */}
        <div className="flex items-center gap-3 mt-3">
          <div className="flex items-center border border-gray-200 rounded-lg overflow-hidden">
            <button
              onClick={() => handleQty(item.quantity - 1)}
              disabled={loading}
              className="w-8 h-8 flex items-center justify-center hover:bg-gray-50 transition-colors text-gray-500"
            >
              −
            </button>
            <span className="w-10 text-center text-sm font-medium text-gray-900">{item.quantity}</span>
            <button
              onClick={() => handleQty(item.quantity + 1)}
              disabled={loading}
              className="w-8 h-8 flex items-center justify-center hover:bg-gray-50 transition-colors text-gray-500"
            >
              +
            </button>
          </div>
          <button
            onClick={() => handleQty(0)}
            disabled={loading}
            className="text-xs text-red-500 hover:text-red-700 font-medium"
          >
            Remove
          </button>
        </div>
      </div>

      {/* Line total */}
      <div className="text-right">
        <p className="font-semibold text-gray-900">{formatPrice(item.line_total_inr)}</p>
      </div>
    </div>
  )
}
