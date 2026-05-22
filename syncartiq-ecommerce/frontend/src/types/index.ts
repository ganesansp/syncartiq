// ─── Auth ────────────────────────────────────────────────────────────────────

export interface User {
  app_user_id: string
  email: string
  first_name: string | null
  last_name: string | null
  auth_provider: string
  is_email_verified: boolean
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface RegisterPayload {
  email: string
  password: string
  first_name?: string
  last_name?: string
  phone_number?: string
}

export interface LoginPayload {
  email: string
  password: string
}

// ─── Category ────────────────────────────────────────────────────────────────

export interface Category {
  category_id: string
  category_name: string
  category_slug: string
  category_code?: string
  parent_category_id?: string | null
  is_leaf: boolean
  level: number
  path?: string
  description?: string
  image_url?: string
  is_active: boolean
  sort_order: number
}

// ─── Product ─────────────────────────────────────────────────────────────────

export interface Product {
  product_id: string
  product_name: string
  product_slug: string
  product_code?: string
  sku?: string
  product_description?: string
  short_description?: string
  product_image?: string
  brand_name?: string
  brand_code?: string
  category_id?: string
  price_inr: number
  mrp_inr?: number
  currency_code: string
  stock_status: string
  stock_value?: number
  package_unit?: string
  package_value?: number
  unit_display_label?: string
  average_rating: number
  review_count: number
  is_active: boolean
  is_featured: boolean
}

export interface ProductsResponse {
  items: Product[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface ProductFiltersParams {
  category_slug?: string
  brand?: string | string[]
  min_price?: number
  max_price?: number
  stock_status?: string
  package_unit?: string | string[]
  search?: string
  sort?: string
  page?: number
  page_size?: number
}

// ─── Review ──────────────────────────────────────────────────────────────────

export interface Review {
  review_id: string
  product_id: string
  reviewed_by?: string
  review_title?: string
  review_text?: string
  rating?: number
  is_verified_buyer: boolean
  created_at: string
}

export interface ReviewsResponse {
  items: Review[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// ─── Cart ─────────────────────────────────────────────────────────────────────

export interface CartItem {
  cart_item_id: string
  cart_id: string
  product_id: string
  sku?: string
  product_name_snapshot: string
  product_image_snapshot?: string
  unit_price_inr: number
  quantity: number
  line_total_inr: number
  stock_status_snapshot?: string
}

export interface Cart {
  cart_id: string
  app_user_id?: string
  cart_status: string
  currency_code: string
  subtotal_amount: number
  tax_amount: number
  shipping_amount: number
  discount_amount: number
  grand_total: number
  item_count: number
  items: CartItem[]
}

// ─── Address ─────────────────────────────────────────────────────────────────

export interface Address {
  address_id: string
  customer_id?: string
  address_type: string
  full_name: string
  phone_number?: string
  company_name?: string
  address_line_1: string
  address_line_2?: string
  landmark?: string
  city: string
  state: string
  postal_code: string
  country: string
  is_default: boolean
}

export interface AddressPayload {
  address_type?: string
  full_name: string
  phone_number?: string
  company_name?: string
  address_line_1: string
  address_line_2?: string
  landmark?: string
  city: string
  state: string
  postal_code: string
  country: string
  is_default?: boolean
}

// ─── Checkout ────────────────────────────────────────────────────────────────

export interface CheckoutSession {
  checkout_session_id: string
  cart_id: string
  checkout_status: string
  shipping_address_id?: string
  billing_address_id?: string
  shipping_method_code?: string
  shipping_method_name?: string
  payment_method_code?: string
  payment_method_name?: string
  subtotal_amount: number
  tax_amount: number
  shipping_amount: number
  discount_amount: number
  grand_total: number
}

// ─── Shipping & Payment ───────────────────────────────────────────────────────

export interface ShippingMethod {
  shipping_method_code: string
  shipping_method_name: string
  description?: string
  estimated_delivery_text?: string
  base_charge: number
  is_active: boolean
}

export interface PaymentMethod {
  payment_method_code: string
  payment_method_name: string
  description?: string
  is_active: boolean
}

// ─── Order ────────────────────────────────────────────────────────────────────

export interface Order {
  order_id: string
  order_number: string
  order_date: string
  order_status: string
  payment_status: string
  payment_method_code?: string
  shipping_method_code?: string
  subtotal_amount: number
  tax_amount: number
  shipping_amount: number
  grand_total: number
  customer_email?: string
  items?: OrderItem[]
  shipping_address?: Address
  billing_address?: Address
}

export interface OrderItem {
  order_item_id: string
  product_id?: string
  sku?: string
  product_name_snapshot: string
  brand_name_snapshot?: string
  product_image_snapshot?: string
  unit_price_inr: number
  quantity: number
  line_total_inr: number
}

export interface OrdersResponse {
  items: Order[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// ─── Customer Profile ─────────────────────────────────────────────────────────

export interface CustomerProfile {
  customer_id: string
  app_user_id: string
  email?: string
  first_name?: string
  last_name?: string
  phone_number?: string
  date_of_birth?: string
  marketing_opt_in: boolean
  loyalty_status: string
}

export interface CheckoutDefaults {
  default_shipping_address_id?: string | null
  default_billing_address_id?: string | null
  default_shipping_method_code?: string | null
  default_payment_method_code?: string | null
}

export interface CheckoutDefaultsPayload {
  default_shipping_address_id?: string | null
  default_billing_address_id?: string | null
  default_shipping_method_code?: string | null
  default_payment_method_code?: string | null
}

export interface CustomerProfilePayload {
  first_name?: string
  last_name?: string
  phone_number?: string
  date_of_birth?: string
  marketing_opt_in?: boolean
}

// ─── Search ───────────────────────────────────────────────────────────────────

export interface SearchParams {
  q: string
  category_slug?: string
  brand?: string
  min_price?: number
  max_price?: number
  stock_status?: string
  sort?: string
  page?: number
  page_size?: number
}

// ─── API Error ────────────────────────────────────────────────────────────────

export interface ApiError {
  detail: string | { msg: string; type: string }[]
  status_code?: number
}
