'use client'

import { useState } from 'react'
import type { AddressCardData } from '@/lib/message-parser'

interface Props {
  addresses: AddressCardData[]
  onAction: (msg: string) => void
}

export default function AddressCards({ addresses, onAction }: Props) {
  const [selected, setSelected] = useState<string | null>(null)
  const [confirmed, setConfirmed] = useState(false)

  const confirm = () => {
    if (!selected) return
    const addr = addresses.find((a) => a.address_id === selected)
    if (!addr) return
    setConfirmed(true)
    onAction(`address_id: ${addr.address_id}`)
  }

  return (
    <div className="mt-2 space-y-2 w-full">
      {addresses.map((a, i) => {
        const isSelected = selected === a.address_id
        return (
          <label
            key={a.address_id}
            className={`flex items-start gap-3 p-3 rounded-xl border cursor-pointer transition-all ${
              isSelected
                ? 'border-brand-500 bg-brand-50'
                : 'border-gray-200 bg-white hover:border-gray-300'
            } ${confirmed ? 'pointer-events-none opacity-70' : ''}`}
          >
            <input
              type="radio"
              name="shipping-address"
              value={a.address_id}
              checked={isSelected}
              onChange={() => setSelected(a.address_id)}
              className="mt-0.5 accent-brand-600 flex-shrink-0"
            />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold text-gray-400">{i + 1}</span>
                <span className="text-sm font-semibold text-gray-900">{a.full_name}</span>
                {a.times_used != null && a.times_used > 0 && (
                  <span className="text-xs text-gray-400 ml-auto">used {a.times_used}×</span>
                )}
              </div>
              <p className="text-sm text-gray-600 mt-0.5 leading-snug">
                {a.address_line_1}
                {a.address_line_2 ? `, ${a.address_line_2}` : ''}
              </p>
              <p className="text-sm text-gray-500">
                {a.city}, {a.state} {a.postal_code}
              </p>
            </div>
          </label>
        )
      })}

      <button
        onClick={confirm}
        disabled={!selected || confirmed}
        className="w-full mt-1 py-2.5 rounded-xl text-sm font-semibold transition-all
          bg-brand-600 hover:bg-brand-700 text-white disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {confirmed ? '✓ Address selected' : 'Use this address →'}
      </button>
    </div>
  )
}
