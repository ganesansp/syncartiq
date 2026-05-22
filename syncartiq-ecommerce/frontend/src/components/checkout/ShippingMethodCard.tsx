import { ShippingMethod } from '@/types'
import { formatPrice } from '@/lib/utils'

interface ShippingMethodCardProps {
  method: ShippingMethod
  selected?: boolean
  onSelect?: () => void
}

export default function ShippingMethodCard({ method, selected, onSelect }: ShippingMethodCardProps) {
  return (
    <div
      onClick={onSelect}
      className={`cursor-pointer border rounded-xl p-4 transition-all ${
        selected ? 'border-emerald-500 bg-emerald-50/50 shadow-sm' : 'border-gray-200 hover:border-gray-300'
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className={`mt-0.5 w-4 h-4 rounded-full border-2 flex items-center justify-center ${selected ? 'border-emerald-600' : 'border-gray-300'}`}>
            {selected && <div className="w-2 h-2 bg-emerald-600 rounded-full" />}
          </div>
          <div>
            <p className="font-medium text-gray-900 text-sm">{method.shipping_method_name}</p>
            {method.description && <p className="text-xs text-gray-500 mt-0.5">{method.description}</p>}
            {method.estimated_delivery_text && (
              <p className="text-xs text-emerald-600 font-medium mt-1">{method.estimated_delivery_text}</p>
            )}
          </div>
        </div>
        <p className="font-semibold text-gray-900 text-sm flex-shrink-0">
          {method.base_charge === 0 ? (
            <span className="text-emerald-600">Free</span>
          ) : (
            formatPrice(method.base_charge)
          )}
        </p>
      </div>
    </div>
  )
}
