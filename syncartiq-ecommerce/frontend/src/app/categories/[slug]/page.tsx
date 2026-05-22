'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { categories as categoriesApi, products as productsApi } from '@/lib/api'
import { Category, Product } from '@/types'
import ProductGrid from '@/components/product/ProductGrid'
import ProductFilters from '@/components/product/ProductFilters'
import Breadcrumb from '@/components/common/Breadcrumb'

interface Filters {
  brand?: string
  min_price?: number
  max_price?: number
  stock_status?: string
  package_unit?: string
}

export default function CategoryPage() {
  const { slug } = useParams<{ slug: string }>()
  const [category, setCategory] = useState<Category | null>(null)
  const [products, setProducts] = useState<Product[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [sort, setSort] = useState('newest')
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [filters, setFilters] = useState<Filters>({})

  useEffect(() => {
    if (slug !== 'all') {
      categoriesApi.getBySlug(slug).then(setCategory).catch(() => {})
    } else {
      setCategory(null)
    }
  }, [slug])

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setProducts([])

    const params: Record<string, any> = { sort, page, page_size: 20, ...filters }
    if (slug !== 'all') params.category_slug = slug

    productsApi.list(params)
      .then(data => {
        if (cancelled) return
        setProducts(data.items)
        setTotal(data.total)
        setTotalPages(data.total_pages)
      })
      .catch(() => { if (!cancelled) setProducts([]) })
      .finally(() => { if (!cancelled) setLoading(false) })

    return () => { cancelled = true }
  }, [slug, sort, page, filters])

  return (
    <div className="min-h-screen pt-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Breadcrumb */}
        <Breadcrumb items={[
          { label: 'Home', href: '/' },
          { label: 'Categories', href: '/categories/all' },
          { label: category?.category_name || (slug === 'all' ? 'All Products' : slug) },
        ]} />

        {/* Header */}
        <div className="mt-4 mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            {category?.category_name || (slug === 'all' ? 'All Products' : slug)}
          </h1>
          {category?.description && <p className="text-gray-500 mt-2">{category.description}</p>}
          <p className="text-sm text-gray-400 mt-1">{total} products</p>
        </div>

        <div className="flex gap-8">
          {/* Filters sidebar */}
          <aside className="w-56 flex-shrink-0 hidden md:block">
            <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
              <ProductFilters filters={filters} onChange={f => { setFilters(f); setPage(1) }} />
            </div>
          </aside>

          {/* Products */}
          <div className="flex-1 min-w-0">
            <div className="flex justify-end mb-4">
              <select
                value={sort}
                onChange={e => { setSort(e.target.value); setPage(1) }}
                className="border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              >
                <option value="relevance">Relevance</option>
                <option value="newest">Newest</option>
                <option value="price_asc">Price: Low to High</option>
                <option value="price_desc">Price: High to Low</option>
              </select>
            </div>

            <ProductGrid products={products} loading={loading} />

            {!loading && products.length === 0 && (
              <div className="text-center py-16 text-gray-400">
                <p>No products found in this category.</p>
              </div>
            )}

            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-2 mt-8">
                <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Previous</button>
                <span className="text-sm text-gray-600">Page {page} of {totalPages}</span>
                <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Next</button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
