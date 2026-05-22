'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { account as accountApi, checkout as checkoutApi } from '@/lib/api'
import { Address } from '@/types'
import AddressCard from '@/components/checkout/AddressCard'
import AddressForm from '@/components/checkout/AddressForm'
import CheckoutSteps from '@/components/checkout/CheckoutSteps'

export default function CheckoutShippingPage() {
  const router = useRouter()
  const [addresses, setAddresses] = useState<Address[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [saving, setSaving] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    accountApi.getAddresses()
      .then(data => {
        setAddresses(data)
        const def = data.find((a: Address) => a.is_default)
        if (def) setSelected(def.address_id)
        if (data.length === 0) setShowForm(true)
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
    if (!selected) return
    const sessionId = localStorage.getItem('checkout_session_id')
    if (!sessionId) { router.push('/checkout'); return }
    setSaving(true)
    try {
      await checkoutApi.updateShippingAddress(sessionId, selected)
      router.push('/checkout/delivery')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <CheckoutSteps currentStep={1} />
      <h2 className="text-xl font-bold text-gray-900 mb-6">Shipping Address</h2>

      {loading ? (
        <div className="space-y-3">
          {[1, 2].map(i => <div key={i} className="h-24 bg-gray-100 rounded-xl animate-pulse" />)}
        </div>
      ) : (
        <>
          {addresses.length > 0 && !showForm && (
            <div className="space-y-3 mb-6">
              {addresses.map(addr => (
                <AddressCard
                  key={addr.address_id}
                  address={addr}
                  selected={selected === addr.address_id}
                  onSelect={() => setSelected(addr.address_id)}
                />
              ))}
            </div>
          )}

          {showForm ? (
            <div className="bg-white rounded-xl border border-gray-100 p-6 shadow-sm mb-6">
              <h3 className="font-semibold text-gray-900 mb-4">New Address</h3>
              <AddressForm
                onSubmit={handleAddAddress}
                onCancel={addresses.length > 0 ? () => setShowForm(false) : undefined}
                loading={saving}
              />
            </div>
          ) : (
            <button
              onClick={() => setShowForm(true)}
              className="flex items-center gap-2 text-sm text-emerald-600 hover:text-emerald-700 font-medium mb-6"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              Add a new address
            </button>
          )}

          {!showForm && (
            <button
              onClick={handleContinue}
              disabled={!selected || saving}
              className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-3.5 rounded-xl font-semibold transition-colors disabled:opacity-50"
            >
              {saving ? 'Saving...' : 'Continue to Delivery →'}
            </button>
          )}
        </>
      )}
    </div>
  )
}
