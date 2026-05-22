'use client'

import { useState } from 'react'

interface AddressFormData {
  full_name: string
  phone_number: string
  address_line_1: string
  address_line_2: string
  landmark: string
  city: string
  state: string
  postal_code: string
  country: string
  is_default: boolean
}

interface AddressFormProps {
  onSubmit: (data: AddressFormData) => Promise<void>
  onCancel?: () => void
  loading?: boolean
}

const INITIAL: AddressFormData = {
  full_name: '', phone_number: '', address_line_1: '', address_line_2: '',
  landmark: '', city: '', state: '', postal_code: '', country: 'India', is_default: false,
}

export default function AddressForm({ onSubmit, onCancel, loading = false }: AddressFormProps) {
  const [form, setForm] = useState<AddressFormData>(INITIAL)

  const set = (key: keyof AddressFormData, value: string | boolean) =>
    setForm(prev => ({ ...prev, [key]: value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    await onSubmit(form)
  }

  const inputClass = 'w-full border border-gray-200 rounded-lg px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent'
  const labelClass = 'block text-sm font-medium text-gray-700 mb-1.5'

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className={labelClass}>Full Name *</label>
          <input required className={inputClass} value={form.full_name} onChange={e => set('full_name', e.target.value)} placeholder="John Doe" />
        </div>
        <div>
          <label className={labelClass}>Phone Number</label>
          <input className={inputClass} value={form.phone_number} onChange={e => set('phone_number', e.target.value)} placeholder="+91 98765 43210" />
        </div>
      </div>
      <div>
        <label className={labelClass}>Address Line 1 *</label>
        <input required className={inputClass} value={form.address_line_1} onChange={e => set('address_line_1', e.target.value)} placeholder="House / Flat / Block No." />
      </div>
      <div>
        <label className={labelClass}>Address Line 2</label>
        <input className={inputClass} value={form.address_line_2} onChange={e => set('address_line_2', e.target.value)} placeholder="Street / Area / Locality" />
      </div>
      <div>
        <label className={labelClass}>Landmark</label>
        <input className={inputClass} value={form.landmark} onChange={e => set('landmark', e.target.value)} placeholder="Near landmark" />
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div>
          <label className={labelClass}>City *</label>
          <input required className={inputClass} value={form.city} onChange={e => set('city', e.target.value)} placeholder="Mumbai" />
        </div>
        <div>
          <label className={labelClass}>State *</label>
          <input required className={inputClass} value={form.state} onChange={e => set('state', e.target.value)} placeholder="Maharashtra" />
        </div>
        <div>
          <label className={labelClass}>Postal Code *</label>
          <input required className={inputClass} value={form.postal_code} onChange={e => set('postal_code', e.target.value)} placeholder="400001" />
        </div>
      </div>
      <div>
        <label className={labelClass}>Country</label>
        <input className={inputClass} value={form.country} onChange={e => set('country', e.target.value)} />
      </div>
      <label className="flex items-center gap-2.5 cursor-pointer">
        <input type="checkbox" checked={form.is_default} onChange={e => set('is_default', e.target.checked)} className="accent-emerald-600" />
        <span className="text-sm text-gray-600">Set as default address</span>
      </label>

      <div className="flex gap-3 pt-2">
        <button
          type="submit"
          disabled={loading}
          className="flex-1 bg-emerald-600 hover:bg-emerald-700 text-white py-3 rounded-xl font-medium transition-colors disabled:opacity-50"
        >
          {loading ? 'Saving...' : 'Save Address'}
        </button>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="px-6 border border-gray-200 hover:bg-gray-50 text-gray-700 rounded-xl font-medium transition-colors"
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  )
}
