'use client'

import { useEffect, useState } from 'react'
import { account as accountApi } from '@/lib/api'
import { Address } from '@/types'
import AddressCard from '@/components/checkout/AddressCard'
import AddressForm from '@/components/checkout/AddressForm'
import LoadingSpinner from '@/components/common/LoadingSpinner'

export default function AddressesPage() {
  const [addresses, setAddresses] = useState<Address[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [saving, setSaving] = useState(false)

  const load = () => accountApi.getAddresses().then(setAddresses).finally(() => setLoading(false))
  useEffect(() => { load() }, [])

  const handleAdd = async (data: any) => {
    setSaving(true)
    try {
      await accountApi.addAddress(data)
      await load()
      setShowForm(false)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (addressId: string) => {
    if (!confirm('Delete this address?')) return
    await accountApi.deleteAddress(addressId)
    setAddresses(prev => prev.filter(a => a.address_id !== addressId))
  }

  if (loading) return <LoadingSpinner className="py-16" />

  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-bold text-gray-900">Saved Addresses</h2>
        {!showForm && (
          <button
            onClick={() => setShowForm(true)}
            className="flex items-center gap-2 text-sm text-emerald-600 hover:text-emerald-700 font-medium border border-emerald-200 px-4 py-2 rounded-lg hover:bg-emerald-50 transition-colors"
          >
            + Add Address
          </button>
        )}
      </div>

      {showForm && (
        <div className="mb-6 p-5 bg-gray-50 rounded-xl border border-gray-100">
          <h3 className="font-semibold text-gray-900 mb-4">New Address</h3>
          <AddressForm onSubmit={handleAdd} onCancel={() => setShowForm(false)} loading={saving} />
        </div>
      )}

      {addresses.length === 0 && !showForm ? (
        <div className="text-center py-10 text-gray-400">
          <p className="text-5xl mb-3">📍</p>
          <p>No saved addresses yet.</p>
          <button onClick={() => setShowForm(true)} className="mt-3 text-sm text-emerald-600 font-medium">Add your first address →</button>
        </div>
      ) : (
        <div className="space-y-3">
          {addresses.map(addr => (
            <AddressCard
              key={addr.address_id}
              address={addr}
              onDelete={() => handleDelete(addr.address_id)}
            />
          ))}
        </div>
      )}
    </div>
  )
}
