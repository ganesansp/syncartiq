'use client'

import ProductImage from '@/components/common/ProductImage'
import Link from 'next/link'
import { Product } from '@/types'
import StarRating from '@/components/common/StarRating'
import { useCart } from '@/hooks/useCart'
import { formatPrice } from '@/lib/utils'
import { useState } from 'react'

interface ProductCardProps {
  product: Product
}

export default function ProductCard({ product }: ProductCardProps) {
  const { addItem } = useCart()
  const [adding, setAdding] = useState(false)

  const handleAddToCart = async (e: React.MouseEvent) => {
    e.preventDefault()
    setAdding(true)
    try {
      await addItem(product.product_id, 1)
    } finally {
      setAdding(false)
    }
  }

  const inStock = product.stock_status !== 'out_of_stock'

  return (
    <Link href={`/products/${product.product_slug}`} className="group block">
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-all duration-200 overflow-hidden flex flex-col h-full">
        {/* Image */}
        <div className="relative aspect-square bg-gray-50 overflow-hidden">
          <ProductImage
            src={product.product_image}
            alt={product.product_name}
            fill
            className="object-contain p-4 group-hover:scale-105 transition-transform duration-300"
            sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw"
          />
          {/* Stock badge */}
          {!inStock && (
            <div className="absolute top-2 left-2 bg-red-100 text-red-700 text-xs font-medium px-2 py-0.5 rounded-full">
              Out of Stock
            </div>
          )}
          {product.is_featured && inStock && (
            <div className="absolute top-2 left-2 bg-emerald-100 text-emerald-700 text-xs font-medium px-2 py-0.5 rounded-full">
              Featured
            </div>
          )}
        </div>

        {/* Content */}
        <div className="p-4 flex flex-col flex-1">
          {product.brand_name && (
            <p className="text-xs text-gray-400 font-medium uppercase tracking-wide mb-1">{product.brand_name}</p>
          )}
          <h3 className="text-sm font-medium text-gray-900 leading-snug mb-1 line-clamp-2 group-hover:text-emerald-700 transition-colors">
            {product.product_name}
          </h3>
          {product.unit_display_label && (
            <p className="text-xs text-gray-400 mb-2">{product.unit_display_label}</p>
          )}

          {product.review_count > 0 && (
            <div className="mb-2">
              <StarRating rating={product.average_rating} showCount count={product.review_count} />
            </div>
          )}

          {/* Price */}
          <div className="mt-auto">
            <div className="flex items-baseline gap-2 mb-3">
              <span className="text-base font-bold text-gray-900">{formatPrice(product.price_inr)}</span>
              {product.mrp_inr && product.mrp_inr > product.price_inr && (
                <span className="text-xs text-gray-400 line-through">{formatPrice(product.mrp_inr)}</span>
              )}
            </div>

            <button
              onClick={handleAddToCart}
              disabled={!inStock || adding}
              className={`w-full py-2.5 px-4 rounded-lg text-sm font-medium transition-all ${
                inStock
                  ? 'bg-emerald-600 hover:bg-emerald-700 text-white'
                  : 'bg-gray-100 text-gray-400 cursor-not-allowed'
              }`}
            >
              {adding ? 'Adding...' : inStock ? 'Add to Cart' : 'Unavailable'}
            </button>
          </div>
        </div>
      </div>
    </Link>
  )
}
