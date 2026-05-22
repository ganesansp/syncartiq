'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { adminApi, AdminProductCreate } from '@/lib/adminApi'

const STOCK_STATUSES = ['in_stock', 'out_of_stock', 'low_stock']

export default function NewProductPage() {
  const router = useRouter()
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState<AdminProductCreate>({
    product_name: '',
    price_inr: 0,
    stock_status: 'in_stock',
    is_active: true,
    is_featured: false,
  })

  const set = (key: keyof AdminProductCreate, value: unknown) =>
    setForm(prev => ({ ...prev, [key]: value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.product_name.trim()) return setError('Product name is required.')
    if (!form.price_inr || form.price_inr <= 0) return setError('Price must be greater than 0.')
    setSaving(true)
    setError('')
    try {
      await adminApi.createProduct(form)
      router.push('/admin/products')
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(typeof msg === 'string' ? msg : 'Failed to create product.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-2xl space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/admin/products" className="text-gray-400 hover:text-gray-600 transition-colors">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
        </Link>
        <h2 className="text-gray-900 font-semibold text-lg">New Product</h2>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 space-y-5">
        <ProductField label="Product Name *">
          <input required value={form.product_name} onChange={e => set('product_name', e.target.value)} className={INPUT} placeholder="e.g. Appy Fizz Sparkling Apple Drink" />
        </ProductField>

        <div className="grid grid-cols-2 gap-4">
          <ProductField label="Price (₹) *">
            <input required type="number" min={0} step={0.01} value={form.price_inr || ''} onChange={e => set('price_inr', parseFloat(e.target.value))} className={INPUT} placeholder="0.00" />
          </ProductField>
          <ProductField label="MRP (₹)">
            <input type="number" min={0} step={0.01} value={form.mrp_inr ?? ''} onChange={e => set('mrp_inr', e.target.value ? parseFloat(e.target.value) : undefined)} className={INPUT} placeholder="0.00" />
          </ProductField>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <ProductField label="SKU">
            <input value={form.sku ?? ''} onChange={e => set('sku', e.target.value || undefined)} className={INPUT} placeholder="e.g. SKU-001" />
          </ProductField>
          <ProductField label="Brand">
            <input value={form.brand_name ?? ''} onChange={e => set('brand_name', e.target.value || undefined)} className={INPUT} placeholder="e.g. Parle Agro" />
          </ProductField>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <ProductField label="Stock Status">
            <select value={form.stock_status} onChange={e => set('stock_status', e.target.value)} className={INPUT}>
              {STOCK_STATUSES.map(s => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
            </select>
          </ProductField>
          <ProductField label="Stock Quantity">
            <input type="number" min={0} value={form.stock_value ?? ''} onChange={e => set('stock_value', e.target.value ? parseInt(e.target.value) : undefined)} className={INPUT} placeholder="e.g. 100" />
          </ProductField>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <ProductField label="Package Unit">
            <input value={form.package_unit ?? ''} onChange={e => set('package_unit', e.target.value || undefined)} className={INPUT} placeholder="e.g. ml, g, kg" />
          </ProductField>
          <ProductField label="Package Value">
            <input type="number" min={0} step={0.01} value={form.package_value ?? ''} onChange={e => set('package_value', e.target.value ? parseFloat(e.target.value) : undefined)} className={INPUT} placeholder="e.g. 500" />
          </ProductField>
        </div>

        <ProductField label="Product Image URL">
          <input value={form.product_image ?? ''} onChange={e => set('product_image', e.target.value || undefined)} className={INPUT} placeholder="https://…" />
        </ProductField>

        <ProductField label="Short Description">
          <textarea rows={2} value={form.short_description ?? ''} onChange={e => set('short_description', e.target.value || undefined)} className={INPUT} placeholder="One-line summary" />
        </ProductField>

        <ProductField label="Description">
          <textarea rows={4} value={form.product_description ?? ''} onChange={e => set('product_description', e.target.value || undefined)} className={INPUT} placeholder="Full product description" />
        </ProductField>

        <div className="flex items-center gap-6">
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={form.is_active} onChange={e => set('is_active', e.target.checked)} className="rounded" />
            <span className="text-sm text-gray-700">Active</span>
          </label>
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={form.is_featured} onChange={e => set('is_featured', e.target.checked)} className="rounded" />
            <span className="text-sm text-gray-700">Featured</span>
          </label>
        </div>

        {error && <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{error}</p>}

        <div className="flex items-center gap-3 pt-2">
          <button type="submit" disabled={saving} className="bg-slate-900 hover:bg-slate-700 text-white px-6 py-2.5 rounded-xl text-sm font-semibold disabled:opacity-50 transition-colors">
            {saving ? 'Creating…' : 'Create Product'}
          </button>
          <Link href="/admin/products" className="text-sm text-gray-500 hover:text-gray-700 px-4 py-2.5">Cancel</Link>
        </div>
      </form>
    </div>
  )
}

const INPUT = 'w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-slate-400'

function ProductField({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1.5">{label}</label>
      {children}
    </div>
  )
}
