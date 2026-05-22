/**
 * Splits an agent message into alternating text and UI-card segments.
 *
 * The agent embeds fenced blocks using the syntax:
 *   ```product-cards\n[...json...]\n```
 *   ```address-cards\n[...json...]\n```
 *   ```order-summary\n{...json...}\n```
 *   ```payment-gateway\n{...json...}\n```
 *
 * During streaming the raw text is shown; once the stream is done MessageBubble
 * calls parseMessage() to replace those blocks with interactive React components.
 */

export type ProductCardData = {
  product_id: string
  product_name: string
  brand_name?: string
  price_inr: number
  mrp_inr?: number
  product_image?: string
  sku: string
}

export type AddressCardData = {
  address_id: string
  full_name: string
  address_line_1: string
  address_line_2?: string
  city: string
  state: string
  postal_code: string
  times_used?: number
}

export type OrderSummaryData = {
  shipping_address?: {
    full_name: string
    address_line_1: string
    city: string
    state: string
    postal_code: string
  }
  shipping_method?: { name: string; estimated_delivery?: string; charge: number }
  payment_method?: { name: string }
  subtotal: number
  tax: number
  shipping: number
  grand_total: number
  payment_url?: string
}

export type PaymentGatewayData = {
  session_id: string
  method: string
  amount: number
}

export type OrderHistoryItem = {
  order_id: string
  order_number: string
  order_date: string
  order_status: string
  payment_status: string
  grand_total: number
  items: Array<{
    product_name_snapshot: string
    brand_name_snapshot?: string
    quantity: number
    line_total_inr: number
  }>
}

export type CartViewData = {
  cart_id: string
  subtotal_amount: number
  tax_amount: number
  grand_total: number
  item_count: number
  items: Array<{
    cart_item_id: string
    product_name_snapshot: string
    product_image_snapshot?: string
    sku?: string
    unit_price_inr: number
    quantity: number
    line_total_inr: number
  }>
}

export type Segment =
  | { type: 'text'; content: string }
  | { type: 'product-cards'; data: ProductCardData[] }
  | { type: 'address-cards'; data: AddressCardData[] }
  | { type: 'order-summary'; data: OrderSummaryData }
  | { type: 'payment-gateway'; data: PaymentGatewayData }
  | { type: 'order-history'; data: OrderHistoryItem[] }
  | { type: 'cart-view'; data: CartViewData }

const FENCE_RE = /```(product-cards|address-cards|order-summary|payment-gateway|order-history|cart-view)\n([\s\S]*?)(?:```|$)/g

export function parseMessage(content: string): Segment[] {
  const segments: Segment[] = []
  let last = 0
  let match: RegExpExecArray | null

  FENCE_RE.lastIndex = 0
  while ((match = FENCE_RE.exec(content)) !== null) {
    // Text before this block
    if (match.index > last) {
      const txt = content.slice(last, match.index).trim()
      if (txt) segments.push({ type: 'text', content: txt })
    }

    const kind = match[1] as 'product-cards' | 'address-cards' | 'order-summary' | 'payment-gateway'
    const raw = match[2].trim()

    try {
      const parsed = JSON.parse(raw)
      if (kind === 'product-cards') {
        segments.push({ type: 'product-cards', data: parsed as ProductCardData[] })
      } else if (kind === 'address-cards') {
        segments.push({ type: 'address-cards', data: parsed as AddressCardData[] })
      } else if (kind === 'order-summary') {
        segments.push({ type: 'order-summary', data: parsed as OrderSummaryData })
      } else if (kind === 'payment-gateway') {
        segments.push({ type: 'payment-gateway', data: parsed as PaymentGatewayData })
      } else if (kind === 'order-history') {
        segments.push({ type: 'order-history', data: parsed as OrderHistoryItem[] })
      } else if (kind === 'cart-view') {
        segments.push({ type: 'cart-view', data: parsed as CartViewData })
      }
    } catch {
      // Malformed JSON — fall back to showing the raw block as text
      segments.push({ type: 'text', content: match[0] })
    }

    last = match.index + match[0].length
  }

  // Remaining text after last block
  const tail = content.slice(last).trim()
  if (tail) segments.push({ type: 'text', content: tail })

  // No blocks found — entire content is text
  if (segments.length === 0) {
    segments.push({ type: 'text', content })
  }

  return segments
}

/** Returns true if the content contains at least one fenced UI block. */
export function hasUIBlocks(content: string): boolean {
  FENCE_RE.lastIndex = 0
  return FENCE_RE.test(content)
}
