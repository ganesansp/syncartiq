'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { reference as referenceApi, checkout as checkoutApi } from '@/lib/api'
import { ShippingMethod } from '@/types'
import ShippingMethodCard from '@/components/checkout/ShippingMethodCard'
import CheckoutSteps from '@/components/checkout/CheckoutSteps'

export default function CheckoutDeliveryPage() {
  const router = useRouter()
  const [methods, setMethods] = useState<ShippingMethod[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    referenceApi.getShippingMethods()
      .then(data => {
        // If empty (blank DB), add default methods
        const defaults: ShippingMethod[] = data.length > 0 ? data : [
          { shipping_method_code: 'STANDARD', shipping_method_name: 'Standard Delivery', estimated_delivery_text: '5–7 business days', base_charge: 49, is_active: true },
          { shipping_method_code: 'EXPRESS', shipping_method_name: 'Express Delivery', estimated_delivery_text: '2–3 business days', base_charge: 99, is_active: true },
          { shipping_method_code: 'SAME_DAY', shipping_method_name: 'Same Day Delivery', estimated_delivery_text: 'Delivered today (order before 12 PM)', base_charge: 199, is_active: true },
        ]
        setMethods(defaults)
      })
      .finally(() => setLoading(false))
  }, [])

  const handleContinue = async () => {
    if (!selected) return
    const sessionId = localStorage.getItem('checkout_session_id')
    if (!sessionId) { router.push('/checkout'); return }
    setSaving(true)
    try {
      await checkoutApi.updateShippingMethod(sessionId, selected)
      router.push('/checkout/billing')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <CheckoutSteps currentStep={2} />
      <h2 className="text-xl font-bold text-gray-900 mb-6">Delivery Method</h2>

      {loading ? (
        <div className="space-y-3">{[1, 2, 3].map(i => <div key={i} className="h-20 bg-gray-100 rounded-xl animate-pulse" />)}</div>
      ) : (
        <>
          <div className="space-y-3 mb-6">
            {methods.map(method => (
              <ShippingMethodCard
                key={method.shipping_method_code}
                method={method}
                selected={selected === method.shipping_method_code}
                onSelect={() => setSelected(method.shipping_method_code)}
              />
            ))}
          </div>
          <button
            onClick={handleContinue}
            disabled={!selected || saving}
            className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-3.5 rounded-xl font-semibold transition-colors disabled:opacity-50"
          >
            {saving ? 'Saving...' : 'Continue to Billing →'}
          </button>
        </>
      )}
    </div>
  )
}
