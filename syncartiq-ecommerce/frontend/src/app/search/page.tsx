'use client'

import { useEffect, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import { search as searchApi } from '@/lib/api'
import { Product } from '@/types'
import ProductGrid from '@/components/product/ProductGrid'
import ProductFilters from '@/components/product/ProductFilters'
import EmptyState from '@/components/common/EmptyState'
import SearchBar from '@/components/common/SearchBar'

interface Filters {
  brand?: string
  min_price?: number
  max_price?: number
  stock_status?: string
  package_unit?: string
}

export default function SearchPage() {
  const searchParams = useSearchParams()
  const q = searchParams.get('q') || ''
  const [results, setResults] = useState<Product[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [sort, setSort] = useState('relevance')
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [filters, setFilters] = useState<Filters>({})

  useEffect(() => {
    if (!q) return
    setLoading(true)
    searchApi.search({
      q, sort, page, page_size: 20, ...filters,
    }).then(data => {
      setResults(data.items)
      setTotal(data.total)
      setTotalPages(data.total_pages)
    }).catch(() => setResults([]))
      .finally(() => setLoading(false))
  }, [q, sort, page, filters])

  return (
    <div className="min-h-screen pt-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-6">
          <SearchBar defaultValue={q} className="max-w-xl mb-4" />
          {q && !loading && (
            <p className="text-sm text-gray-500">
              {total > 0 ? `${total} results for "${q}"` : `No results for "${q}"`}
            </p>
          )}
        </div>

        {q ? (
          <div className="flex gap-8">
            {/* Filters */}
            <aside className="w-56 flex-shrink-0 hidden md:block">
              <div className="bg-white rounded-xl border border-gray-100 p-5 shadow-sm">
                <ProductFilters filters={filters} onChange={f => { setFilters(f); setPage(1) }} />
              </div>
            </aside>

            {/* Results */}
            <div className="flex-1 min-w-0">
              {/* Sort */}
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

              {loading ? (
                <ProductGrid products={[]} loading />
              ) : results.length === 0 ? (
                <EmptyState
                  title="No results found"
                  description={`We couldn't find anything for "${q}". Try different keywords or browse by category.`}
                  action={
                    <a href="/" className="bg-emerald-600 hover:bg-emerald-700 text-white px-5 py-2.5 rounded-xl text-sm font-medium">
                      Browse Categories
                    </a>
                  }
                />
              ) : (
                <>
                  <ProductGrid products={results} />
                  {totalPages > 1 && (
                    <div className="flex items-center justify-center gap-2 mt-8">
                      <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Previous</button>
                      <span className="text-sm text-gray-600">Page {page} of {totalPages}</span>
                      <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)} className="px-4 py-2 text-sm border border-gray-200 rounded-lg disabled:opacity-40 hover:bg-gray-50">Next</button>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        ) : (
          <EmptyState
            title="Search for products"
            description="Enter a product name, brand, or keyword to find what you're looking for."
          />
        )}
      </div>
    </div>
  )
}
