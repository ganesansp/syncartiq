import { Address } from '@/types'

interface AddressCardProps {
  address: Address
  selected?: boolean
  onSelect?: () => void
  onEdit?: () => void
  onDelete?: () => void
}

export default function AddressCard({ address, selected, onSelect, onEdit, onDelete }: AddressCardProps) {
  return (
    <div
      onClick={onSelect}
      className={`relative border rounded-xl p-4 transition-all ${
        onSelect ? 'cursor-pointer' : ''
      } ${
        selected
          ? 'border-emerald-500 bg-emerald-50/50 shadow-sm'
          : 'border-gray-200 hover:border-gray-300'
      }`}
    >
      {selected && (
        <div className="absolute top-4 right-4 w-5 h-5 bg-emerald-600 rounded-full flex items-center justify-center">
          <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
          </svg>
        </div>
      )}
      <div className="flex items-start justify-between gap-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <p className="font-medium text-gray-900 text-sm">{address.full_name}</p>
            {address.is_default && (
              <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">Default</span>
            )}
          </div>
          {address.phone_number && <p className="text-sm text-gray-500 mb-1">{address.phone_number}</p>}
          <p className="text-sm text-gray-600 leading-relaxed">
            {address.address_line_1}
            {address.address_line_2 && `, ${address.address_line_2}`}
            {address.landmark && `, ${address.landmark}`}
            <br />
            {address.city}, {address.state} – {address.postal_code}
            <br />
            {address.country}
          </p>
        </div>
      </div>
      {(onEdit || onDelete) && (
        <div className="flex gap-3 mt-3 pt-3 border-t border-gray-100">
          {onEdit && (
            <button onClick={e => { e.stopPropagation(); onEdit() }} className="text-xs text-emerald-600 hover:text-emerald-700 font-medium">
              Edit
            </button>
          )}
          {onDelete && (
            <button onClick={e => { e.stopPropagation(); onDelete() }} className="text-xs text-red-500 hover:text-red-700 font-medium">
              Delete
            </button>
          )}
        </div>
      )}
    </div>
  )
}
