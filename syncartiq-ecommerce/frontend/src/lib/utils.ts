import { type ClassValue, clsx } from 'clsx'

// ─── Class Name Utility ───────────────────────────────────────────────────────
export function cn(...inputs: ClassValue[]): string {
  return clsx(inputs)
}

// ─── Currency Formatting ──────────────────────────────────────────────────────
export function formatPrice(amount: number, currency = 'INR'): string {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(amount)
}

// ─── Date Formatting ──────────────────────────────────────────────────────────
export function formatDate(dateString: string): string {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(new Date(dateString))
}

export function formatDateTime(dateString: string): string {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(dateString))
}

// ─── Discount Percentage ─────────────────────────────────────────────────────
export function discountPercentage(price: number, mrp: number): number {
  if (!mrp || mrp <= price) return 0
  return Math.round(((mrp - price) / mrp) * 100)
}

// ─── Order Status Color ───────────────────────────────────────────────────────
export function orderStatusColor(status: string): string {
  const map: Record<string, string> = {
    pending: 'bg-amber-100 text-amber-700',
    confirmed: 'bg-blue-100 text-blue-700',
    processing: 'bg-blue-100 text-blue-700',
    shipped: 'bg-indigo-100 text-indigo-700',
    delivered: 'bg-emerald-100 text-emerald-700',
    cancelled: 'bg-red-100 text-red-700',
    returned: 'bg-gray-100 text-gray-700',
  }
  return map[status.toLowerCase()] ?? 'bg-gray-100 text-gray-700'
}

// ─── Payment Status Color ─────────────────────────────────────────────────────
export function paymentStatusColor(status: string): string {
  const map: Record<string, string> = {
    paid: 'bg-emerald-100 text-emerald-700',
    pending: 'bg-amber-100 text-amber-700',
    failed: 'bg-red-100 text-red-700',
    refunded: 'bg-gray-100 text-gray-700',
  }
  return map[status.toLowerCase()] ?? 'bg-gray-100 text-gray-700'
}

// ─── Stock Status ─────────────────────────────────────────────────────────────
export function isInStock(status: string): boolean {
  return status?.toLowerCase() === 'in_stock' || status?.toLowerCase() === 'in stock'
}

// ─── Truncate Text ────────────────────────────────────────────────────────────
export function truncate(text: string, length: number): string {
  if (text.length <= length) return text
  return `${text.substring(0, length)}...`
}

// ─── Extract Error Message ────────────────────────────────────────────────────
export function getErrorMessage(error: unknown): string {
  if (error && typeof error === 'object' && 'response' in error) {
    const axiosError = error as {
      response?: { data?: { detail?: string | { msg: string }[] } }
    }
    const detail = axiosError.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) return detail.map((d) => d.msg).join(', ')
  }
  if (error instanceof Error) return error.message
  return 'An unexpected error occurred. Please try again.'
}

// ─── Slugify ──────────────────────────────────────────────────────────────────
export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/\s+/g, '-')
    .replace(/[^\w-]+/g, '')
    .replace(/--+/g, '-')
    .trim()
}

// ─── Capitalize ───────────────────────────────────────────────────────────────
export function capitalize(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase()
}

// ─── Package Label ────────────────────────────────────────────────────────────
export function packageLabel(
  value?: number | null,
  unit?: string | null
): string {
  if (!value && !unit) return ''
  if (value && unit) return `${value} ${unit}`
  if (unit) return unit
  return String(value)
}
