'use client'

import { useCallback, useEffect, useState } from 'react'
import Link from 'next/link'
import { adminApi, AdminProduct } from '@/lib/adminApi'

const STATUSES: Record<string, string> = {
  in_stock: 'bg-emerald-100 text-emerald-700',
  out_of_stock: 'bg-red-100 text-red-700',
  low_stock: 'bg-amber-100 text-amber-700',
}

export default function AdminProductsPage() {
  const [products, setProducts] = useState<AdminProduct[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState<string | null>(null)

  const PAGE_SIZE = 20

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const res = await adminApi.listProducts({ page, page_size: PAGE_SIZE, search: search || undefined })
      setProducts(res.items)
      setTotal(res.total)
    } finally {
      setLoading(false)
    }
  }, [page, search])

  useEffect(() => { load() }, [load])

  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`Deactivate "${name}"?`)) return
    setDeleting(id)
    try {
      await adminApi.deleteProduct(id)
      await load()
    } finally {
      setDeleting(null)
    }
  }

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE))

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-4 flex-wrap">
        <input
          type="text"
          placeholder="Search by name, SKU, brand…"
          value={search}
          onChange={e => { setSearch(e.target.value); setPage(1) }}
          className="border border-gray-200 rounded-xl px-4 py-2 text-sm w-72 focus:outline-none focus:ring-2 focus:ring-slate-400"
        />
        <Link
          href="/admin/products/new"
          className="bg-slate-900 hover:bg-slate-700 text-white px-4 py-2 rounded-xl text-sm font-semibold transition-colors"
        >
          + Add Product
        </Link>
      </div>

      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">Name</th>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">SKU</th>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">Brand</th>
                <th className="text-right px-5 py-3 text-gray-500 font-medium">Price</th>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">Stock</th>
                <th className="text-left px-5 py-3 text-gray-500 font-medium">Status</th>
                <th className="text-right px-5 py-3 text-gray-500 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {loading ? (
                <tr><td colSpan={7} className="px-5 py-10 text-center text-gray-400">Loading…</td></tr>
              ) : products.length === 0 ? (
                <tr><td colSpan={7} className="px-5 py-10 text-center text-gray-400">No products found.</td></tr>
              ) : products.map(p => (
                <tr key={p.product_id} className="hover:bg-gray-50/60 transition-colors">
                  <td className="px-5 py-3.5 font-medium text-gray-900 max-w-[220px] truncate">{p.product_name}</td>
                  <td className="px-5 py-3.5 text-gray-500">{p.sku ?? '—'}</td>
                  <td className="px-5 py-3.5 text-gray-500">{p.brand_name ?? '—'}</td>
                  <td className="px-5 py-3.5 text-right font-medium text-gray-900">
                    ₹{p.price_inr.toLocaleString('en-IN')}
                  </td>
                  <td className="px-5 py-3.5 text-gray-500">{p.stock_value ?? '—'}</td>
                  <td className="px-5 py-3.5">
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${STATUSES[p.stock_status] ?? 'bg-gray-100 text-gray-600'}`}>
                      {p.stock_status.replace('_', ' ')}
                    </span>
                    {!p.is_active && (
                      <span className="ml-1.5 text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded-full">inactive</span>
                    )}
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <Link
                        href={`/admin/products/${p.product_id}/edit`}
                        className="text-slate-600 hover:text-slate-900 text-xs font-medium px-3 py-1.5 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors"
                      >
                        Edit
                      </Link>
                      <button
                        onClick={() => handleDelete(p.product_id, p.product_name)}
                        disabled={deleting === p.product_id}
                        className="text-red-600 hover:text-red-800 text-xs font-medium px-3 py-1.5 rounded-lg border border-red-100 hover:border-red-300 transition-colors disabled:opacity-40"
                      >
                        {deleting === p.product_id ? '…' : 'Delete'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-between px-5 py-3 border-t border-gray-100 bg-gray-50">
            <span className="text-xs text-gray-500">{total} products</span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="px-3 py-1.5 text-xs rounded-lg border border-gray-200 disabled:opacity-40 hover:bg-white transition-colors"
              >
                Prev
              </button>
              <span className="text-xs text-gray-500">Page {page} / {totalPages}</span>
              <button
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="px-3 py-1.5 text-xs rounded-lg border border-gray-200 disabled:opacity-40 hover:bg-white transition-colors"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
