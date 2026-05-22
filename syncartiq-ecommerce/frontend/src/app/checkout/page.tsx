'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { checkout as checkoutApi } from '@/lib/api'
import LoadingSpinner from '@/components/common/LoadingSpinner'

export default function CheckoutIndexPage() {
  const router = useRouter()
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    checkoutApi.createSession()
      .then(session => {
        localStorage.setItem('checkout_session_id', session.checkout_session_id)
        router.replace('/checkout/shipping')
      })
      .catch((err) => {
        const detail = err?.response?.data?.detail ?? 'Unable to start checkout. Please try again.'
        setError(detail)
      })
  }, [router])

  if (error) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="text-center max-w-md">
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-6">
            <p className="text-red-700 font-medium">{error}</p>
          </div>
          <button
            onClick={() => router.replace('/cart')}
            className="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-3 rounded-xl font-medium transition-colors"
          >
            Back to Cart
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex items-center justify-center py-16">
      <div className="text-center">
        <LoadingSpinner size="lg" className="mb-4" />
        <p className="text-gray-500">Preparing your checkout...</p>
      </div>
    </div>
  )
}
