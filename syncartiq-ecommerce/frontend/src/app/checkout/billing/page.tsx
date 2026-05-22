'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { account as accountApi, checkout as checkoutApi } from '@/lib/api'
import { Address } from '@/types'
import AddressCard from '@/components/checkout/AddressCard'
import AddressForm from '@/components/checkout/AddressForm'
import CheckoutSteps from '@/components/checkout/CheckoutSteps'

export default function CheckoutBillingPage() {
  const router = useRouter()
  const [addresses, setAddresses] = useState<Address[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [sameAsShipping, setSameAsShipping] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [saving, setSaving] = useState(false)
  const [loading, setLoading] = useState(true)
  const [shippingAddressId, setShippingAddressId] = useState<string | null>(null)

  useEffect(() => {
    const sessionId = localStorage.getItem('checkout_session_id')
    if (sessionId) {
      checkoutApi.getSession(sessionId).then(s => {
        setShippingAddressId(s.shipping_address_id ?? null)
        if (s.shipping_address_id) setSelected(s.shipping_address_id)
      }).catch(() => {})
    }
    accountApi.getAddresses()
      .then(data => {
        setAddresses(data)
      })
      .finally(() => setLoading(false))
  }, [])

  const handleAddAddress = async (data: any) => {
    setSaving(true)
    try {
      const newAddr = await accountApi.addAddress(data)
      setAddresses(prev => [...prev, newAddr])
      setSelected(newAddr.address_id)
      setShowForm(false)
    } finally {
      setSaving(false)
    }
  }

  const handleContinue = async () => {
    const sessionId = localStorage.getItem('checkout_session_id')
    if (!sessionId) { router.push('/checkout'); return }
    const billingId = sameAsShipping ? shippingAddressId : selected
    if (!billingId) return
    setSaving(true)
    try {
      await checkoutApi.updateBillingAddress(sessionId, billingId)
      router.push('/checkout/payment')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <CheckoutSteps currentStep={3} />
      <h2 className="text-xl font-bold text-gray-900 mb-6">Billing Address</h2>

      {/* Same as shipping toggle */}
      <label className="flex items-center gap-3 mb-6 cursor-pointer">
        <input
          type="checkbox"
          checked={sameAsShipping}
          onChange={e => setSameAsShipping(e.target.checked)}
          className="w-4 h-4 accent-emerald-600"
        />
        <span className="text-sm font-medium text-gray-700">Same as shipping address</span>
      </label>

      {!sameAsShipping && !loading && (
        <>
          {!showForm && (
            <>
              <div className="space-y-3 mb-4">
                {addresses.map(addr => (
                  <AddressCard
                    key={addr.address_id}
                    address={addr}
                    selected={selected === addr.address_id}
                    onSelect={() => setSelected(addr.address_id)}
                  />
                ))}
              </div>
              <button onClick={() => setShowForm(true)} className="flex items-center gap-2 text-sm text-emerald-600 font-medium mb-6">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                Add billing address
              </button>
            </>
          )}
          {showForm && (
            <div className="bg-white rounded-xl border border-gray-100 p-6 shadow-sm mb-6">
              <AddressForm onSubmit={handleAddAddress} onCancel={() => setShowForm(false)} loading={saving} />
            </div>
          )}
        </>
      )}

      <button
        onClick={handleContinue}
        disabled={(!sameAsShipping && !selected) || saving}
        className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-3.5 rounded-xl font-semibold transition-colors disabled:opacity-50"
      >
        {saving ? 'Saving...' : 'Continue to Payment →'}
      </button>
    </div>
  )
}
