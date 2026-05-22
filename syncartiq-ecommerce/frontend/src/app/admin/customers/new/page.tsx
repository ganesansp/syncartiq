'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { adminApi } from '@/lib/adminApi'

const INPUT = 'w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-slate-400'

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1.5">{label}</label>
      {children}
    </div>
  )
}

export default function NewCustomerPage() {
  const router = useRouter()
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone_number: '',
  })

  const set = (key: keyof typeof form, value: string) =>
    setForm(prev => ({ ...prev, [key]: value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.email.trim()) return setError('Email is required.')
    if (!form.password.trim() || form.password.length < 6) return setError('Password must be at least 6 characters.')
    setSaving(true)
    setError('')
    try {
      await adminApi.createCustomer({
        email: form.email,
        password: form.password,
        first_name: form.first_name || undefined,
        last_name: form.last_name || undefined,
        phone_number: form.phone_number || undefined,
      })
      router.push('/admin/customers')
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(typeof msg === 'string' ? msg : 'Failed to create customer.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-lg space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/admin/customers" className="text-gray-400 hover:text-gray-600 transition-colors">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
        </Link>
        <h2 className="text-gray-900 font-semibold text-lg">New Customer</h2>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 space-y-5">
        <Field label="Email *">
          <input
            required
            type="email"
            value={form.email}
            onChange={e => set('email', e.target.value)}
            className={INPUT}
            placeholder="customer@example.com"
            autoComplete="off"
          />
        </Field>

        <Field label="Password *">
          <input
            required
            type="password"
            value={form.password}
            onChange={e => set('password', e.target.value)}
            className={INPUT}
            placeholder="Min. 6 characters"
            autoComplete="new-password"
          />
        </Field>

        <div className="grid grid-cols-2 gap-4">
          <Field label="First Name">
            <input value={form.first_name} onChange={e => set('first_name', e.target.value)} className={INPUT} placeholder="John" />
          </Field>
          <Field label="Last Name">
            <input value={form.last_name} onChange={e => set('last_name', e.target.value)} className={INPUT} placeholder="Doe" />
          </Field>
        </div>

        <Field label="Phone Number">
          <input type="tel" value={form.phone_number} onChange={e => set('phone_number', e.target.value)} className={INPUT} placeholder="+91 98765 43210" />
        </Field>

        {error && <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{error}</p>}

        <div className="flex items-center gap-3 pt-2">
          <button
            type="submit"
            disabled={saving}
            className="bg-slate-900 hover:bg-slate-700 text-white px-6 py-2.5 rounded-xl text-sm font-semibold disabled:opacity-50 transition-colors"
          >
            {saving ? 'Creating…' : 'Create Customer'}
          </button>
          <Link href="/admin/customers" className="text-sm text-gray-500 hover:text-gray-700 px-4 py-2.5">Cancel</Link>
        </div>
      </form>
    </div>
  )
}
