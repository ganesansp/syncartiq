'use client'

import { useState } from 'react'
import type { ProductCardData } from '@/lib/message-parser'

interface Props {
  products: ProductCardData[]
  onAction: (msg: string) => void
}

function INR(n: number) {
  return '₹' + n.toLocaleString('en-IN', { maximumFractionDigits: 0 })
}

export default function ProductCards({ products, onAction }: Props) {
  const [quantities, setQuantities] = useState<Record<string, number>>(
    Object.fromEntries(products.map((p) => [p.product_id, 1]))
  )
  const [added, setAdded] = useState<Record<string, boolean>>({})

  const change = (id: string, delta: number) =>
    setQuantities((q) => ({ ...q, [id]: Math.max(1, (q[id] ?? 1) + delta) }))

  const add = (p: ProductCardData) => {
    const qty = quantities[p.product_id] ?? 1
    onAction(`Add ${qty} of "${p.product_name}" to cart (product_id: ${p.product_id}, sku: ${p.sku}, quantity: ${qty})`)
    setAdded((a) => ({ ...a, [p.product_id]: true }))
    setTimeout(() => setAdded((a) => ({ ...a, [p.product_id]: false })), 2000)
  }

  return (
    <div className="grid grid-cols-2 gap-2 mt-1 w-full">
      {products.map((p) => (
        <div key={p.product_id} className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden flex flex-col">
          {/* Image */}
          <div className="aspect-square bg-gray-50 overflow-hidden">
            {p.product_image ? (
              <img
                src={p.product_image}
                alt={p.product_name}
                className="w-full h-full object-cover"
                onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }}
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-2xl text-gray-200">🛒</div>
            )}
          </div>

          {/* Details */}
          <div className="p-2 flex flex-col gap-1.5 flex-1">
            {p.brand_name && <p className="text-[10px] text-gray-400 leading-tight">{p.brand_name}</p>}
            <p className="text-xs font-semibold text-gray-900 leading-snug line-clamp-2">{p.product_name}</p>

            <div className="flex items-baseline gap-1">
              <span className="text-sm font-bold text-emerald-600">{INR(p.price_inr)}</span>
              {p.mrp_inr && p.mrp_inr > p.price_inr && (
                <span className="text-[10px] text-gray-400 line-through">{INR(p.mrp_inr)}</span>
              )}
            </div>

            {/* Qty selector */}
            <div className="flex items-center gap-1.5">
              <button onClick={() => change(p.product_id, -1)}
                className="w-6 h-6 rounded-full bg-gray-100 hover:bg-gray-200 flex items-center justify-center text-xs font-bold text-gray-700 transition-colors">
                −
              </button>
              <span className="text-xs font-semibold text-gray-800 w-4 text-center">{quantities[p.product_id] ?? 1}</span>
              <button onClick={() => change(p.product_id, 1)}
                className="w-6 h-6 rounded-full bg-gray-100 hover:bg-gray-200 flex items-center justify-center text-xs font-bold text-gray-700 transition-colors">
                +
              </button>
            </div>

            <button
              onClick={() => add(p)}
              className={`w-full py-1.5 rounded-lg text-xs font-semibold transition-all ${
                added[p.product_id]
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                  : 'bg-emerald-600 hover:bg-emerald-700 text-white'
              }`}
            >
              {added[p.product_id] ? '✓ Added!' : `Add ×${quantities[p.product_id] ?? 1}`}
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}
