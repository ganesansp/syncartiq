'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import Link from 'next/link'
import { adminApi, AdminProduct, AdminProductUpdate } from '@/lib/adminApi'

const STOCK_STATUSES = ['in_stock', 'out_of_stock', 'low_stock']
const INPUT = 'w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-slate-400'

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1.5">{label}</label>
      {children}
    </div>
  )
}

export default function EditProductPage() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const [product, setProduct] = useState<AdminProduct | null>(null)
  const [form, setForm] = useState<AdminProductUpdate>({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    adminApi.getProduct(id)
      .then(p => {
        setProduct(p)
        setForm({
          product_name: p.product_name,
          sku: p.sku,
          brand_name: p.brand_name,
          price_inr: p.price_inr,
          mrp_inr: p.mrp_inr,
          stock_status: p.stock_status,
          stock_value: p.stock_value,
          package_unit: p.package_unit,
          package_value: p.package_value,
          product_image: p.product_image,
          short_description: p.short_description,
          product_description: p.product_description,
          is_active: p.is_active,
          is_featured: p.is_featured,
        })
      })
      .catch(() => setError('Failed to load product.'))
      .finally(() => setLoading(false))
  }, [id])

  const set = (key: keyof AdminProductUpdate, value: unknown) =>
    setForm(prev => ({ ...prev, [key]: value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await adminApi.updateProduct(id, form)
      router.push('/admin/products')
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(typeof msg === 'string' ? msg : 'Failed to update product.')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div className="text-gray-400 text-sm">Loading…</div>
  if (error && !product) return <div className="text-red-600 text-sm">{error}</div>

  return (
    <div className="max-w-2xl space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/admin/products" className="text-gray-400 hover:text-gray-600 transition-colors">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
        </Link>
        <h2 className="text-gray-900 font-semibold text-lg">Edit Product</h2>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 space-y-5">
        <Field label="Product Name *">
          <input required value={form.product_name ?? ''} onChange={e => set('product_name', e.target.value)} className={INPUT} />
        </Field>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Price (₹) *">
            <input required type="number" min={0} step={0.01} value={form.price_inr ?? ''} onChange={e => set('price_inr', parseFloat(e.target.value))} className={INPUT} />
          </Field>
          <Field label="MRP (₹)">
            <input type="number" min={0} step={0.01} value={form.mrp_inr ?? ''} onChange={e => set('mrp_inr', e.target.value ? parseFloat(e.target.value) : undefined)} className={INPUT} />
          </Field>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Field label="SKU">
            <input value={form.sku ?? ''} onChange={e => set('sku', e.target.value || undefined)} className={INPUT} />
          </Field>
          <Field label="Brand">
            <input value={form.brand_name ?? ''} onChange={e => set('brand_name', e.target.value || undefined)} className={INPUT} />
          </Field>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Stock Status">
            <select value={form.stock_status ?? 'in_stock'} onChange={e => set('stock_status', e.target.value)} className={INPUT}>
              {STOCK_STATUSES.map(s => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
            </select>
          </Field>
          <Field label="Stock Quantity">
            <input type="number" min={0} value={form.stock_value ?? ''} onChange={e => set('stock_value', e.target.value ? parseInt(e.target.value) : undefined)} className={INPUT} />
          </Field>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Package Unit">
            <input value={form.package_unit ?? ''} onChange={e => set('package_unit', e.target.value || undefined)} className={INPUT} />
          </Field>
          <Field label="Package Value">
            <input type="number" min={0} step={0.01} value={form.package_value ?? ''} onChange={e => set('package_value', e.target.value ? parseFloat(e.target.value) : undefined)} className={INPUT} />
          </Field>
        </div>

        <Field label="Product Image URL">
          <input value={form.product_image ?? ''} onChange={e => set('product_image', e.target.value || undefined)} className={INPUT} />
        </Field>

        <Field label="Short Description">
          <textarea rows={2} value={form.short_description ?? ''} onChange={e => set('short_description', e.target.value || undefined)} className={INPUT} />
        </Field>

        <Field label="Description">
          <textarea rows={4} value={form.product_description ?? ''} onChange={e => set('product_description', e.target.value || undefined)} className={INPUT} />
        </Field>

        <div className="flex items-center gap-6">
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={form.is_active ?? true} onChange={e => set('is_active', e.target.checked)} className="rounded" />
            <span className="text-sm text-gray-700">Active</span>
          </label>
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={form.is_featured ?? false} onChange={e => set('is_featured', e.target.checked)} className="rounded" />
            <span className="text-sm text-gray-700">Featured</span>
          </label>
        </div>

        {error && <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">{error}</p>}

        <div className="flex items-center gap-3 pt-2">
          <button type="submit" disabled={saving} className="bg-slate-900 hover:bg-slate-700 text-white px-6 py-2.5 rounded-xl text-sm font-semibold disabled:opacity-50 transition-colors">
            {saving ? 'Saving…' : 'Save Changes'}
          </button>
          <Link href="/admin/products" className="text-sm text-gray-500 hover:text-gray-700 px-4 py-2.5">Cancel</Link>
        </div>
      </form>
    </div>
  )
}
