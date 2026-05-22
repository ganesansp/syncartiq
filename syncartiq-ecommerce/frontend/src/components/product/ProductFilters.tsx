'use client'

import { useState } from 'react'

interface Filters {
  brand?: string
  min_price?: number
  max_price?: number
  stock_status?: string
  package_unit?: string
}

interface ProductFiltersProps {
  filters: Filters
  onChange: (filters: Filters) => void
  brands?: string[]
  packageUnits?: string[]
}

export default function ProductFilters({ filters, onChange, brands = [], packageUnits = [] }: ProductFiltersProps) {
  const [localMin, setLocalMin] = useState(filters.min_price?.toString() || '')
  const [localMax, setLocalMax] = useState(filters.max_price?.toString() || '')

  const update = (key: keyof Filters, value: any) => {
    onChange({ ...filters, [key]: value || undefined })
  }

  const applyPrice = () => {
    onChange({
      ...filters,
      min_price: localMin ? Number(localMin) : undefined,
      max_price: localMax ? Number(localMax) : undefined,
    })
  }

  const reset = () => {
    setLocalMin('')
    setLocalMax('')
    onChange({})
  }

  return (
    <aside className="space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-gray-900">Filters</h3>
        <button onClick={reset} className="text-xs text-emerald-600 hover:text-emerald-700 font-medium">
          Reset all
        </button>
      </div>

      {/* Stock Status */}
      <div>
        <p className="text-sm font-medium text-gray-700 mb-3">Availability</p>
        <div className="space-y-2">
          {[
            { value: '', label: 'All' },
            { value: 'in_stock', label: 'In Stock' },
            { value: 'out_of_stock', label: 'Out of Stock' },
          ].map(opt => (
            <label key={opt.value} className="flex items-center gap-2.5 cursor-pointer group">
              <input
                type="radio"
                name="stock_status"
                checked={(filters.stock_status || '') === opt.value}
                onChange={() => update('stock_status', opt.value)}
                className="accent-emerald-600"
              />
              <span className="text-sm text-gray-600 group-hover:text-gray-900">{opt.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Price Range */}
      <div>
        <p className="text-sm font-medium text-gray-700 mb-3">Price Range (₹)</p>
        <div className="flex items-center gap-2">
          <input
            type="number"
            placeholder="Min"
            value={localMin}
            onChange={e => setLocalMin(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
          <span className="text-gray-400">–</span>
          <input
            type="number"
            placeholder="Max"
            value={localMax}
            onChange={e => setLocalMax(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
        </div>
        <button
          onClick={applyPrice}
          className="mt-2 w-full text-sm text-emerald-600 hover:text-emerald-700 font-medium border border-emerald-200 rounded-lg py-1.5"
        >
          Apply
        </button>
      </div>

      {/* Brands */}
      {brands.length > 0 && (
        <div>
          <p className="text-sm font-medium text-gray-700 mb-3">Brand</p>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {brands.map(brand => (
              <label key={brand} className="flex items-center gap-2.5 cursor-pointer group">
                <input
                  type="radio"
                  name="brand"
                  checked={filters.brand === brand}
                  onChange={() => update('brand', brand)}
                  className="accent-emerald-600"
                />
                <span className="text-sm text-gray-600 group-hover:text-gray-900">{brand}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      {/* Package Unit */}
      {packageUnits.length > 0 && (
        <div>
          <p className="text-sm font-medium text-gray-700 mb-3">Package Unit</p>
          <div className="space-y-2">
            {packageUnits.map(unit => (
              <label key={unit} className="flex items-center gap-2.5 cursor-pointer group">
                <input
                  type="checkbox"
                  checked={filters.package_unit === unit}
                  onChange={() => update('package_unit', filters.package_unit === unit ? '' : unit)}
                  className="accent-emerald-600"
                />
                <span className="text-sm text-gray-600 group-hover:text-gray-900">{unit}</span>
              </label>
            ))}
          </div>
        </div>
      )}
    </aside>
  )
}
