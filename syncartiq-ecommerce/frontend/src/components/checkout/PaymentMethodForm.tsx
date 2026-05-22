'use client'

import { useState } from 'react'

interface PaymentData {
  payment_method_code: string
  card_holder_name?: string
  last_four_digits?: string
  upi_id?: string
}

interface PaymentMethodFormProps {
  onSelect: (data: PaymentData) => void
  selected?: string
}

const METHODS = [
  { code: 'CREDIT_CARD', label: 'Credit Card', icon: '💳' },
  { code: 'DEBIT_CARD', label: 'Debit Card', icon: '💳' },
  { code: 'UPI', label: 'UPI', icon: '📱' },
  { code: 'COD', label: 'Cash on Delivery', icon: '💵' },
]

export default function PaymentMethodForm({ onSelect, selected }: PaymentMethodFormProps) {
  const [cardHolder, setCardHolder] = useState('')
  const [cardNumber, setCardNumber] = useState('')
  const [upiId, setUpiId] = useState('')

  const handleSelect = (code: string) => {
    const data: PaymentData = { payment_method_code: code }
    if ((code === 'CREDIT_CARD' || code === 'DEBIT_CARD') && cardHolder) {
      data.card_holder_name = cardHolder
      data.last_four_digits = cardNumber.slice(-4)
    }
    if (code === 'UPI' && upiId) data.upi_id = upiId
    onSelect(data)
  }

  const inputClass = 'w-full border border-gray-200 rounded-lg px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500'

  return (
    <div className="space-y-3">
      {METHODS.map(method => (
        <div key={method.code}>
          <div
            onClick={() => handleSelect(method.code)}
            className={`cursor-pointer border rounded-xl p-4 transition-all ${
              selected === method.code
                ? 'border-emerald-500 bg-emerald-50/50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="flex items-center gap-3">
              <div className={`w-4 h-4 rounded-full border-2 flex items-center justify-center ${selected === method.code ? 'border-emerald-600' : 'border-gray-300'}`}>
                {selected === method.code && <div className="w-2 h-2 bg-emerald-600 rounded-full" />}
              </div>
              <span className="text-base">{method.icon}</span>
              <span className="font-medium text-sm text-gray-900">{method.label}</span>
            </div>
          </div>

          {/* Card form */}
          {selected === method.code && (method.code === 'CREDIT_CARD' || method.code === 'DEBIT_CARD') && (
            <div className="mt-2 p-4 bg-gray-50 rounded-xl border border-gray-100 space-y-3">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">Card Holder Name</label>
                <input className={inputClass} placeholder="Name on card" value={cardHolder} onChange={e => setCardHolder(e.target.value)} />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">Card Number</label>
                <input
                  className={inputClass}
                  placeholder="•••• •••• •••• ••••"
                  maxLength={19}
                  value={cardNumber}
                  onChange={e => setCardNumber(e.target.value.replace(/[^0-9]/g, '').replace(/(.{4})/g, '$1 ').trim())}
                />
                <p className="text-xs text-gray-400 mt-1">Only the last 4 digits are stored.</p>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1.5">Expiry (MM/YY)</label>
                  <input className={inputClass} placeholder="MM/YY" maxLength={5} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1.5">CVV</label>
                  <input className={inputClass} placeholder="•••" maxLength={4} type="password" />
                </div>
              </div>
            </div>
          )}

          {/* UPI form */}
          {selected === method.code && method.code === 'UPI' && (
            <div className="mt-2 p-4 bg-gray-50 rounded-xl border border-gray-100">
              <label className="block text-xs font-medium text-gray-600 mb-1.5">UPI ID</label>
              <input className={inputClass} placeholder="yourname@upi" value={upiId} onChange={e => setUpiId(e.target.value)} />
            </div>
          )}

          {/* COD note */}
          {selected === method.code && method.code === 'COD' && (
            <div className="mt-2 p-4 bg-amber-50 rounded-xl border border-amber-100">
              <p className="text-sm text-amber-700">Pay with cash when your order is delivered. Additional charges may apply.</p>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
