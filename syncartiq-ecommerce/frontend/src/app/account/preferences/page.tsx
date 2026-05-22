'use client'

import { useEffect, useState, FormEvent } from 'react'
import { account as accountApi, reference as referenceApi } from '@/lib/api'
import { Address, ShippingMethod, PaymentMethod, CheckoutDefaults } from '@/types'
import { getErrorMessage } from '@/lib/utils'
import LoadingSpinner from '@/components/common/LoadingSpinner'

const PAYMENT_ICONS: Record<string, string> = {
  UPI: '📱', CREDIT_CARD: '💳', DEBIT_CARD: '💳', COD: '💵', NET_BANKING: '🏦',
}

function addressLabel(a: Address) {
  return `${a.full_name} — ${a.address_line_1}, ${a.city}, ${a.state} ${a.postal_code}`
}

export default function PreferencesPage() {
  const [addresses, setAddresses] = useState<Address[]>([])
  const [shippingMethods, setShippingMethods] = useState<ShippingMethod[]>([])
  const [paymentMethods, setPaymentMethods] = useState<PaymentMethod[]>([])
  const [defaults, setDefaults] = useState<CheckoutDefaults>({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      accountApi.getAddresses(),
      referenceApi.getShippingMethods(),
      referenceApi.getPaymentMethods(),
      accountApi.getCheckoutDefaults(),
    ]).then(([addr, shipping, payment, defs]) => {
      setAddresses(addr)
      setShippingMethods(shipping)
      setPaymentMethods(payment)
      setDefaults(defs)
    }).finally(() => setLoading(false))
  }, [])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    setMessage('')
    try {
      const updated = await accountApi.updateCheckoutDefaults(defaults)
      setDefaults(updated)
      setMessage('Checkout preferences saved. Your AI assistant will use these defaults.')
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const set = (key: keyof CheckoutDefaults, value: string) =>
    setDefaults(d => ({ ...d, [key]: value || null }))

  if (loading) return <LoadingSpinner className="py-16" />

  const selectClass = 'w-full border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 bg-white'
  const labelClass = 'block text-sm font-medium text-gray-700 mb-1.5'

  const allSet = defaults.default_shipping_address_id &&
    defaults.default_billing_address_id &&
    defaults.default_shipping_method_code &&
    defaults.default_payment_method_code

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 bg-emerald-50 rounded-xl flex items-center justify-center flex-shrink-0">
            <svg className="w-6 h-6 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-900">One-Tap Checkout</h2>
            <p className="text-sm text-gray-500 mt-1">
              Set your defaults here and the AI assistant will skip all checkout questions —
              just confirm your cart and payment goes through instantly.
            </p>
          </div>
        </div>

        {allSet && (
          <div className="mt-4 flex items-center gap-2 bg-emerald-50 border border-emerald-100 rounded-xl px-4 py-3">
            <svg className="w-4 h-4 text-emerald-600 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
            </svg>
            <p className="text-sm font-medium text-emerald-700">
              All defaults are set — AI checkout will be instant
            </p>
          </div>
        )}
      </div>

      {/* Form */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
        <h3 className="font-semibold text-gray-900 mb-5">Checkout Defaults</h3>

        {message && <div className="mb-4 p-3 bg-emerald-50 border border-emerald-100 text-emerald-700 text-sm rounded-xl">{message}</div>}
        {error && <div className="mb-4 p-3 bg-red-50 border border-red-100 text-red-700 text-sm rounded-xl">{error}</div>}

        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Shipping address */}
          <div>
            <label className={labelClass}>Default Shipping Address</label>
            {addresses.length === 0 ? (
              <p className="text-sm text-gray-400 bg-gray-50 px-4 py-3 rounded-xl">
                No saved addresses. <a href="/account/addresses" className="text-emerald-600 underline">Add one first →</a>
              </p>
            ) : (
              <select
                className={selectClass}
                value={defaults.default_shipping_address_id ?? ''}
                onChange={e => set('default_shipping_address_id', e.target.value)}
              >
                <option value="">— Not set —</option>
                {addresses.map(a => (
                  <option key={a.address_id} value={a.address_id}>{addressLabel(a)}</option>
                ))}
              </select>
            )}
          </div>

          {/* Billing address */}
          <div>
            <label className={labelClass}>Default Billing Address</label>
            <p className="text-xs text-gray-400 mb-1.5">Usually the same as shipping. Used for invoice generation.</p>
            {addresses.length === 0 ? (
              <p className="text-sm text-gray-400 bg-gray-50 px-4 py-3 rounded-xl">No saved addresses.</p>
            ) : (
              <select
                className={selectClass}
                value={defaults.default_billing_address_id ?? ''}
                onChange={e => set('default_billing_address_id', e.target.value)}
              >
                <option value="">— Same as shipping —</option>
                {addresses.map(a => (
                  <option key={a.address_id} value={a.address_id}>{addressLabel(a)}</option>
                ))}
              </select>
            )}
          </div>

          {/* Shipping method */}
          <div>
            <label className={labelClass}>Default Shipping Method</label>
            <div className="space-y-2">
              {shippingMethods.map(m => (
                <label
                  key={m.shipping_method_code}
                  className={`flex items-center justify-between gap-3 p-3 border rounded-xl cursor-pointer transition-colors ${
                    defaults.default_shipping_method_code === m.shipping_method_code
                      ? 'border-emerald-500 bg-emerald-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <input
                      type="radio"
                      name="shipping_method"
                      value={m.shipping_method_code}
                      checked={defaults.default_shipping_method_code === m.shipping_method_code}
                      onChange={e => set('default_shipping_method_code', e.target.value)}
                      className="accent-emerald-600"
                    />
                    <div>
                      <p className="text-sm font-medium text-gray-900">{m.shipping_method_name}</p>
                      <p className="text-xs text-gray-400">{m.estimated_delivery_text}</p>
                    </div>
                  </div>
                  <span className="text-sm font-semibold text-gray-700">
                    {m.base_charge === 0 ? 'Free' : `₹${m.base_charge.toFixed(2)}`}
                  </span>
                </label>
              ))}
              {defaults.default_shipping_method_code && (
                <button type="button" onClick={() => set('default_shipping_method_code', '')} className="text-xs text-gray-400 hover:text-gray-600">
                  Clear selection
                </button>
              )}
            </div>
          </div>

          {/* Payment method */}
          <div>
            <label className={labelClass}>Default Payment Method</label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {paymentMethods.map(m => (
                <label
                  key={m.payment_method_code}
                  className={`flex items-center gap-2.5 p-3 border rounded-xl cursor-pointer transition-colors ${
                    defaults.default_payment_method_code === m.payment_method_code
                      ? 'border-emerald-500 bg-emerald-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <input
                    type="radio"
                    name="payment_method"
                    value={m.payment_method_code}
                    checked={defaults.default_payment_method_code === m.payment_method_code}
                    onChange={e => set('default_payment_method_code', e.target.value)}
                    className="accent-emerald-600"
                  />
                  <span className="text-base">{PAYMENT_ICONS[m.payment_method_code] ?? '💰'}</span>
                  <span className="text-sm font-medium text-gray-900 leading-tight">{m.payment_method_name}</span>
                </label>
              ))}
              {defaults.default_payment_method_code && (
                <button type="button" onClick={() => set('default_payment_method_code', '')} className="text-xs text-gray-400 hover:text-gray-600 col-span-full">
                  Clear selection
                </button>
              )}
            </div>
          </div>

          <button
            type="submit"
            disabled={saving}
            className="bg-emerald-600 hover:bg-emerald-700 text-white px-8 py-3 rounded-xl font-medium transition-colors disabled:opacity-50"
          >
            {saving ? 'Saving…' : 'Save Defaults'}
          </button>
        </form>
      </div>
    </div>
  )
}
