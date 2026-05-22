'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { checkout as checkoutApi } from '@/lib/api'
import PaymentMethodForm from '@/components/checkout/PaymentMethodForm'
import CheckoutSteps from '@/components/checkout/CheckoutSteps'

export default function CheckoutPaymentPage() {
  const router = useRouter()
  const [selected, setSelected] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const handleContinue = async () => {
    if (!selected) return
    const sessionId = localStorage.getItem('checkout_session_id')
    if (!sessionId) { router.push('/checkout'); return }
    setSaving(true)
    try {
      await checkoutApi.updatePaymentMethod(sessionId, selected)
      router.push('/checkout/review')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <CheckoutSteps currentStep={4} />
      <h2 className="text-xl font-bold text-gray-900 mb-6">Payment Method</h2>
      <PaymentMethodForm
        selected={selected || undefined}
        onSelect={data => setSelected(data.payment_method_code)}
      />
      <button
        onClick={handleContinue}
        disabled={!selected || saving}
        className="w-full mt-6 bg-emerald-600 hover:bg-emerald-700 text-white py-3.5 rounded-xl font-semibold transition-colors disabled:opacity-50"
      >
        {saving ? 'Saving...' : 'Review Order →'}
      </button>
    </div>
  )
}
