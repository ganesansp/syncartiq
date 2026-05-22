'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import ProductImage from '@/components/common/ProductImage'
import { products as productsApi } from '@/lib/api'
import { Product, Review } from '@/types'
import { useCart } from '@/hooks/useCart'
import Breadcrumb from '@/components/common/Breadcrumb'
import StarRating from '@/components/common/StarRating'
import ReviewCard from '@/components/product/ReviewCard'
import LoadingSpinner from '@/components/common/LoadingSpinner'
import { formatPrice } from '@/lib/utils'

export default function ProductDetailPage() {
  const { slug } = useParams<{ slug: string }>()
  const { addItem } = useCart()
  const [product, setProduct] = useState<Product | null>(null)
  const [reviews, setReviews] = useState<Review[]>([])
  const [loading, setLoading] = useState(true)
  const [qty, setQty] = useState(1)
  const [adding, setAdding] = useState(false)
  const [added, setAdded] = useState(false)
  const [activeTab, setActiveTab] = useState<'description' | 'reviews'>('description')

  useEffect(() => {
    productsApi.getBySlug(slug)
      .then(p => {
        setProduct(p)
        return productsApi.getReviews(p.product_id)
      })
      .then(r => setReviews(r.items || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [slug])

  const handleAddToCart = async () => {
    if (!product) return
    setAdding(true)
    try {
      await addItem(product.product_id, qty)
      setAdded(true)
      setTimeout(() => setAdded(false), 2000)
    } finally {
      setAdding(false)
    }
  }

  if (loading) return <div className="min-h-screen pt-20 flex items-center justify-center"><LoadingSpinner size="lg" /></div>
  if (!product) return <div className="min-h-screen pt-20 flex items-center justify-center"><p className="text-gray-500">Product not found.</p></div>

  const inStock = product.stock_status !== 'out_of_stock'
  const discount = product.mrp_inr && product.mrp_inr > product.price_inr
    ? Math.round(((product.mrp_inr - product.price_inr) / product.mrp_inr) * 100)
    : 0

  return (
    <div className="min-h-screen pt-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Breadcrumb items={[
          { label: 'Home', href: '/' },
          { label: product.brand_name || 'Products', href: `/search?q=${product.brand_name}` },
          { label: product.product_name },
        ]} />

        {/* Main Product Section */}
        <div className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-10">
          {/* Image */}
          <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-8 flex items-center justify-center aspect-square">
            <div className="relative w-full h-full">
              <ProductImage
                src={product.product_image}
                alt={product.product_name}
                fill
                className="object-contain"
                sizes="(max-width: 1024px) 100vw, 50vw"
              />
            </div>
          </div>

          {/* Details */}
          <div className="flex flex-col">
            {product.brand_name && (
              <p className="text-sm font-semibold text-emerald-600 uppercase tracking-wider mb-2">{product.brand_name}</p>
            )}
            <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 mb-3">{product.product_name}</h1>

            {product.unit_display_label && (
              <p className="text-gray-500 text-sm mb-3">{product.unit_display_label}</p>
            )}

            {product.review_count > 0 && (
              <div className="flex items-center gap-2 mb-4">
                <StarRating rating={product.average_rating} size="md" />
                <span className="text-sm text-gray-500">{product.average_rating.toFixed(1)} ({product.review_count} reviews)</span>
              </div>
            )}

            {/* Price */}
            <div className="flex items-baseline gap-3 mb-4">
              <span className="text-3xl font-bold text-gray-900">{formatPrice(product.price_inr)}</span>
              {product.mrp_inr && product.mrp_inr > product.price_inr && (
                <>
                  <span className="text-lg text-gray-400 line-through">{formatPrice(product.mrp_inr)}</span>
                  <span className="text-sm font-semibold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full">
                    {discount}% off
                  </span>
                </>
              )}
            </div>

            {/* Stock */}
            <div className="flex items-center gap-2 mb-6">
              <span className={`w-2 h-2 rounded-full ${inStock ? 'bg-emerald-500' : 'bg-red-500'}`} />
              <span className={`text-sm font-medium ${inStock ? 'text-emerald-700' : 'text-red-700'}`}>
                {inStock ? 'In Stock' : 'Out of Stock'}
              </span>
            </div>

            {/* Qty + Add to Cart */}
            <div className="flex items-center gap-4 mb-6">
              <div className="flex items-center border border-gray-200 rounded-xl overflow-hidden">
                <button onClick={() => setQty(q => Math.max(1, q - 1))} className="w-11 h-11 flex items-center justify-center hover:bg-gray-50 text-gray-700 text-lg">−</button>
                <span className="w-12 text-center font-medium text-gray-900">{qty}</span>
                <button onClick={() => setQty(q => Math.min(99, q + 1))} className="w-11 h-11 flex items-center justify-center hover:bg-gray-50 text-gray-700 text-lg">+</button>
              </div>
              <button
                onClick={handleAddToCart}
                disabled={!inStock || adding}
                className={`flex-1 py-3.5 rounded-xl font-semibold transition-all ${
                  added ? 'bg-emerald-700 text-white' :
                  inStock ? 'bg-emerald-600 hover:bg-emerald-700 text-white' :
                  'bg-gray-100 text-gray-400 cursor-not-allowed'
                }`}
              >
                {adding ? 'Adding...' : added ? '✓ Added to Cart' : inStock ? 'Add to Cart' : 'Unavailable'}
              </button>
            </div>

            {/* Short description */}
            {product.short_description && (
              <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                <p className="text-sm text-gray-600 leading-relaxed">{product.short_description}</p>
              </div>
            )}
          </div>
        </div>

        {/* Tabs */}
        <div className="mt-12 bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <div className="flex border-b border-gray-100">
            {(['description', 'reviews'] as const).map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-4 text-sm font-medium capitalize transition-colors ${
                  activeTab === tab
                    ? 'text-emerald-700 border-b-2 border-emerald-600'
                    : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                {tab} {tab === 'reviews' && reviews.length > 0 && `(${reviews.length})`}
              </button>
            ))}
          </div>
          <div className="p-6">
            {activeTab === 'description' ? (
              product.product_description ? (
                <p className="text-gray-700 leading-relaxed whitespace-pre-line">{product.product_description}</p>
              ) : (
                <p className="text-gray-400">No description available.</p>
              )
            ) : (
              reviews.length > 0 ? (
                <div className="space-y-4">
                  {reviews.map(review => <ReviewCard key={review.review_id} review={review} />)}
                </div>
              ) : (
                <p className="text-gray-400">No reviews yet.</p>
              )
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
